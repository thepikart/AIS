"""AC-IntegracnaBrana: AS-RESTAPISluzba pre OTA kanály (ota-rozhranie 0.1.0, INT-016, ADR-010).

Iba prichádzajúce volania. Brána overí API kľúč a tvar tela a nič neukladá; obchodné pravidlá vyhodnocuje
komponent, ktorý dáta vlastní (N6). Odpovede neobsahujú osobné údaje ani kľúč (QR-021, QR-023).
Kľúče {kľúč: názov kanála} dostane pri spustení z konfigurácie (DEC-25).
"""
import hmac
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import NamedTuple

from manazment_a_cenotvorba.uloziste import UlozisteCennikovNedostupne
from recepcia_a_rezervacie.prijem_objednavok import KonfliktObjednavky, NeplatnaObjednavka
from recepcia_a_rezervacie.uloziste import UlozisteRezervaciiNedostupne

OBJEDNAVKY = "/externe-objednavky"
CENNIKY = "/aktivne-cenniky"


class Odpoved(NamedTuple):
    status: int
    telo: object
    typ: str = "application/json"


def _chyba(status, nazov, detail, **rozsirenie):
    return Odpoved(status, {"type": "about:blank", "title": nazov, "status": status, "detail": detail,
                            **rozsirenie}, "application/problem+json")


def _nedostupne():
    return _chyba(503, "Služba je dočasne nedostupná", "Služba je dočasne nedostupná; zopakujte volanie.")


def _cennik_na_json(u):
    # Cena je najviac 100 000 s 2 desatinnými miestami, preto ju float zapíše presne.
    return {"nazov": u.nazov, "od": u.od.isoformat(), "do": u.do.isoformat(),
            "polozky": [{"typIzby": t.typ_izby, "cenaZaNoc": float(t.cena_za_noc)} for t in u.polozky]}


class OtaRozhranie:
    def __init__(self, kluce: dict, objednavky, cenniky):
        if any(not k.strip() or not kanal.strip() for k, kanal in kluce.items()):
            raise ValueError("API kľúč ani názov kanála nesmie byť prázdny.")
        self._kluce = [(k.encode("utf-8"), kanal) for k, kanal in kluce.items()]
        self._objednavky = objednavky   # AS-SpravaRezervaciiACheckIn (INT-017)
        self._cenniky = cenniky         # AS-SpravaCennikovAOptimalizaciaCien (INT-018)

    def _kanal(self, kluc):
        if not kluc:
            return None
        zadany = kluc.encode("utf-8", "replace")
        return next((kanal for k, kanal in self._kluce if hmac.compare_digest(k, zadany)), None)

    def spracuj(self, metoda, cesta, kluc, telo_bajty) -> Odpoved:
        """Poradie kontrol (BR-058): 401, 400, 409; nedostupnosť 503."""
        operacie = {OBJEDNAVKY: ("POST", self._odoslat_rezervaciu), CENNIKY: ("GET", self._aktivne_cenniky)}
        operacia = operacie.get(cesta.split("?")[0])
        if operacia is None:
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if metoda != operacia[0]:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        kanal = self._kanal(kluc)
        if kanal is None:
            return _chyba(401, "Neplatný API kľúč", "Chýba alebo je nesprávny API kľúč.")
        return operacia[1](kanal, telo_bajty)

    def _odoslat_rezervaciu(self, kanal, telo_bajty):
        try:
            data = json.loads(telo_bajty.decode("utf-8"))
        except (ValueError, RecursionError):
            data = None
        try:
            p = self._objednavky.vytvorit(kanal, data)
        except NeplatnaObjednavka as e:
            return _chyba(400, "Neplatná objednávka", str(e))
        except KonfliktObjednavky as e:
            return _chyba(409, "Konflikt", str(e), dovod=e.dovod)
        except UlozisteRezervaciiNedostupne:
            return _nedostupne()
        return Odpoved(201 if p.vytvorena else 200, {"idRezervacie": p.id_rezervacie, "stav": p.stav})

    def _aktivne_cenniky(self, kanal, telo_bajty):
        try:
            cenniky = self._cenniky.aktivne_cenniky()
        except UlozisteCennikovNedostupne:
            return _nedostupne()
        return Odpoved(200, {"cenniky": [_cennik_na_json(u) for u in cenniky]})


def vytvor_server(rozhranie: OtaRozhranie, host="127.0.0.1", port=0) -> ThreadingHTTPServer:
    """HTTP server brány; HTTPS a NGINX sa v candidate code nerealizujú (DEC-14)."""
    class Handler(BaseHTTPRequestHandler):
        def _telo_po_castiach(self):
            casti = []
            while True:
                try:
                    dlzka = int(self.rfile.readline(65537).split(b";")[0].strip(), 16)
                except ValueError:
                    return b""   # nečitateľné telo sa zamietne ako neplatné (400)
                if dlzka < 0:
                    return b""
                if dlzka == 0:
                    break
                casti.append(self.rfile.read(dlzka))
                self.rfile.readline(3)
            while self.rfile.readline(65537) not in (b"\r\n", b"\n", b""):
                pass
            return b"".join(casti)

        def _telo(self):
            if "chunked" in (self.headers.get("Transfer-Encoding") or "").lower():
                return self._telo_po_castiach()
            try:
                dlzka = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                dlzka = 0
            return self.rfile.read(dlzka) if dlzka > 0 else b""

        def _obsluz(self):
            telo = self._telo()
            odpoved = rozhranie.spracuj(self.command, self.path, self.headers.get("X-API-Key"), telo)
            obsah = json.dumps(odpoved.telo).encode("utf-8")
            self.send_response(odpoved.status)
            self.send_header("Content-Type", odpoved.typ)
            self.send_header("Content-Length", str(len(obsah)))
            self.end_headers()
            self.wfile.write(obsah)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _obsluz

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer((host, port), Handler)

"""AC-IntegracnaBrana: AS-RESTAPISluzba pre OTA kanály (ota-rozhranie 0.1.0, INT-016, ADR-010).

Iba prichádzajúce volania. Brána overí API kľúč a tvar tela a nič neukladá; obchodné pravidlá vyhodnocuje
komponent, ktorý dáta vlastní (N6). Odpovede neobsahujú osobné údaje ani kľúč (QR-021, QR-023).
Kľúče {kľúč: názov kanála} dostane pri spustení z konfigurácie (DEC-25).
Kľúč sa overí pred čítaním tela, telo je najviac 16 384 bajtov a požiadavka má 10 sekúnd (DEC-26).
"""
import hmac
import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import NamedTuple

from manazment_a_cenotvorba.sluzby import ZdrojNedostupny as CennikyNedostupne
from recepcia_a_rezervacie.prijem_objednavok import (KonfliktObjednavky, NeplatnaObjednavka,
                                                     ZdrojNedostupny as RezervacieNedostupne)

OBJEDNAVKY = "/externe-objednavky"
CENNIKY = "/aktivne-cenniky"
MAX_TELO = 16 * 1024      # bajtov (DEC-26)
CAS_POZIADAVKY = 10       # sekúnd na celú požiadavku (DEC-26)
MAX_ZAHODENE = 1024 * 1024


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

    def ocakava_telo(self, metoda, cesta, kluc) -> bool:
        """Telo sa číta iba pre odoslanie rezervácie s platným kľúčom."""
        return metoda == "POST" and cesta.split("?")[0] == OBJEDNAVKY and self._kanal(kluc) is not None

    def spracuj(self, metoda, cesta, kluc, telo_bajty) -> Odpoved:
        """telo_bajty None = telo je priveľké alebo neúplné."""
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
        if telo_bajty is None or len(telo_bajty) > MAX_TELO:
            return _chyba(400, "Neplatná objednávka", f"Telo je neúplné alebo väčšie ako {MAX_TELO} bajtov.")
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
        except RezervacieNedostupne:
            return _nedostupne()
        return Odpoved(201 if p.vytvorena else 200, {"idRezervacie": p.id_rezervacie, "stav": p.stav})

    def _aktivne_cenniky(self, kanal, telo_bajty):
        try:
            cenniky = self._cenniky.aktivne_cenniky()
        except CennikyNedostupne:
            return _nedostupne()
        return Odpoved(200, {"cenniky": [_cennik_na_json(u) for u in cenniky]})


def vytvor_server(rozhranie: OtaRozhranie, host="127.0.0.1", port=0,
                  cas_poziadavky=CAS_POZIADAVKY) -> ThreadingHTTPServer:
    """HTTP server brány; HTTPS a NGINX sa v candidate code nerealizujú (DEC-14)."""
    class Handler(BaseHTTPRequestHandler):
        timeout = cas_poziadavky

        def setup(self):
            super().setup()
            # Časový limit platí na celú požiadavku, nie iba na nečinnosť medzi bajtmi.
            self._casovac = threading.Timer(cas_poziadavky, self._ukonci)
            self._casovac.daemon = True
            self._casovac.start()

        def _ukonci(self):
            try:
                self.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass   # spojenie je už zatvorené

        def finish(self):
            self._casovac.cancel()
            try:
                super().finish()
            except OSError:
                pass

        def _dlzka(self):
            try:
                return max(int(self.headers.get("Content-Length") or 0), 0)
            except ValueError:
                return 0

        def _po_castiach(self):
            return "chunked" in (self.headers.get("Transfer-Encoding") or "").lower()

        def _telo_po_castiach(self):
            casti, spolu = [], 0
            while True:
                try:
                    dlzka = int(self.rfile.readline(65537).split(b";")[0].strip(), 16)
                except ValueError:
                    return b""   # nečitateľné telo sa zamietne ako neplatné (400)
                if dlzka < 0:
                    return b""
                if dlzka == 0:
                    break
                spolu += dlzka
                if spolu > MAX_TELO:
                    return None
                casti.append(self.rfile.read(dlzka))
                self.rfile.readline(3)
            while self.rfile.readline(65537) not in (b"\r\n", b"\n", b""):
                pass
            return b"".join(casti)

        def _telo(self):
            """Telo najviac MAX_TELO bajtov; None, ak je väčšie alebo neúplné."""
            if self._po_castiach():
                return self._telo_po_castiach()
            dlzka = self._dlzka()
            if dlzka > MAX_TELO:
                return None
            telo = self.rfile.read(dlzka) if dlzka else b""
            return telo if len(telo) == dlzka else None

        def _zahod(self):
            """Po odpovedi zahodí neprečítané telo, aby sa odpoveď nestratila resetom spojenia."""
            zostava = MAX_ZAHODENE if self._po_castiach() else min(self._dlzka(), MAX_ZAHODENE)
            try:
                self.connection.shutdown(socket.SHUT_WR)
                while zostava > 0:
                    cast = self.rfile.read1(min(zostava, 4096))
                    if not cast:
                        break
                    zostava -= len(cast)
            except OSError:
                pass

        def _obsluz(self):
            kluc = self.headers.get("X-API-Key")
            citat = rozhranie.ocakava_telo(self.command, self.path, kluc)
            telo = self._telo() if citat else b""
            odpoved = rozhranie.spracuj(self.command, self.path, kluc, telo)
            obsah = json.dumps(odpoved.telo).encode("utf-8")
            self.send_response(odpoved.status)
            self.send_header("Content-Type", odpoved.typ)
            self.send_header("Content-Length", str(len(obsah)))
            self.end_headers()
            self.wfile.write(obsah)
            if not citat or telo is None:
                self._zahod()

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _obsluz

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer((host, port), Handler)

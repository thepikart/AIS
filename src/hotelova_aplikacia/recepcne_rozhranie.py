"""AI-RecepcneRozhranie: HTTP REST podľa approved contractov servisne-tickety (INT-001, INT-002)
a stav-izby 0.1.0 (INT-003, INT-004).

Autentifikácia: AC-HotelovaAplikacia po prihlásení pošle rolu v hlavičke X-Role (profil).
Chýbajúca rola -> 401; rola bez oprávnenia (aj neznáma hodnota) -> 403 (ADR-004).
Chyby: application/problem+json. Bez retry a bez idempotency key (QR-001, QR-003).
"""
import json
from datetime import timezone
from urllib.parse import unquote
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import NamedTuple

from udrzba_a_servis.domena import NeplatnyPrechod, ROLA_PRACOVNIK_UDRZBY
from udrzba_a_servis.sluzby import (NeopravnenyPristup, NeplatnyVstup, TicketNenajdeny)
from udrzba_a_servis.uloziste import UlozisteNedostupne

ZAKLAD = "servisne-tickety"
ZAKLAD_IZIEB = "stavy-izieb"


class Odpoved(NamedTuple):
    status: int
    telo: object
    typ: str


def _cas(dt):
    return dt.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def ticket_na_json(t):
    return {
        "idTicketu": t.id_ticketu,
        "cisloIzby": t.cislo_izby,
        "popis": t.popis,
        "nahlasil": t.nahlasil,
        "vytvoreneKedy": _cas(t.vytvorene_kedy),
        "stav": t.stav,
        "historiaStavov": [
            {"doStavu": z.do_stavu, "kym": z.kym, "kedy": _cas(z.kedy)} for z in t.historia_stavov
        ],
    }


def stav_izby_na_json(s):
    return {
        "cisloIzby": s.cislo,
        "stav": s.stav,
        "zmenil": s.zmenil,
        "zmeneneKedy": _cas(s.zmenene_kedy) if s.zmenene_kedy is not None else None,
    }


def _chyba(status, nazov, detail):
    return Odpoved(status, {"type": "about:blank", "title": nazov, "status": status, "detail": detail},
                   "application/problem+json")


_CHYBY = (
    (NeopravnenyPristup, 403, "Chýbajúce oprávnenie"),
    (NeplatnyVstup, 400, "Neplatný vstup"),
    (TicketNenajdeny, 404, "Ticket neexistuje"),
    (NeplatnyPrechod, 409, "Konflikt stavu"),
    (UlozisteNedostupne, 503, "Služba je dočasne nedostupná"),
)


class RecepcneRozhranie:
    def __init__(self, servisne_tickety, sprava_uloh, stav_izieb):
        self._servisne = servisne_tickety   # AS-ServisneTickety (INT-001)
        self._sprava = sprava_uloh          # AS-SpravaUlohAPoziadaviekUdrzby (INT-002)
        self._izby = stav_izieb             # AS-RealTimeStavIzieb (INT-003, INT-004)

    def _sluzba_pre_citanie(self, rola):
        # Čítanie obsluhuje služba podľa actora; neznáma rola skončí v AS-ServisneTickety ako 403.
        return self._sprava if rola == ROLA_PRACOVNIK_UDRZBY else self._servisne

    def spracuj(self, metoda, cesta, rola, telo_bajty) -> Odpoved:
        casti = [c for c in cesta.split("?")[0].split("/") if c]
        if not casti or casti[0] not in (ZAKLAD, ZAKLAD_IZIEB) or len(casti) > 3                 or (len(casti) == 3 and casti[2] != "zmeny-stavu"):
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if casti[0] == ZAKLAD:
            operacie = {
                (1, "POST"): self._vytvorit, (1, "GET"): self._zoznam,
                (2, "GET"): self._zobrazit, (3, "POST"): self._zmenit_stav,
            }
        else:
            operacie = {
                (1, "GET"): self._zoznam_izieb, (2, "GET"): self._zobrazit_izbu,
                (3, "POST"): self._zaznamenat_stav_izby,
            }
        operacia = operacie.get((len(casti), metoda))
        if operacia is None:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola; používateľ sa musí prihlásiť.")
        rola = rola.strip()
        try:
            return operacia(rola, casti, self._json(telo_bajty))
        except tuple(t for t, _, _ in _CHYBY) as e:
            for typ, status, nazov in _CHYBY:
                if isinstance(e, typ):
                    return _chyba(status, nazov, str(e) or nazov)
            raise

    @staticmethod
    def _json(telo_bajty):
        # Neplatný JSON sa vyhodnotí až po kontrole oprávnenia (poradie 401, 403, 400).
        try:
            return json.loads(telo_bajty.decode("utf-8")) if telo_bajty else None
        except ValueError:
            return None

    def _vytvorit(self, rola, casti, data):
        return Odpoved(201, ticket_na_json(self._servisne.vytvorit(rola, data)), "application/json")

    def _zoznam(self, rola, casti, data):
        tickety = self._sluzba_pre_citanie(rola).zoznam(rola)
        return Odpoved(200, [ticket_na_json(t) for t in tickety], "application/json")

    def _zobrazit(self, rola, casti, data):
        return Odpoved(200, ticket_na_json(self._sluzba_pre_citanie(rola).zobrazit(rola, casti[1])),
                       "application/json")

    def _zmenit_stav(self, rola, casti, data):
        return Odpoved(201, ticket_na_json(self._sprava.zmenit_stav(rola, casti[1], data)), "application/json")

    def _zoznam_izieb(self, rola, casti, data):
        return Odpoved(200, [stav_izby_na_json(s) for s in self._izby.zoznam(rola)], "application/json")

    def _zobrazit_izbu(self, rola, casti, data):
        return Odpoved(200, stav_izby_na_json(self._izby.zobrazit(rola, unquote(casti[1]))), "application/json")

    def _zaznamenat_stav_izby(self, rola, casti, data):
        return Odpoved(201, stav_izby_na_json(self._izby.zaznamenat(rola, unquote(casti[1]), data)),
                       "application/json")


def vytvor_server(rozhranie: RecepcneRozhranie, host="127.0.0.1", port=0) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def _obsluz(self):
            try:
                dlzka = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                dlzka = 0
            telo = self.rfile.read(dlzka) if dlzka > 0 else b""
            odpoved = rozhranie.spracuj(self.command, self.path, self.headers.get("X-Role"), telo)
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

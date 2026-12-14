"""HTTP REST podľa approved contractu it-tickety 0.1.0.

Rola prichádza v hlavičke X-Role; spôsob prihlásenia sa neurčuje (profil, security.it_tickets).
Poradie kontrol 401, 403, 400, 404, 409; nedostupnosť 503. Bez retry a idempotency key (QR-027).
Server je tu, aby rozhranie nezáviselo od sledovanej Hotelovej aplikácie.
"""
import json
from datetime import timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import NamedTuple
from urllib.parse import unquote

from .domena import NeopravnenyPristup, NeplatnyVstup, TicketNenajdeny, TicketUzVyrieseny
from .uloziste import UlozisteNedostupne

ZAKLAD = "it-tickety"


class Odpoved(NamedTuple):
    status: int
    telo: object
    typ: str


def _zaznam(z):
    if z is None:
        return None
    return {"kto": z.kto,
            "kedy": z.kedy.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")}


def ticket_na_json(t):
    return {"idTicketu": t.id_ticketu, "ciel": t.ciel, "popis": t.popis, "zdroj": t.zdroj, "stav": t.stav,
            "vytvorene": _zaznam(t.vytvorene), "vyriesene": _zaznam(t.vyriesene)}


def _odpoved(status, telo):
    return Odpoved(status, telo, "application/json")


def _chyba(status, nazov, detail):
    return Odpoved(status, {"type": "about:blank", "title": nazov, "status": status, "detail": detail},
                   "application/problem+json")


class RozhranieItTicketov:
    def __init__(self, tickety):
        self._tickety = tickety

    def spracuj(self, metoda, cesta, rola, telo_bajty) -> Odpoved:
        operacie = self._operacie([c for c in cesta.split("?")[0].split("/") if c], telo_bajty)
        if operacie is None:
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if metoda not in operacie:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola.")
        try:
            return operacie[metoda](rola.strip())
        except NeopravnenyPristup as e:
            return _chyba(403, "Chýbajúce oprávnenie", str(e))
        except NeplatnyVstup as e:
            return _chyba(400, "Neplatný vstup", str(e))
        except TicketNenajdeny as e:
            return _chyba(404, "IT ticket neexistuje", str(e))
        except TicketUzVyrieseny as e:
            return _chyba(409, "Konflikt stavu", str(e))
        except UlozisteNedostupne:
            return _chyba(503, "Služba je dočasne nedostupná", "Služba je dočasne nedostupná; zopakujte akciu.")

    def _operacie(self, casti, telo_bajty):
        """Operácie pre cestu podľa metódy, alebo None pre neznámu cestu."""
        s = self._tickety
        if casti == [ZAKLAD]:
            return {"GET": lambda r: _odpoved(200, [ticket_na_json(t) for t in s.zobrazit(r)]),
                    "POST": lambda r: _odpoved(201, ticket_na_json(s.vytvorit(r, telo_bajty)))}
        if len(casti) == 3 and casti[0] == ZAKLAD and casti[2] == "vyriesenia":
            return {"POST": lambda r: _odpoved(201, ticket_na_json(s.vyriesit(r, unquote(casti[1]), telo_bajty)))}
        return None


def vytvor_server(rozhranie, host="127.0.0.1", port=0) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def _telo_po_castiach(self):
            """Telo s Transfer-Encoding: chunked. Nečitateľné telo sa berie ako neprázdne neplatné."""
            casti = []
            while True:
                try:
                    dlzka = int(self.rfile.readline(65537).split(b";")[0].strip(), 16)
                except ValueError:
                    dlzka = -1
                if dlzka < 0:
                    self.close_connection = True
                    return b"\x00"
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
            odpoved = rozhranie.spracuj(self.command, self.path, self.headers.get("X-Role"), self._telo())
            obsah = json.dumps(odpoved.telo, ensure_ascii=False).encode("utf-8")
            self.send_response(odpoved.status)
            self.send_header("Content-Type", odpoved.typ)
            self.send_header("Content-Length", str(len(obsah)))
            self.end_headers()
            self.wfile.write(obsah)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _obsluz

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer((host, port), Handler)

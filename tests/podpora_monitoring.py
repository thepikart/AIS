"""Podpora testov monitoringu: náhrada cieľov, nespoľahlivé úložisko a HTTP server monitoringu."""
import http.client
import json
import threading
import unittest
from datetime import datetime, timezone
from typing import NamedTuple

import podpora  # noqa: F401  (pridá src do sys.path)

from monitorovaci_system.rozhranie import RozhranieItTicketov, vytvor_server
from monitorovaci_system.sluzby import ItTicketySluzba, MonitorovanieSluzba
from monitorovaci_system.uloziste import PametoveUlozisteItTicketov, UlozisteNedostupne

INZINIER = "ROLE-DevOpsCloudInzinier"
RECEPCNY = "ACT-Recepcny"
APLIKACIA, BRANA = "HotelovaAplikacia", "IntegracnaBrana"
ZAKLAD = "/it-tickety"


class NespolahliveUlozisteItTicketov(PametoveUlozisteItTicketov):
    """Simuluje dočasnú nedostupnosť služby IT ticketov (QR-027)."""
    nedostupne = False

    def _kontrola(self):
        if self.nedostupne:
            raise UlozisteNedostupne()

    def pridat(self, ticket):
        self._kontrola()
        super().pridat(ticket)

    def pridat_automaticke(self, tickety):
        self._kontrola()
        return super().pridat_automaticke(tickety)

    def zoznam(self):
        self._kontrola()
        return super().zoznam()

    def vyriesit(self, id_ticketu, zaznam):
        self._kontrola()
        return super().vyriesit(id_ticketu, zaznam)


class Vysledok(NamedTuple):
    status: int
    typ: str
    telo: object


class MonitoringTestCase(unittest.TestCase):
    def setUp(self):
        self.uloziste = NespolahliveUlozisteItTicketov()
        self.teraz = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
        self.neodpoveda = set()   # náhrada sledovaných cieľov
        self.monitorovanie = MonitorovanieSluzba(self.uloziste, lambda ciel: ciel not in self.neodpoveda,
                                                 hodiny=lambda: self.teraz)
        server = vytvor_server(RozhranieItTicketov(ItTicketySluzba(self.uloziste, hodiny=lambda: self.teraz)))
        vlakno = threading.Thread(target=server.serve_forever, daemon=True)
        vlakno.start()

        def zastav():
            server.shutdown()
            server.server_close()
            vlakno.join(5)

        self.addCleanup(zastav)
        self.port = server.server_address[1]

    def volaj(self, metoda, cesta, rola=None, telo=None, surove=None):
        hlavicky = {} if rola is None else {"X-Role": rola}
        if telo is not None:
            surove = json.dumps(telo).encode("utf-8")
        spojenie = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            spojenie.request(metoda, cesta, body=surove, headers=hlavicky)
            odpoved = spojenie.getresponse()
            return Vysledok(odpoved.status, odpoved.getheader("Content-Type"), json.loads(odpoved.read()))
        finally:
            spojenie.close()

    # pomocníci
    def zaloz(self, ciel=APLIKACIA, popis="Pomalá odozva", rola=INZINIER, surove=None):
        telo = None if surove is not None else {"ciel": ciel, "popis": popis}
        return self.volaj("POST", ZAKLAD, rola, telo, surove)

    def zobraz(self, rola=INZINIER):
        return self.volaj("GET", ZAKLAD, rola)

    def vyries(self, id_ticketu, rola=INZINIER, surove=None):
        return self.volaj("POST", f"{ZAKLAD}/{id_ticketu}/vyriesenia", rola, surove=surove)

    def kontrola(self, *neodpoveda):
        self.neodpoveda = set(neodpoveda)
        return self.monitorovanie.skontrolovat_dostupnost()

    def tickety(self):
        return self.zobraz().telo

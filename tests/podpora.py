"""Podpora testov: HTTP server nad in-memory úložiskom a klient posielajúci hlavičku X-Role (profil)."""
import http.client
import json
import os
import sys
import threading
import unittest
from typing import NamedTuple

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from hotelova_aplikacia.recepcne_rozhranie import RecepcneRozhranie, vytvor_server  # noqa: E402
from udrzba_a_servis.sluzby import (RealTimeStavIzbiebSluzba, ServisneTicketySluzba,  # noqa: E402
                                    SpravaUlohAPoziadaviekUdrzbySluzba)
from udrzba_a_servis.uloziste import (PametoveUloziste, PametoveUlozisteStavovIzieb,  # noqa: E402
                                      UlozisteNedostupne)

RECEPCNY = "ACT-Recepcny"
UDRZBA = "ACT-PracovnikUdrzby"
ZAKLAD = "/servisne-tickety"
ZAKLAD_IZIEB = "/stavy-izieb"


class NespolahliveUloziste(PametoveUloziste):
    """Simuluje dočasnú nedostupnosť úložiska (QR-001)."""
    nedostupne = False

    def _kontrola(self):
        if self.nedostupne:
            raise UlozisteNedostupne()

    def pridat(self, ticket):
        self._kontrola()
        super().pridat(ticket)

    def najst(self, id_ticketu):
        self._kontrola()
        return super().najst(id_ticketu)

    def zoznam(self):
        self._kontrola()
        return super().zoznam()

    def upravit(self, id_ticketu, zmena):
        self._kontrola()
        return super().upravit(id_ticketu, zmena)


class NespolahliveUlozisteIzieb(PametoveUlozisteStavovIzieb):
    """Simuluje dočasnú nedostupnosť úložiska stavov izieb (QR-003)."""
    nedostupne = False

    def _kontrola(self):
        if self.nedostupne:
            raise UlozisteNedostupne()

    def najst(self, cislo):
        self._kontrola()
        return super().najst(cislo)

    def zoznam(self):
        self._kontrola()
        return super().zoznam()

    def zaznamenat(self, cislo, zmena):
        self._kontrola()
        return super().zaznamenat(cislo, zmena)


class Vysledok(NamedTuple):
    status: int
    typ: str
    telo: object


class ProstredieTestCase(unittest.TestCase):
    def setUp(self):
        self.uloziste = NespolahliveUloziste()
        self.uloziste_izieb = NespolahliveUlozisteIzieb()
        rozhranie = RecepcneRozhranie(ServisneTicketySluzba(self.uloziste),
                                      SpravaUlohAPoziadaviekUdrzbySluzba(self.uloziste),
                                      RealTimeStavIzbiebSluzba(self.uloziste_izieb))
        self.server = vytvor_server(rozhranie)
        self.port = self.server.server_address[1]
        self.vlakno = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.vlakno.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.vlakno.join(5)

    def volaj(self, metoda, cesta, rola=None, telo=None, surove=None):
        hlavicky = {}
        if rola is not None:
            hlavicky["X-Role"] = rola
        obsah = surove
        if telo is not None:
            obsah = json.dumps(telo).encode("utf-8")
            hlavicky["Content-Type"] = "application/json"
        spojenie = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            spojenie.request(metoda, cesta, body=obsah, headers=hlavicky)
            odpoved = spojenie.getresponse()
            surovy = odpoved.read()
            return Vysledok(odpoved.status, odpoved.getheader("Content-Type"),
                            json.loads(surovy) if surovy else None)
        finally:
            spojenie.close()

    # pomocníci
    def vytvor(self, izba="101", popis="Netesní kohútik"):
        v = self.volaj("POST", ZAKLAD, RECEPCNY, {"cisloIzby": izba, "popis": popis})
        self.assertEqual(v.status, 201, v.telo)
        return v.telo

    def zmen(self, id_ticketu, stav, rola=UDRZBA):
        return self.volaj("POST", f"{ZAKLAD}/{id_ticketu}/zmeny-stavu", rola, {"cielovyStav": stav})

    def dostan(self, id_ticketu, stav):
        """Privedie ticket do stavu (Nahlasena -> Prijata -> Vykonavana -> Vyriesena)."""
        for krok in ("Prijata", "Vykonavana", "Vyriesena"):
            if self.nacitaj(id_ticketu)["stav"] == stav:
                break
            self.assertEqual(self.zmen(id_ticketu, krok).status, 201)

    def nacitaj(self, id_ticketu, rola=RECEPCNY):
        v = self.volaj("GET", f"{ZAKLAD}/{id_ticketu}", rola)
        self.assertEqual(v.status, 200, v.telo)
        return v.telo

    # pomocníci pre stav izby
    def zaznamenaj(self, izba, stav, rola=UDRZBA):
        return self.volaj("POST", f"{ZAKLAD_IZIEB}/{izba}/zmeny-stavu", rola, {"cielovyStav": stav})

    def stav_izby(self, izba, rola=RECEPCNY):
        v = self.volaj("GET", f"{ZAKLAD_IZIEB}/{izba}", rola)
        self.assertEqual(v.status, 200, v.telo)
        return v.telo

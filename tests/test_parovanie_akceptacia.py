"""Acceptance testy R-IntegraciaBankovychVypisov: scenáre SC-158..179 (US-018, US-019, US-020)."""
import threading
import unittest

from podpora import MANAZER, RECEPCNY, UDRZBA, UCTOVNIK, ParovanieTestCase


class NacitanieTest(ParovanieTestCase):
    def setUp(self):
        super().setUp()
        self.cislo = self.faktura_265()

    def stav(self, id_transakcie="TX-1"):
        t = self.transakcia(id_transakcie).telo
        return t["stav"], t["cisloFaktury"], t["sposobParovania"]

    def test_sc158_automaticke_sparovanie(self):
        povodna = self.faktura(self.cislo).telo
        self.platba()
        self.assertEqual(self.nacitane(), (1, 1, 0))
        self.assertEqual(self.stav(), ("Sparovana", "2026-0001", "Automaticke"))
        self.assertEqual(self.faktura(self.cislo).telo, povodna)

    def test_sc159_nezhoda(self):
        self.platba("TX-1", suma=264.99)
        self.platba("TX-2", vs="20269999")
        self.platba("TX-3", vs="")
        self.assertEqual(self.nacitane(), (3, 0, 0))
        for t in ("TX-1", "TX-2", "TX-3"):
            self.assertEqual(self.stav(t), ("Nesparovana", None, None))

    def test_sc160_dve_platby_pre_jednu_fakturu(self):
        self.platba("TX-A", datum="2026-12-02")
        self.platba("TX-B", datum="2026-12-01")
        self.assertEqual(self.nacitane(), (2, 1, 0))
        self.assertEqual(self.stav("TX-B")[0], "Sparovana")
        self.assertEqual(self.stav("TX-A")[0], "Nesparovana")

    def test_sc161_ulozena_platba_sa_neulozi_znova(self):
        self.platba()
        self.nacitane()
        povodna = self.transakcia().telo
        self.banka.platby.clear()
        self.platba(suma=10, vs=None, platitel="Iný")
        self.assertEqual(self.nacitane(), (0, 0, 1))
        self.assertEqual(self.transakcie().telo["transakcie"], [povodna])

    def test_sc162_mimo_rozsahu(self):
        self.platba("TX-1", suma=-265)
        self.platba("TX-2", mena="CZK")
        self.assertEqual(self.nacitane(), (0, 0, 0))
        self.assertEqual(self.transakcie().telo["transakcie"], [])

    def test_sc163_neplatna_nezablokuje_ostatne(self):
        chyby = [{"id_transakcie": None}, {"datum": None}, {"suma": 1000000000.01}, {"suma": 1.005},
                 {"vs": "1" * 11}, {"platitel": "a" * 201}]
        for i, chyba in enumerate(chyby):
            with self.subTest(chyba=chyba):
                self.banka.platby.clear()
                self.platba(f"OK-{i}", vs=None)
                self.platba(**{"id_transakcie": f"ZLA-{i}", **chyba})
                self.assertEqual(self.nacitane(), (1, 0, 1))
                self.assertEqual(self.transakcia(f"OK-{i}").status, 200)
                self.assertEqual(self.transakcia(f"ZLA-{i}").status, 404)

    def test_sc164_platba_pred_fakturou_ostane_nesparovana(self):
        self.platba(vs="20260002")
        self.nacitane()
        self.assertEqual(self.faktura_265("R2"), "2026-0002")
        self.assertEqual(self.nacitane(), (0, 0, 1))
        self.assertEqual(self.stav()[0], "Nesparovana")

    def test_sc165_nedostupna_banka(self):
        self.platba()
        self.banka.nedostupne = True
        v = self.nacitaj_banku()
        self.assertEqual((v.status, v.typ), (503, "application/problem+json"))
        self.assertEqual(self.transakcie().telo["transakcie"], [])
        self.banka.nedostupne = False
        self.assertEqual(self.nacitane(), (1, 1, 0))

    def test_sc177_pocet_preskocenych(self):
        self.platba("ULOZENA", vs=None)
        self.nacitane()
        self.platba("NOVA", vs=None)
        self.platba("NEPLATNA", datum=None)
        self.platba("ODCH", suma=-5)
        self.platba("CZK", mena="CZK")
        self.platba("NULA", suma=0)
        self.assertEqual(self.nacitane(), (1, 0, 2))

    def test_sc179_variabilny_symbol_presne(self):
        for i, vs in enumerate(("0020260001", "20260001 ", "2026-0001")):
            self.platba(f"TX-{i}", vs=vs)
        self.assertEqual(self.nacitane(), (3, 0, 0))


class RucneParovanieTest(ParovanieTestCase):
    def setUp(self):
        super().setUp()
        self.cislo = self.faktura_265()

    def nesparovana(self, id_transakcie="TX-1", suma=265):
        self.platba(id_transakcie, suma=suma, vs=None)
        self.nacitane()

    def zamietnute(self, v, dovod):
        self.assertEqual((v.status, v.typ), (409, "application/problem+json"), v.telo)
        self.assertEqual(v.telo["dovod"], dovod)

    def test_sc166_rucne_sparovanie(self):
        self.nesparovana()
        v = self.sparuj()
        self.assertEqual(v.status, 200, v.telo)
        self.assertEqual((v.telo["stav"], v.telo["cisloFaktury"], v.telo["sposobParovania"]),
                         ("Sparovana", self.cislo, "Rucne"))

    def test_sc167_zamietnute_parovanie(self):
        self.nesparovana("MALA", 200)
        self.zamietnute(self.sparuj("MALA"), "SumaNesedi")
        self.nesparovana("PRVA")
        self.nesparovana("DRUHA")
        self.assertEqual(self.sparuj("PRVA").status, 200)
        self.zamietnute(self.sparuj("DRUHA"), "FakturaUzSparovana")
        self.zamietnute(self.sparuj("PRVA"), "TransakciaUzSparovana")
        self.assertEqual(self.transakcia("DRUHA").telo["stav"], "Nesparovana")

    def test_sc168_neznamy_zaznam(self):
        self.assertEqual(self.sparuj("NEZNAMA").status, 404)
        self.nesparovana()
        v = self.sparuj(cislo="2026-9999")
        self.assertEqual((v.status, v.telo["title"]), (404, "Faktúra neexistuje"))

    def test_sc169_subezne_parovanie(self):
        self.nesparovana("A")
        self.nesparovana("B")
        bariera, kody = threading.Barrier(2), []

        def pokus(t):
            bariera.wait()
            kody.append(self.sparuj(t).status)

        vlakna = [threading.Thread(target=pokus, args=(t,)) for t in "AB"]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(10)
        self.assertEqual(sorted(kody), [200, 409])

    def test_sc170_zrusenie_automatickeho_aj_rucneho(self):
        povodna = self.faktura(self.cislo).telo
        self.platba()
        self.nacitane()
        for _ in ("automaticke", "rucne"):
            v = self.zrus()
            self.assertEqual(v.status, 200, v.telo)
            self.assertEqual((v.telo["stav"], v.telo["cisloFaktury"], v.telo["sposobParovania"]),
                             ("Nesparovana", None, None))
            self.assertEqual(self.sparuj().status, 200)
        self.assertEqual(self.faktura(self.cislo).telo, povodna)

    def test_sc178_zrusenie_nesparovanej(self):
        self.nesparovana()
        self.zamietnute(self.zrus(), "TransakciaNesparovana")


class CitanieAOpravneniaTest(ParovanieTestCase):
    def test_sc171_zoznam_zoradeny(self):
        self.faktura_265()
        self.platba("B", datum="2026-12-02", vs=None)
        self.platba("C", datum="2026-12-01", vs=None)
        self.platba("A", datum="2026-12-02")
        self.nacitane()
        zoznam = self.transakcie().telo["transakcie"]
        self.assertEqual([t["idTransakcie"] for t in zoznam], ["C", "A", "B"])
        self.assertEqual({t["stav"] for t in zoznam}, {"Sparovana", "Nesparovana"})

    def test_sc172_detail(self):
        self.faktura_265()
        self.platba()
        self.nacitane()
        self.assertEqual(self.transakcia().telo, {
            "idTransakcie": "TX-1", "datum": "2026-12-01", "suma": 265, "variabilnySymbol": "20260001",
            "platitel": "Jana Nováková", "stav": "Sparovana", "cisloFaktury": "2026-0001",
            "sposobParovania": "Automaticke", "zmenil": UCTOVNIK, "zmeneneKedy": "2026-12-13T12:00:00.000Z"})

    def test_sc173_prazdny_zoznam(self):
        v = self.transakcie()
        self.assertEqual((v.status, v.telo), (200, {"transakcie": []}))

    def test_sc174_ina_rola(self):
        self.platba(vs=None)
        self.nacitane()
        self.platba("NOVA", vs=None)
        for rola in (RECEPCNY, UDRZBA, MANAZER, "NEZNAMA"):
            with self.subTest(rola=rola):
                for v in (self.nacitaj_banku(rola), self.transakcie(rola), self.transakcia(rola=rola),
                          self.sparuj(rola=rola), self.zrus(rola=rola)):
                    self.assertEqual((v.status, v.typ), (403, "application/problem+json"))
        self.assertEqual(len(self.transakcie().telo["transakcie"]), 1)

    def test_sc175_neprihlaseny(self):
        for v in (self.transakcie(None), self.transakcia(rola=None), self.nacitaj_banku(None),
                  self.sparuj(rola=None), self.zrus(rola=None)):
            self.assertEqual(v.status, 401)

    def test_sc176_opravnenie_pred_existenciou(self):
        self.assertEqual(self.transakcia("NEEXISTUJE", RECEPCNY).status, 403)


if __name__ == "__main__":
    unittest.main()

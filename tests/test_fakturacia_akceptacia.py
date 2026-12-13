"""Acceptance testy R-AutomatickeVystavovanieFaktur: scenáre SC-128..155 (US-016, US-017)."""
import threading
import unittest
from dataclasses import replace
from datetime import date, datetime, timezone
from decimal import Decimal

from podpora import MANAZER, RECEPCNY, UCTOVNIK, UDRZBA, FakturaTestCase

from manazment_a_cenotvorba.domena import Tarifa


class VystavenieFakturyTest(FakturaTestCase):
    def nevznikla(self, v, status, dovod=None):
        self.assertEqual(v.status, status, v.telo)
        self.assertEqual(v.typ, "application/problem+json")
        if dovod:
            self.assertEqual(v.telo["dovod"], dovod)
        self.assertEqual(self.faktury().telo["faktury"], [])

    def chyba_udaj(self, v, udaj, problem="Chyba"):
        self.nevznikla(v, 409, "ChybajuciAleboNeplatnyUdaj")
        self.assertIn((udaj, problem), [(u["udaj"], u["problem"]) for u in v.telo["udaje"]])

    def test_sc128_faktura_za_ubytovanie_a_spotrebu(self):
        self.aktivny_cennik()
        self.odhlasena()
        self.spotreba()
        f = self.vystavena()
        self.assertEqual(f["polozkyUbytovania"],
                         [{"typIzby": "dvojlôžková", "cenaZaNoc": 80, "pocetNoci": 3, "suma": 240}])
        self.assertEqual(f["polozkySpotreby"],
                         [{"nazovPolozky": "Obed", "mnozstvo": 2, "jednotkovaCena": 12.5, "suma": 25}])
        self.assertEqual(f["sumaSpolu"], 265)
        self.assertEqual((f["cisloFaktury"], f["vystaveneKedy"], f["idRezervacie"], f["menoHosta"], f["izba"],
                          f["od"], f["do"], f["stav"], f["vystavil"]),
                         ("2026-0001", "2026-12-13T12:00:00.000Z", "R1", "Jana Nováková", "101",
                          "2026-06-10", "2026-06-12", "Vystavena", UCTOVNIK))

    def test_sc129_bez_spotreby(self):
        self.aktivny_cennik()
        self.odhlasena()
        self.assertEqual(self.vystavena()["polozkySpotreby"], [])

    def test_sc130_dva_aktivne_cenniky(self):
        self.aktivny_cennik(do="2026-08-31", cena=80)
        self.aktivny_cennik(od="2026-09-01", cena=60)
        self.odhlasena(od=date(2026, 8, 30), do=date(2026, 9, 2))
        f = self.vystavena()
        self.assertEqual([(p["cenaZaNoc"], p["pocetNoci"]) for p in f["polozkyUbytovania"]], [(80, 2), (60, 2)])
        self.assertEqual(f["sumaSpolu"], 280)

    def test_sc131_jediny_den(self):
        self.aktivny_cennik()
        self.odhlasena(do=date(2026, 6, 10))
        f = self.vystavena()
        self.assertEqual((f["polozkyUbytovania"][0]["pocetNoci"], f["sumaSpolu"]), (1, 80))

    def test_sc132_typ_izby_bez_ohladu_na_velkost_pismen(self):
        self.aktivny_cennik()
        self.odhlasena(typ=" Dvojlôžková ")
        f = self.vystavena()
        self.assertEqual((f["polozkyUbytovania"][0]["typIzby"], f["sumaSpolu"]), ("Dvojlôžková", 240))

    def test_sc133_noc_bez_cennika(self):
        self.aktivny_cennik(do="2026-06-11")
        self.odhlasena()
        v = self.vystav()
        self.chyba_udaj(v, "cenaZaNoc")
        self.assertEqual([u["den"] for u in v.telo["udaje"]], ["2026-06-12"])

    def test_sc134_cennik_v_stave_koncept(self):
        self.novy_cennik(od="2026-01-01", do="2026-12-31")
        self.odhlasena()
        self.chyba_udaj(self.vystav(), "cenaZaNoc")

    def test_sc135_chyba_tarifa_pre_typ_izby(self):
        self.aktivny_cennik(typ="apartmán")
        self.odhlasena()
        v = self.vystav()
        self.chyba_udaj(v, "cenaZaNoc")
        self.assertIn("typ izby dvojlôžková", v.telo["detail"])

    def test_sc136_bez_typu_izby(self):
        self.aktivny_cennik()
        self.odhlasena(typ=None)
        self.chyba_udaj(self.vystav(), "typIzby")

    def test_sc137_neodhlasena_rezervacia(self):
        self.aktivny_cennik()
        for i, stav in enumerate(("Rezervovana", "Ubytovana")):
            with self.subTest(stav=stav):
                self.odhlasena(f"R{i}", stav=stav)
                self.nevznikla(self.vystav(f"R{i}"), 409, "RezervaciaNieJeOdhlasena")

    def test_sc138_neznama_rezervacia(self):
        self.nevznikla(self.vystav("NEEXISTUJE"), 404)

    def test_sc139_druha_faktura(self):
        self.aktivny_cennik()
        self.odhlasena()
        povodna = self.vystavena()
        v = self.vystav()
        self.assertEqual((v.status, v.telo["dovod"]), (409, "FakturaExistuje"))
        self.assertEqual(self.faktury().telo["faktury"], [povodna])

    def test_sc140_subezne_vystavenie(self):
        self.aktivny_cennik()
        self.odhlasena()
        vysledky = []
        vlakna = [threading.Thread(target=lambda: vysledky.append(self.vystav())) for _ in range(2)]
        for t in vlakna:
            t.start()
        for t in vlakna:
            t.join(10)
        self.assertEqual(sorted(v.status for v in vysledky), [201, 409])
        self.assertEqual(len(self.faktury().telo["faktury"]), 1)

    def test_sc141_neskorsie_zmeny_fakturu_nemenia(self):
        id_cennika = self.aktivny_cennik()
        self.odhlasena()
        povodna = self.vystavena()
        self.assertEqual(self.deaktivuj(id_cennika).status, 201)
        self.assertEqual(self.uprav_cennik(id_cennika, self.udaje(
            od="2026-01-01", do="2026-12-31", polozky=[{"typIzby": "dvojlôžková", "cenaZaNoc": 999}])).status, 200)
        self.spotreba()
        self.assertEqual(self.faktura(povodna["cisloFaktury"]).telo, povodna)

    def test_sc142_check_out_fakturu_nevystavi(self):
        self.odhlasena(stav="Ubytovana")
        self.assertEqual(self.check_out("R1").status, 201)
        self.assertEqual(self.faktury().telo["faktury"], [])

    def test_sc143_nedostupny_zdroj(self):
        self.aktivny_cennik()
        self.odhlasena()
        for zdroj in ("uloziste_rezervacii", "uloziste_cennikov", "uloziste_spotreby"):
            with self.subTest(zdroj=zdroj):
                getattr(self, zdroj).nedostupne = True
                v = self.vystav()
                getattr(self, zdroj).nedostupne = False
                self.nevznikla(v, 503)
        self.assertEqual(self.vystavena()["cisloFaktury"], "2026-0001")   # ručné zopakovanie

    def test_sc144_nedostupna_fakturacia(self):
        self.aktivny_cennik()
        self.odhlasena()
        self.uloziste_faktur.nedostupne = True
        v = self.vystav()
        self.uloziste_faktur.nedostupne = False
        self.nevznikla(v, 503)

    def test_sc148_cisla_v_rade_za_rok(self):
        self.aktivny_cennik()
        self.odhlasena("R1")
        self.odhlasena("R2")
        self.assertEqual(self.vystavena("R1")["cisloFaktury"], "2026-0001")
        self.assertEqual(self.vystavena("R2")["cisloFaktury"], "2026-0002")

    def test_sc149_novy_rok_novy_rad(self):
        self.aktivny_cennik()
        self.odhlasena("R1")
        self.odhlasena("R2")
        self.vystavena("R1")
        self.teraz = datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(self.vystavena("R2")["cisloFaktury"], "2027-0001")

    def test_sc150_neplatny_konzumny_listok(self):
        self.aktivny_cennik()
        pripady = [("nazovPolozky", {"nazov": "  "}), ("mnozstvo", {"mnozstvo": 0}),
                   ("mnozstvo", {"mnozstvo": 1.5}), ("jednotkovaCena", {"cena": 0}),
                   ("jednotkovaCena", {"cena": 1.234}),
                   ("mnozstvo", {"mnozstvo": 10001}), ("jednotkovaCena", {"cena": 100000.01})]
        for i, (udaj, chyba) in enumerate(pripady):
            with self.subTest(chyba=chyba):
                self.odhlasena(f"R{i}")
                self.spotreba(f"R{i}", **chyba)
                self.chyba_udaj(self.vystav(f"R{i}"), udaj, "Neplatny")

    def test_sc157_tarifa_nad_limit(self):
        # sprava-cennikov 0.2.0 takú cenu neprijme; fakturácia ju zamietne aj vtedy, keď už je uložená.
        id_cennika = self.aktivny_cennik()
        self.uloziste_cennikov.upravit(id_cennika, lambda c, _: replace(c, udaje=replace(
            c.udaje, polozky=(Tarifa("dvojlôžková", Decimal("1e999999")),))))
        self.odhlasena(od=date(2026, 6, 1), do=date(2026, 6, 30))
        v = self.vystav()
        self.chyba_udaj(v, "cenaZaNoc", "Neplatny")
        self.assertEqual(len(v.telo["udaje"]), 1)

    def test_sc151_rovnaka_cena_jedna_polozka(self):
        self.aktivny_cennik(do="2026-06-10")
        self.aktivny_cennik(od="2026-06-11")
        self.odhlasena()
        self.assertEqual([p["pocetNoci"] for p in self.vystavena()["polozkyUbytovania"]], [3])


class CitanieFakturTest(FakturaTestCase):
    def setUp(self):
        super().setUp()
        self.aktivny_cennik()
        self.odhlasena("R1")
        self.odhlasena("R2")

    def test_sc145_zobrazenie(self):
        f = self.vystavena()
        v = self.faktura(f["cisloFaktury"])
        self.assertEqual((v.status, v.telo), (200, f))
        self.assertEqual((v.telo["vystavil"], v.telo["vystaveneKedy"]), (UCTOVNIK, "2026-12-13T12:00:00.000Z"))

    def test_sc146_ina_rola(self):
        cislo = self.vystavena()["cisloFaktury"]
        for rola in (RECEPCNY, UDRZBA, MANAZER):
            with self.subTest(rola=rola):
                for v in (self.vystav("R2", rola), self.faktury(rola), self.faktura(cislo, rola)):
                    self.assertEqual(v.status, 403, v.telo)
        self.assertEqual(len(self.faktury().telo["faktury"]), 1)

    def test_sc147_neprihlaseny(self):
        cislo = self.vystavena()["cisloFaktury"]
        for v in (self.faktura(cislo, None), self.faktury(None), self.vystav("R2", None)):
            self.assertEqual(v.status, 401, v.telo)

    def test_sc152_zoznam_podla_casu(self):
        # Neskorší čas sa vystaví ako prvý, aby poradie vloženia nezodpovedalo očakávanému.
        self.teraz = datetime(2026, 12, 14, 8, 0, tzinfo=timezone.utc)
        novsia = self.vystavena("R1")
        self.teraz = datetime(2026, 12, 13, 8, 0, tzinfo=timezone.utc)
        starsia = self.vystavena("R2")
        self.assertEqual(self.faktury().telo["faktury"], [starsia, novsia])

    def test_sc153_prazdny_zoznam(self):
        v = self.faktury()
        self.assertEqual((v.status, v.telo), (200, {"faktury": []}))

    def test_sc154_neexistujuca_faktura(self):
        for cislo in ("2026-9999", "nezmysel"):
            self.assertEqual(self.faktura(cislo).status, 404)

    def test_sc155_opravnenie_pred_existenciou(self):
        self.assertEqual(self.vystav("NEZNAMA", RECEPCNY).status, 403)


if __name__ == "__main__":
    unittest.main()

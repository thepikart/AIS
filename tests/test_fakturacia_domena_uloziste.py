"""Hraničné prípady BR-036, BR-040, BR-041, BR-044: vstup, poradie kontrol, číslovanie a súbeh."""
import threading
import unittest
from datetime import datetime, timezone

from podpora import RECEPCNY, FakturaTestCase

from fakturacia_a_uctovnictvo.domena import ROLA_UCTOVNIK, Faktura, Konflikt, over_spotrebu
from fakturacia_a_uctovnictvo.sluzby import FakturaciaSluzba
from fakturacia_a_uctovnictvo.uloziste import PametoveUlozisteFaktur
from evidencia_spotreby.uloziste import KonzumnyListok


class SpotrebaTest(unittest.TestCase):
    def problemy(self, nazov="Obed", mnozstvo=1, cena=1):
        return [(p["udaj"], p["problem"]) for p in over_spotrebu([KonzumnyListok("R", nazov, mnozstvo, cena)])[1]]

    def test_hranice(self):
        self.assertEqual(self.problemy(mnozstvo=2.0, cena=0.01), [])
        self.assertEqual(self.problemy(mnozstvo=10000, cena=100000), [])
        self.assertEqual(self.problemy(mnozstvo=10001), [("mnozstvo", "Neplatny")])
        self.assertEqual(self.problemy(cena=100000.01), [("jednotkovaCena", "Neplatny")])
        self.assertEqual(self.problemy(cena=1e30), [("jednotkovaCena", "Neplatny")])
        self.assertEqual(self.problemy(None, None, None), [("nazovPolozky", "Chyba"), ("mnozstvo", "Chyba"),
                                                           ("jednotkovaCena", "Chyba")])
        for hodnota in (True, -1, float("nan"), float("inf"), "2"):
            with self.subTest(hodnota=hodnota):
                self.assertEqual(self.problemy(mnozstvo=hodnota), [("mnozstvo", "Neplatny")])
                self.assertEqual(self.problemy(cena=hodnota), [("jednotkovaCena", "Neplatny")])


class CislovanieTest(unittest.TestCase):
    def setUp(self):
        self.uloziste = PametoveUlozisteFaktur()

    def vystav(self, id_rezervacie, kedy=datetime(2026, 5, 1, tzinfo=timezone.utc), chyba=False):
        def zostav(cislo, cas):
            if chyba:
                raise RuntimeError("zlyhanie pred uložením")
            return Faktura(cislo, cas, "rola", id_rezervacie, "meno", "101", cas.date(), cas.date(), (), ())
        return self.uloziste.vystavit(id_rezervacie, lambda: kedy, zostav)

    def test_neuspesny_pokus_cislo_nespotrebuje(self):
        self.vystav("R1")
        with self.assertRaises(RuntimeError):
            self.vystav("R2", chyba=True)
        with self.assertRaises(Konflikt):
            self.vystav("R1")
        self.assertEqual(self.vystav("R2").cislo_faktury, "2026-0002")

    def test_subezne_vystavenie_sa_neprekryva(self):
        # BR-034: oba pokusy sa stretnú pri zostavovaní, iba ak ich nič nedrží mimo (bez zámku).
        stretnutie, zamietnute = threading.Barrier(2), []

        def zostav(cislo, cas):
            try:
                stretnutie.wait(0.5)
            except threading.BrokenBarrierError:
                pass
            return Faktura(cislo, cas, "rola", "R1", "meno", "101", cas.date(), cas.date(), (), ())

        def pokus():
            try:
                self.uloziste.vystavit("R1", lambda: datetime(2026, 5, 1, tzinfo=timezone.utc), zostav)
            except Konflikt as e:
                zamietnute.append(e.dovod)

        vlakna = [threading.Thread(target=pokus) for _ in range(2)]
        for t in vlakna:
            t.start()
        for t in vlakna:
            t.join(10)
        self.assertEqual((len(self.uloziste.zoznam()), zamietnute), (1, ["FakturaExistuje"]))

    def test_rok_podla_utc(self):
        from datetime import timedelta
        kedy = datetime(2027, 1, 1, 0, 30, tzinfo=timezone(timedelta(hours=1)))
        self.assertEqual(self.vystav("R1", kedy).cislo_faktury, "2026-0001")

    def test_subeh_bez_medzier_a_duplicit(self):
        def pokus(i):
            try:
                self.vystav(f"R{i % 25}")
            except Konflikt:
                pass
        vlakna = [threading.Thread(target=pokus, args=(i,)) for i in range(100)]
        for t in vlakna:
            t.start()
        for t in vlakna:
            t.join(10)
        cisla = sorted(f.cislo_faktury for f in self.uloziste.zoznam())
        self.assertEqual(cisla, [f"2026-{n:04d}" for n in range(1, 26)])


class ZoradenieTest(unittest.TestCase):
    def test_rovnaky_cas_zoradi_cislo(self):
        kedy = datetime(2026, 5, 1, tzinfo=timezone.utc)
        faktury = [Faktura(f"2026-000{n}", kedy, "rola", f"R{n}", "meno", "101", kedy.date(), kedy.date(), (), ())
                   for n in (2, 1, 3)]

        class Uloziste:
            def zoznam(self):
                return faktury

        sluzba = FakturaciaSluzba(Uloziste(), None, None, None)
        self.assertEqual([f.cislo_faktury for f in sluzba.zoznam(ROLA_UCTOVNIK)],
                         ["2026-0001", "2026-0002", "2026-0003"])


class VstupAPoradieTest(FakturaTestCase):
    def test_neplatny_vstup(self):
        for telo in ({}, [], {"idRezervacie": ""}, {"idRezervacie": "  "}, {"idRezervacie": 1},
                     {"idRezervacie": "R1", "sumaSpolu": 1}):
            with self.subTest(telo=telo):
                self.assertEqual(self.vystav(telo=telo).status, 400)
        v = self.volaj("POST", "/faktury", "ROLE-UctovnikFinancnyPracovnik", surove=b"{zle")
        self.assertEqual(v.status, 400)

    def test_403_pred_400(self):
        self.assertEqual(self.vystav(telo={}, rola=RECEPCNY).status, 403)

    def test_stav_sa_posudi_pred_citanim_zdrojov(self):
        self.odhlasena(stav="Ubytovana")
        self.uloziste_cennikov.nedostupne = self.uloziste_spotreby.nedostupne = True
        self.assertEqual(self.vystav().status, 409)

    def test_vsetky_problemy_naraz(self):
        self.odhlasena(meno=None, typ=None)
        self.spotreba(mnozstvo=0)
        udaje = self.vystav().telo["udaje"]
        self.assertEqual([u["udaj"] for u in udaje], ["menoHosta", "typIzby", "mnozstvo"])

    def test_polozky_spotreby_v_poradi_zdroja(self):
        self.aktivny_cennik()
        self.odhlasena()
        for nazov in ("Zmrzlina", "Art", "Mlieko"):
            self.spotreba(nazov=nazov)
        self.assertEqual([p["nazovPolozky"] for p in self.vystavena()["polozkySpotreby"]],
                         ["Zmrzlina", "Art", "Mlieko"])

    def test_nedostupny_zdroj_sa_neopakuje(self):
        self.aktivny_cennik()
        self.odhlasena()
        for uloziste, metoda in ((self.uloziste_rezervacii, "najst"), (self.uloziste_cennikov, "zoznam"),
                                 (self.uloziste_spotreby, "pre_rezervaciu")):
            with self.subTest(metoda=metoda):
                povodna, volania = getattr(uloziste, metoda), []

                def pocitaj(*args, povodna=povodna, volania=volania):
                    volania.append(args)
                    return povodna(*args)

                setattr(uloziste, metoda, pocitaj)
                uloziste.nedostupne = True
                self.assertEqual(self.vystav().status, 503)
                uloziste.nedostupne = False
                setattr(uloziste, metoda, povodna)
                self.assertEqual(len(volania), 1)

    def test_vystavenie_nemeni_zdroje(self):
        self.aktivny_cennik()
        self.odhlasena()
        self.spotreba()

        def zdroje():
            return (self.cenniky().telo, [vars(r) for r in self.uloziste_rezervacii.zoznam()],
                    self.uloziste_spotreby.pre_rezervaciu("R1"))

        pred = zdroje()
        self.vystavena()
        self.assertEqual(zdroje(), pred)

    def test_nepodporovane_metody_a_cesty(self):
        self.assertEqual(self.volaj("PUT", "/faktury/2026-0001", "ROLE-UctovnikFinancnyPracovnik").status, 405)
        self.assertEqual(self.volaj("DELETE", "/faktury/2026-0001", "ROLE-UctovnikFinancnyPracovnik").status, 405)
        self.assertEqual(self.volaj("GET", "/faktury/a/b", "ROLE-UctovnikFinancnyPracovnik").status, 404)


if __name__ == "__main__":
    unittest.main()

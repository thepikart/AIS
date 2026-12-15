"""Unit testy domény a úložiska: LC-DO-ZaznamRezervacie, BR-012, BR-014, BR-016, BR-018."""
import sys
import threading
import unittest
from datetime import date, datetime, timezone

import podpora  # noqa: F401  (nastaví sys.path)
from recepcia_a_rezervacie.domena import (IzbaVUdrzbe, NeplatnyPrechodRezervacie, Rezervacia,  # noqa: E402
                                          ROLA_RECEPCNY, priznaky_dna)
from recepcia_a_rezervacie.porty import CitanieStavuIzieb, StavIzbNedostupny  # noqa: E402
from recepcia_a_rezervacie.sluzby import KalendarObsadenostiSluzba, NeopravnenyPristup  # noqa: E402
from recepcia_a_rezervacie.uloziste import PametoveUlozisteRezervacii  # noqa: E402

KEDY = datetime(2026, 12, 11, 8, 0, tzinfo=timezone.utc)


def rez(id_="R1", stav="Rezervovana", od=10, do=12):
    return Rezervacia(id_, "101", date(2026, 12, od), date(2026, 12, do), "HOST", stav)


class StavyIzieb(CitanieStavuIzieb):
    def __init__(self, **stavy):
        self.data = stavy

    def stav(self, cislo):
        return self.data.get(cislo, "Pripravena")

    def stavy(self):
        return dict(self.data)

    def zapisat_na_upratanie(self, cislo):
        if self.data.get(cislo) != "VUdrzbe":
            self.data[cislo] = "NaUpratanie"


class LifecycleTest(unittest.TestCase):
    def test_povolene_prechody(self):
        r = rez()
        r.check_in(ROLA_RECEPCNY, KEDY)
        self.assertEqual((r.stav, r.zmenil, r.zmenene_kedy), ("Ubytovana", ROLA_RECEPCNY, KEDY))
        r.check_out(ROLA_RECEPCNY, KEDY)
        self.assertEqual(r.stav, "Odhlasena")

    def test_nepovolene_prechody_nic_nezmenia(self):
        for stav, akcia in (("Rezervovana", "check_out"), ("Ubytovana", "check_in"), ("Odhlasena", "check_in"),
                            ("Odhlasena", "check_out")):
            with self.subTest(stav=stav, akcia=akcia):
                r = rez(stav=stav)
                with self.assertRaises(NeplatnyPrechodRezervacie):
                    getattr(r, akcia)(ROLA_RECEPCNY, KEDY)
                self.assertEqual((r.stav, r.zmenil, r.zmenene_kedy), (stav, None, None))

    def test_neplatna_rezervacia(self):
        with self.assertRaises(ValueError):
            rez(od=12, do=10)
        with self.assertRaises(ValueError):
            rez(stav="Zrusena")


class PriznakyDnaTest(unittest.TestCase):
    def test_priznaky_sa_kombinuju_a_odhlasena_sa_nepocita(self):
        rs = [rez("A", "Ubytovana", 10, 12), rez("B", "Rezervovana", 12, 14), rez("C", "Odhlasena", 10, 14)]
        self.assertEqual(priznaky_dna(rs, date(2026, 12, 11), False), (False, True, False))
        self.assertEqual(priznaky_dna(rs, date(2026, 12, 12), True), (True, True, True))
        self.assertEqual(priznaky_dna(rs, date(2026, 12, 15), False), (False, False, False))


class SluzbaTest(unittest.TestCase):
    def sluzba(self, **stavy):
        self.uloziste = PametoveUlozisteRezervacii()
        self.uloziste.pridat(rez())
        return KalendarObsadenostiSluzba(self.uloziste, StavyIzieb(**stavy), hodiny=lambda: KEDY)

    def test_iba_recepcny(self):
        s = self.sluzba()
        for rola in ("ACT-PracovnikUdrzby", "ACT-Ina", ""):
            with self.subTest(rola=rola), self.assertRaises(NeopravnenyPristup):
                s.check_in(rola, "R1")
        self.assertEqual(self.uloziste.najst("R1").stav, "Rezervovana")

    def test_check_in_do_izby_v_udrzbe(self):
        s = self.sluzba(**{"101": "VUdrzbe"})
        with self.assertRaises(IzbaVUdrzbe):
            s.check_in(ROLA_RECEPCNY, "R1")
        self.assertEqual(self.uloziste.najst("R1").stav, "Rezervovana")

    def test_check_out_zapise_izbu_na_upratanie(self):
        s = self.sluzba()
        s.check_in(ROLA_RECEPCNY, "R1")
        self.assertEqual(s.check_out(ROLA_RECEPCNY, "R1").stav, "Odhlasena")
        self.assertEqual(s._stavy.stav("101"), "NaUpratanie")

    def test_check_out_sa_nevykona_ak_sa_stav_neda_zapisat(self):
        s = self.sluzba()
        s.check_in(ROLA_RECEPCNY, "R1")

        class Zlyha(StavyIzieb):
            def zapisat_na_upratanie(self, cislo):
                raise StavIzbNedostupny()

        s2 = KalendarObsadenostiSluzba(self.uloziste, Zlyha(), hodiny=lambda: KEDY)
        with self.assertRaises(StavIzbNedostupny):
            s2.check_out(ROLA_RECEPCNY, "R1")
        self.assertEqual(self.uloziste.najst("R1").stav, "Ubytovana")


class UlozisteTest(unittest.TestCase):
    def test_uloziste_vracia_kopie(self):
        u = PametoveUlozisteRezervacii()
        u.pridat(rez())
        u.najst("R1").stav = "Odhlasena"
        self.assertEqual(u.najst("R1").stav, "Rezervovana")

    def test_neznama_rezervacia(self):
        u = PametoveUlozisteRezervacii()
        self.assertIsNone(u.najst("X"))
        self.assertIsNone(u.upravit("X", lambda r: None))

    def test_subeh_uspeje_iba_prvy_zapis(self):   # BR-018
        u = PametoveUlozisteRezervacii()
        u.pridat(rez())
        vysledky, bariera = [], threading.Barrier(8)

        def zapis():
            bariera.wait()
            try:
                u.upravit("R1", lambda r: r.check_in(ROLA_RECEPCNY, KEDY))
                vysledky.append("ok")
            except NeplatnyPrechodRezervacie:
                vysledky.append("409")

        vlakna = [threading.Thread(target=zapis) for _ in range(8)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(30)
        self.assertEqual(sorted(vysledky), ["409"] * 7 + ["ok"])
        self.assertEqual(u.najst("R1").stav, "Ubytovana")

    def test_vyjimka_pri_zmene_nic_nezmeni(self):
        u = PametoveUlozisteRezervacii()
        u.pridat(rez(stav="Odhlasena"))
        with self.assertRaises(NeplatnyPrechodRezervacie):
            u.upravit("R1", lambda r: r.check_in(ROLA_RECEPCNY, KEDY))
        self.assertEqual(u.najst("R1").stav, "Odhlasena")


if __name__ == "__main__":
    unittest.main()

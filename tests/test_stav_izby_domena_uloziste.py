"""Unit testy DO-StavIzby (BR-008, BR-009, BR-010) a atomicity zápisu v úložisku (BR-011)."""
import threading
import unittest
from datetime import datetime, timezone

import podpora  # noqa: F401  (nastaví cestu k src)
from udrzba_a_servis.domena import (NeplatnyPrechod, PRIPRAVENA, ROLA_PRACOVNIK_UDRZBY, V_UDRZBE,
                                    stav_izby_bez_zaznamu, zaznamenaj_stav_izby)
from udrzba_a_servis.sluzby import NeopravnenyPristup, NeplatnyVstup, RealTimeStavIzbiebSluzba
from udrzba_a_servis.uloziste import PametoveUlozisteStavovIzieb

T1 = datetime(2026, 1, 1, tzinfo=timezone.utc)
T2 = datetime(2026, 1, 2, tzinfo=timezone.utc)


class DomenaStavuIzbyTest(unittest.TestCase):
    def test_izba_bez_zaznamu_je_pripravena_bez_roly_a_casu(self):  # BR-009, BR-010
        s = stav_izby_bez_zaznamu("101")
        self.assertEqual((s.stav, s.zmenil, s.zmenene_kedy), (PRIPRAVENA, None, None))

    def test_zmena_na_iny_stav_a_posledna_zmena(self):  # BR-008, BR-010
        s = zaznamenaj_stav_izby(None, "101", V_UDRZBE, ROLA_PRACOVNIK_UDRZBY, T1)
        self.assertEqual((s.stav, s.zmenil, s.zmenene_kedy), (V_UDRZBE, ROLA_PRACOVNIK_UDRZBY, T1))
        s2 = zaznamenaj_stav_izby(s, "101", PRIPRAVENA, ROLA_PRACOVNIK_UDRZBY, T2)
        self.assertEqual((s2.stav, s2.zmenene_kedy), (PRIPRAVENA, T2))

    def test_rovnaky_stav_je_zamietnuty_aj_pre_izbu_bez_zaznamu(self):  # BR-008, BR-009
        with self.assertRaises(NeplatnyPrechod):
            zaznamenaj_stav_izby(None, "101", PRIPRAVENA, ROLA_PRACOVNIK_UDRZBY, T1)
        s = zaznamenaj_stav_izby(None, "101", V_UDRZBE, ROLA_PRACOVNIK_UDRZBY, T1)
        with self.assertRaises(NeplatnyPrechod):
            zaznamenaj_stav_izby(s, "101", V_UDRZBE, ROLA_PRACOVNIK_UDRZBY, T2)


class SluzbaStavuIzbyTest(unittest.TestCase):
    def setUp(self):
        self.sluzba = RealTimeStavIzbiebSluzba(PametoveUlozisteStavovIzieb(), hodiny=lambda: T1)

    def test_recepcny_iba_cita(self):  # BR-006
        with self.assertRaises(NeopravnenyPristup):
            self.sluzba.zaznamenat("ACT-Recepcny", "101", {"cielovyStav": V_UDRZBE})
        self.assertEqual(self.sluzba.zobrazit("ACT-Recepcny", "101").stav, PRIPRAVENA)

    def test_neplatny_vstup_nemeni_stav(self):  # BR-008
        for data in (None, {}, {"cielovyStav": "x"}, {"cielovyStav": V_UDRZBE, "x": 1}):
            with self.assertRaises(NeplatnyVstup):
                self.sluzba.zaznamenat(ROLA_PRACOVNIK_UDRZBY, "101", data)
        self.assertEqual(self.sluzba.zoznam(ROLA_PRACOVNIK_UDRZBY), [])


class SubehStavuIzbyTest(unittest.TestCase):
    def test_subezne_zaznamy_rovnakeho_stavu_uspeje_iba_jeden(self):  # BR-011
        uloziste = PametoveUlozisteStavovIzieb()
        sluzba = RealTimeStavIzbiebSluzba(uloziste, hodiny=lambda: T1)
        pocet = 8
        start = threading.Barrier(pocet)
        vysledky = []

        def zapis():
            start.wait()
            try:
                sluzba.zaznamenat(ROLA_PRACOVNIK_UDRZBY, "101", {"cielovyStav": V_UDRZBE})
                vysledky.append("ok")
            except NeplatnyPrechod:
                vysledky.append("409")

        vlakna = [threading.Thread(target=zapis) for _ in range(pocet)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(10)
        self.assertEqual(sorted(vysledky), ["409"] * (pocet - 1) + ["ok"])
        self.assertEqual(uloziste.najst("101").stav, V_UDRZBE)

    def test_zamietnuty_zapis_nemeni_ulozeny_stav(self):
        uloziste = PametoveUlozisteStavovIzieb()
        sluzba = RealTimeStavIzbiebSluzba(uloziste, hodiny=lambda: T1)
        sluzba.zaznamenat(ROLA_PRACOVNIK_UDRZBY, "101", {"cielovyStav": V_UDRZBE})
        pred = uloziste.najst("101")
        with self.assertRaises(NeplatnyPrechod):
            sluzba.zaznamenat(ROLA_PRACOVNIK_UDRZBY, "101", {"cielovyStav": V_UDRZBE})
        self.assertIs(uloziste.najst("101"), pred)


if __name__ == "__main__":
    unittest.main()

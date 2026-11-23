"""Unit testy AS-VyhladavanieRezervacii a úložiska profilov hosťa; kontrola hraníc komponentu (BR-019..023)."""
import os
import unittest
from datetime import date

import podpora  # noqa: F401
from test_hranice import importy
from recepcia_a_rezervacie.domena import Rezervacia
from recepcia_a_rezervacie.sluzby import NeopravnenyPristup, NeplatnyVstup
from recepcia_a_rezervacie.uloziste import PametoveUlozisteProfilovHosta, PametoveUlozisteRezervacii
from recepcia_a_rezervacie.vyhladavanie import VyhladavanieRezervaciiSluzba, normalizuj

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
RECEPCNY = "ACT-Recepcny"


def d(cislo):
    return date(2026, 12, cislo)


class SluzbaTest(unittest.TestCase):
    def setUp(self):
        self.rezervacie = PametoveUlozisteRezervacii()
        self.profily = PametoveUlozisteProfilovHosta()
        self.sluzba = VyhladavanieRezervaciiSluzba(self.rezervacie, self.profily)

    def _pridaj(self, id_rezervacie, izba, od, do, meno, stav="Rezervovana"):
        self.profily.pridat("H-" + id_rezervacie, meno)
        self.rezervacie.pridat(Rezervacia(id_rezervacie, izba, d(od), d(do), "H-" + id_rezervacie, stav))

    def _idcka(self, *args, **kw):
        return [r.id_rezervacie for r in self.sluzba.vyhladat(RECEPCNY, *args, **kw)]

    def test_normalizacia_ignoruje_velkost_pismen_a_diakritiku(self):
        self.assertEqual(normalizuj("Ľudmila Ďurišová"), normalizuj("ludmila DURISOVA"))

    def test_prekrytie_obdobia_vratane_hranic(self):
        self._pridaj("R1", "101", 10, 12, "A")
        self.assertEqual(self._idcka(od_text="2026-12-12", do_text="2026-12-15"), ["R1"])    # od obdobia = do rezervácie
        self.assertEqual(self._idcka(od_text="2026-12-08", do_text="2026-12-10"), ["R1"])    # do obdobia = od rezervácie
        self.assertEqual(self._idcka(od_text="2026-12-13", do_text="2026-12-15"), [])
        self.assertEqual(self._idcka(od_text="2026-12-01", do_text="2026-12-09"), [])

    def test_meno_je_ciastocna_zhoda(self):
        self._pridaj("R1", "101", 10, 12, "Ján Novák")
        self.assertEqual(self._idcka(meno_hosta="NOVA"), ["R1"])
        self.assertEqual(self._idcka(meno_hosta="jan novak"), ["R1"])
        self.assertEqual(self._idcka(meno_hosta="kovac"), [])

    def test_zoradenie_od_potom_id(self):
        self._pridaj("B", "101", 10, 12, "A")
        self._pridaj("A", "102", 10, 11, "B")
        self._pridaj("C", "103", 5, 6, "C")
        self.assertEqual(self._idcka(od_text="2026-12-01", do_text="2026-12-31"), ["C", "A", "B"])

    def test_vyhladavanie_nic_nemeni(self):
        self._pridaj("R1", "101", 10, 12, "Ján Novák")
        pred = vars(self.rezervacie.najst("R1")).copy()
        self._idcka(meno_hosta="nov")
        self.assertEqual(vars(self.rezervacie.najst("R1")), pred)
        self.assertEqual(self.profily.meno("H-R1"), "Ján Novák")

    def test_rola_a_vstup(self):
        with self.assertRaises(NeopravnenyPristup):
            self.sluzba.vyhladat("ACT-PracovnikUdrzby", id_rezervacie="R1")
        with self.assertRaises(NeplatnyVstup):
            self.sluzba.vyhladat(RECEPCNY)
        with self.assertRaises(NeplatnyVstup):
            self.sluzba.vyhladat(RECEPCNY, od_text="2026-12-14", do_text="2026-12-10")

    def test_profily_nezname_id_vrati_none(self):
        self.assertIsNone(self.profily.meno("nikto"))


class HraniceVyhladavaniaTest(unittest.TestCase):
    def test_vyhladavanie_nepouziva_stav_izby_ani_logovanie(self):
        # BR-020: bez závislosti na AC-UdrzbaAServis a porte stavu izby; DEC-10: vyhľadávanie sa nezaznamenáva.
        with open(os.path.join(SRC, "recepcia_a_rezervacie", "vyhladavanie.py"), encoding="utf-8") as f:
            zdroj = f.read()
        self.assertNotIn("porty", zdroj)
        self.assertNotIn("udrzba_a_servis", zdroj)
        self.assertNotIn("logging", zdroj)
        self.assertNotIn("print(", zdroj)

    def test_vyhladavanie_pouziva_iba_standardnu_kniznicu_a_vlastny_komponent(self):
        stdlib = {"unicodedata", "datetime", "typing"}
        vlastne = {"domena", "sluzby", "uloziste"}   # relatívne importy v rámci AC-RecepciaARezervacie
        for subor, modul, uroven in importy("recepcia_a_rezervacie"):
            if subor == "vyhladavanie.py":
                with self.subTest(modul=modul):
                    self.assertTrue((uroven == 0 and modul in stdlib) or (uroven == 1 and modul in vlastne),
                                    (modul, uroven))


if __name__ == "__main__":
    unittest.main()

"""Hraničné prípady odoslania e-faktúry: odpoveď portálu, atomickosť a poradie kontrol."""
import unittest

from podpora import RECEPCNY, EFakturaTestCase

from fakturacia_a_uctovnictvo.uloziste import UlozisteFakturNedostupne


class EFakturaHraniceTest(EFakturaTestCase):
    def setUp(self):
        super().setUp()
        self.faktura_265()

    def stav(self):
        return self.stav_odoslania().telo["stavOdoslania"]

    def test_necitatelna_odpoved_portalu(self):               # N7
        zle = [None, {}, {"vysledok": "Prijata"}, {"vysledok": "Ine", "dovod": None},
               {"vysledok": "Prijata", "dovod": "x"}, {"vysledok": "Odmietnuta", "dovod": None},
               {"vysledok": "Odmietnuta", "dovod": "  "}, {"vysledok": "Odmietnuta", "dovod": 1}]
        for odpoved in zle:
            with self.subTest(odpoved=odpoved):
                self.portal.odoslat = lambda sprava, o=odpoved: o
                self.assertEqual(self.odosli_fakturu().status, 503)
                self.assertEqual(self.stav(), "Neodoslana")

    def test_vypadok_po_odmietnuti_nemeni_zaznam(self):
        self.portal.odmietne = "Zlý údaj"
        povodny = self.odosli_fakturu().telo
        self.portal.nedostupne = True
        self.assertEqual(self.odosli_fakturu().status, 503)
        self.assertEqual(self.stav_odoslania().telo, povodny)

    def test_zlyhanie_zapisu_umozni_zopakovanie(self):
        povodny = self.uloziste_faktur.zapisat_odoslanie

        def zlyhaj(odoslanie):
            raise UlozisteFakturNedostupne()

        self.uloziste_faktur.zapisat_odoslanie = zlyhaj
        self.assertEqual(self.odosli_fakturu().status, 503)
        self.assertEqual(self.stav(), "Neodoslana")
        self.uloziste_faktur.zapisat_odoslanie = povodny
        self.assertEqual(self.odosli_fakturu().telo["stavOdoslania"], "Prijata")

    def test_poradie_kontrol(self):                           # N5
        self.assertEqual(self.odosli_fakturu("2026-9999", RECEPCNY, surove=b"{}").status, 403)
        self.assertEqual(self.odosli_fakturu("2026-9999", surove=b"{}").status, 400)
        self.odosli_fakturu()
        self.assertEqual(self.odosli_fakturu(surove=b"{}").status, 400)


if __name__ == "__main__":
    unittest.main()

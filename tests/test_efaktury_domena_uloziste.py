"""Hraničné prípady odoslania e-faktúry: odpoveď portálu, atomickosť a poradie kontrol."""
import unittest
from datetime import datetime, timezone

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

    def test_opakovane_odmietnutie_ulozi_novy_dovod_a_cas(self):   # LC Odmietnuta -> Odmietnuta
        self.portal.odmietne = "Prvý dôvod"
        self.odosli_fakturu()
        self.teraz = datetime(2026, 12, 14, 8, 0, tzinfo=timezone.utc)
        self.portal.odmietne = "Druhý dôvod"
        self.assertEqual(self.odosli_fakturu().status, 200)
        t = self.stav_odoslania().telo
        self.assertEqual((t["stavOdoslania"], t["dovodOdmietnutia"], t["odoslaneKedy"]),
                         ("Odmietnuta", "Druhý dôvod", "2026-12-14T08:00:00.000Z"))
        self.assertEqual(len(self.portal.dorucene), 2)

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

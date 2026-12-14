"""Acceptance testy R-PrepojenieSoStatnymPortalomEFaktur: scenáre SC-219..231 (US-024, US-025)."""
import threading
import unittest
from datetime import datetime

from podpora import MANAZER, RECEPCNY, UCTOVNIK, EFakturaTestCase

PROBLEM = "application/problem+json"


class OdoslanieTest(EFakturaTestCase):
    def setUp(self):
        super().setUp()
        self.cislo = self.faktura_265()

    def stav(self):
        return self.stav_odoslania().telo["stavOdoslania"]

    def test_sc219_odoslanie_vystavenej_faktury(self):
        v = self.odosli_fakturu()
        self.assertEqual((v.status, v.telo["stavOdoslania"]), (200, "Prijata"))
        self.assertEqual([s["cisloFaktury"] for s in self.portal.dorucene], ["2026-0001"])

    def test_sc220_neexistujuca_faktura(self):
        v = self.odosli_fakturu("2026-9999")
        self.assertEqual((v.status, v.typ), (404, PROBLEM))
        self.assertEqual(self.portal.dorucene, [])

    def test_sc221_bez_opravnenia(self):
        for rola, kod in ((None, 401), (RECEPCNY, 403), (MANAZER, 403)):
            with self.subTest(rola=rola):
                v = self.odosli_fakturu(rola=rola)
                self.assertEqual((v.status, v.typ), (kod, PROBLEM))
        self.assertEqual(self.portal.dorucene, [])

    def test_sc222_obsah_faktury_sa_nemeni(self):
        povodna = self.faktura(self.cislo).telo
        self.odosli_fakturu()
        self.assertEqual(self.faktura(self.cislo).telo, povodna)

    def test_sc223_vystavenie_nic_neodosiela(self):
        self.odhlasena("R2")
        cislo = self.vystavena("R2")["cisloFaktury"]
        self.assertEqual(self.portal.dorucene, [])
        self.assertEqual(self.stav_odoslania(cislo).telo["stavOdoslania"], "Neodoslana")

    def test_sc224_prijata_sa_neposiela_znova(self):
        self.odosli_fakturu()
        v = self.odosli_fakturu()
        self.assertEqual((v.status, v.telo["dovod"]), (409, "FakturaUzPrijata"))
        self.assertEqual(len(self.portal.dorucene), 1)

    def test_sc225_nedostupny_portal(self):
        self.portal.nedostupne = True
        v = self.odosli_fakturu()
        self.assertEqual((v.status, v.typ), (503, PROBLEM))
        self.assertEqual(self.stav(), "Neodoslana")

    def test_sc226_zopakovanie_po_vypadku(self):
        self.portal.nedostupne = True
        self.assertEqual(self.odosli_fakturu().status, 503)
        self.portal.nedostupne = False
        self.assertEqual(self.odosli_fakturu().telo["stavOdoslania"], "Prijata")

    def test_sc227_odmietnutie(self):
        self.portal.odmietne = "Chýba údaj"
        v = self.odosli_fakturu()
        self.assertEqual((v.status, v.telo["stavOdoslania"], v.telo["dovodOdmietnutia"]),
                         (200, "Odmietnuta", "Chýba údaj"))
        self.portal.odmietne = None
        v = self.odosli_fakturu()
        self.assertEqual((v.telo["stavOdoslania"], v.telo["dovodOdmietnutia"]), ("Prijata", None))

    def test_sc229_portal_neodpovie(self):
        self.portal.neodpovie = True
        self.assertEqual(self.odosli_fakturu().status, 503)
        self.assertEqual(self.stav(), "Neodoslana")
        self.portal.neodpovie = False
        self.assertEqual(self.odosli_fakturu().telo["stavOdoslania"], "Prijata")   # N4

    def test_sc230_obsah_e_faktury(self):
        self.odosli_fakturu()
        sprava = self.portal.dorucene[0]
        self.assertEqual(set(sprava), {"cisloFaktury", "vystaveneKedy", "menoHosta", "od", "do",
                                       "polozkyUbytovania", "polozkySpotreby", "sumaSpolu"})
        self.assertEqual((sprava["menoHosta"], sprava["od"], sprava["do"], sprava["sumaSpolu"]),
                         ("Jana Nováková", "2026-06-10", "2026-06-12", 265))
        faktura = self.faktura(self.cislo).telo
        for pole in ("cisloFaktury", "polozkyUbytovania", "polozkySpotreby", "sumaSpolu"):
            with self.subTest(pole=pole):
                self.assertEqual(sprava[pole], faktura[pole])
        self.assertTrue(faktura["polozkySpotreby"])
        self.assertEqual(datetime.fromisoformat(sprava["vystaveneKedy"]),       # ten istý čas, iný zápis
                         datetime.fromisoformat(faktura["vystaveneKedy"]))

    def test_sc231_subezne_odoslanie(self):
        v_portali, pokracuj = threading.Event(), threading.Event()
        povodne = self.portal.odoslat

        def pomaly(sprava):
            v_portali.set()
            pokracuj.wait(5)
            return povodne(sprava)

        self.portal.odoslat = pomaly
        prvy = []
        vlakno = threading.Thread(target=lambda: prvy.append(self.odosli_fakturu()))
        vlakno.start()
        try:
            self.assertTrue(v_portali.wait(5))
            druhy = self.odosli_fakturu()
            self.assertEqual(self.stav(), "Neodoslana")
        finally:
            pokracuj.set()
            vlakno.join(5)
        self.assertEqual((druhy.status, druhy.telo["dovod"]), (409, "OdoslaniePrebieha"))
        self.assertEqual(prvy[0].telo["stavOdoslania"], "Prijata")
        self.assertEqual(len(self.portal.dorucene), 1)


class StavTest(EFakturaTestCase):
    def test_sc228_stav_prijatej_faktury(self):
        self.faktura_265()
        self.odosli_fakturu()
        t = self.stav_odoslania().telo
        self.assertEqual((t["stavOdoslania"], t["odoslal"], t["odoslaneKedy"]),
                         ("Prijata", UCTOVNIK, "2026-12-13T12:00:00.000Z"))


if __name__ == "__main__":
    unittest.main()

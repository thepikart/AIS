"""Acceptance testy: jeden test = jeden scenár (spec/stories/features/US-003.feature, US-004.feature)."""
import re
import unittest

from podpora import RECEPCNY, UDRZBA, ZAKLAD_IZIEB, ProstredieTestCase

CAS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")  # RFC 3339 UTC


class US003(ProstredieTestCase):
    def _izba_v_udrzbe(self, izba="101"):
        self.assertEqual(self.zaznamenaj(izba, "VUdrzbe").status, 201)

    def test_SC_018_zaznamenanie_izby_ako_pripravenej(self):
        self._izba_v_udrzbe()
        v = self.zaznamenaj("101", "Pripravena")
        self.assertEqual(v.status, 201)
        self.assertEqual(v.telo["stav"], "Pripravena")
        self.assertEqual(self.stav_izby("101")["stav"], "Pripravena")

    def test_SC_019_zaznamenanie_izby_ako_v_udrzbe(self):
        self.assertEqual(self.zaznamenaj("101", "VUdrzbe").status, 201)  # izba bez záznamu je Pripravena
        self.assertEqual(self.zaznamenaj("101", "Pripravena").status, 201)
        v = self.zaznamenaj("101", "VUdrzbe")
        self.assertEqual((v.status, v.telo["stav"]), (201, "VUdrzbe"))

    def test_SC_021_pracovnik_udrzby_vidi_zaznamenany_stav(self):
        self._izba_v_udrzbe()
        self.assertEqual(self.stav_izby("101", UDRZBA)["stav"], "VUdrzbe")

    def test_SC_023_nedostupna_sluzba_pri_zazname(self):
        self.uloziste_izieb.nedostupne = True
        v = self.zaznamenaj("101", "Pripravena")
        self.assertEqual(v.status, 503)
        self.assertEqual(v.typ, "application/problem+json")
        self.uloziste_izieb.nedostupne = False
        self.assertEqual(self.zaznamenaj("101", "VUdrzbe").status, 201)  # akciu možno zopakovať ručne

    def test_SC_024_uzavretie_ticketu_nezmeni_stav_izby(self):
        self._izba_v_udrzbe("101")
        t = self.vytvor("101", "Porucha")
        self.dostan(t["idTicketu"], "Vyriesena")
        self.assertEqual(self.nacitaj(t["idTicketu"])["stav"], "Vyriesena")
        self.assertEqual(self.stav_izby("101")["stav"], "VUdrzbe")

    def test_SC_025_rovnaky_stav_je_zamietnuty(self):
        v = self.zaznamenaj("101", "Pripravena")  # izba bez záznamu je Pripravena
        self.assertEqual(v.status, 409)
        self.assertEqual(v.typ, "application/problem+json")
        self.assertIsNone(self.stav_izby("101")["zmeneneKedy"])  # nič sa nezaznamenalo
        self._izba_v_udrzbe()
        pred = self.stav_izby("101")
        self.assertEqual(self.zaznamenaj("101", "VUdrzbe").status, 409)
        self.assertEqual(self.stav_izby("101"), pred)

    def test_SC_026_neplatna_hodnota_je_zamietnuta(self):
        self._izba_v_udrzbe()
        for hodnota in ("Neznamy", "", None, 5, ["Pripravena"]):
            with self.subTest(hodnota=hodnota):
                v = self.zaznamenaj("101", hodnota)
                self.assertEqual(v.status, 400)
                self.assertEqual(v.typ, "application/problem+json")
        self.assertEqual(self.stav_izby("101")["stav"], "VUdrzbe")

    def test_SC_028_posledna_zmena_je_zaznamenana(self):
        self._izba_v_udrzbe()
        v = self.zaznamenaj("101", "Pripravena")
        self.assertEqual(v.telo["zmenil"], UDRZBA)
        self.assertRegex(v.telo["zmeneneKedy"], CAS)
        self.assertEqual(self.stav_izby("101"), v.telo)


class US004(ProstredieTestCase):
    def test_SC_020_recepcny_vidi_zaznamenany_stav(self):
        self.assertEqual(self.zaznamenaj("101", "VUdrzbe").status, 201)
        self.assertEqual(self.zaznamenaj("101", "Pripravena").status, 201)
        self.assertEqual(self.stav_izby("101", RECEPCNY)["stav"], "Pripravena")

    def test_SC_022_recepcny_nemoze_zmenit_stav(self):
        self.assertEqual(self.zaznamenaj("101", "VUdrzbe").status, 201)
        v = self.zaznamenaj("101", "Pripravena", rola=RECEPCNY)
        self.assertEqual(v.status, 403)
        self.assertEqual(v.typ, "application/problem+json")
        self.assertEqual(self.stav_izby("101")["stav"], "VUdrzbe")

    def test_SC_027_izba_bez_zaznamu_je_pripravena(self):
        s = self.stav_izby("777")
        self.assertEqual(s, {"cisloIzby": "777", "stav": "Pripravena", "zmenil": None, "zmeneneKedy": None, "obsadena": False})
        self.assertEqual(self.volaj("GET", ZAKLAD_IZIEB, RECEPCNY).telo, [])  # BR-009: v zozname nie je

    def test_SC_029_neprihlaseny_pouzivatel_nevidi_stav(self):
        self.assertEqual(self.zaznamenaj("101", "VUdrzbe").status, 201)
        for cesta in (f"{ZAKLAD_IZIEB}/101", ZAKLAD_IZIEB):
            with self.subTest(cesta=cesta):
                v = self.volaj("GET", cesta)
                self.assertEqual((v.status, v.typ), (401, "application/problem+json"))
        self.assertEqual(self.zaznamenaj("101", "Pripravena", rola=None).status, 401)
        self.assertEqual(self.stav_izby("101")["stav"], "VUdrzbe")

    def test_SC_030_recepcny_vidi_zoznam_izieb_so_stavom(self):
        for izba in ("101", "205"):
            self.assertEqual(self.zaznamenaj(izba, "VUdrzbe").status, 201)
        v = self.volaj("GET", ZAKLAD_IZIEB, RECEPCNY)
        self.assertEqual(v.status, 200)
        self.assertEqual({(s["cisloIzby"], s["stav"]) for s in v.telo}, {("101", "VUdrzbe"), ("205", "VUdrzbe")})

    def test_SC_031_rola_bez_opravnenia_nevidi_stav(self):
        for cesta in (f"{ZAKLAD_IZIEB}/101", ZAKLAD_IZIEB):
            with self.subTest(cesta=cesta):
                v = self.volaj("GET", cesta, "ACT-Ina")
                self.assertEqual((v.status, v.typ), (403, "application/problem+json"))

    def test_SC_032_nedostupna_sluzba_pri_citani(self):
        self.uloziste_izieb.nedostupne = True
        for cesta in (f"{ZAKLAD_IZIEB}/101", ZAKLAD_IZIEB):
            with self.subTest(cesta=cesta):
                v = self.volaj("GET", cesta, RECEPCNY)
                self.assertEqual((v.status, v.typ), (503, "application/problem+json"))
        self.uloziste_izieb.nedostupne = False
        self.assertEqual(self.stav_izby("101")["stav"], "Pripravena")  # akciu možno zopakovať ručne


if __name__ == "__main__":
    unittest.main()

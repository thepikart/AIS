"""Acceptance testy: jeden test = jeden scenár (spec/stories/features/US-001.feature, US-002.feature)."""
import re
import threading
import unittest

from podpora import RECEPCNY, UDRZBA, ZAKLAD, ProstredieTestCase

CAS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")  # RFC 3339 UTC


class US001(ProstredieTestCase):
    def test_SC_001_zaevidovanie_nahlasenej_poziadavky(self):
        t = self.vytvor("101", "Netesní kohútik")
        self.assertEqual((t["cisloIzby"], t["popis"], t["stav"], t["nahlasil"]),
                         ("101", "Netesní kohútik", "Nahlasena", RECEPCNY))
        zoznam = self.volaj("GET", ZAKLAD, UDRZBA)  # ticket je dostupný pracovníkovi údržby
        self.assertEqual([x["idTicketu"] for x in zoznam.telo], [t["idTicketu"]])

    def test_SC_002_chybajuci_povinny_udaj(self):
        v = self.volaj("POST", ZAKLAD, RECEPCNY, {"popis": "Porucha"})
        self.assertEqual(v.status, 400)
        self.assertIn("cisloIzby", v.telo["detail"])
        self.assertEqual(self.volaj("GET", ZAKLAD, RECEPCNY).telo, [])

    def test_SC_005_recepcny_nemoze_zmenit_stav(self):
        t = self.vytvor()
        v = self.zmen(t["idTicketu"], "Prijata", rola=RECEPCNY)
        self.assertEqual(v.status, 403)
        self.assertEqual(self.nacitaj(t["idTicketu"])["stav"], "Nahlasena")

    def test_SC_007_recepcny_vidi_ticket(self):
        t = self.vytvor("205", "Pokazená klíma")
        self.dostan(t["idTicketu"], "Prijata")
        v = self.nacitaj(t["idTicketu"], RECEPCNY)
        self.assertEqual((v["cisloIzby"], v["popis"], v["stav"]), ("205", "Pokazená klíma", "Prijata"))

    def test_SC_008_duplicitne_nahlasenie_je_povolene(self):
        a, b = self.vytvor("101", "Porucha"), self.vytvor("101", "Porucha")
        self.assertNotEqual(a["idTicketu"], b["idTicketu"])
        zoznam = self.volaj("GET", ZAKLAD, RECEPCNY).telo
        self.assertEqual([x["stav"] for x in zoznam], ["Nahlasena", "Nahlasena"])

    def test_SC_011_nedostupna_evidencia_pri_zaevidovani(self):
        self.uloziste.nedostupne = True
        v = self.volaj("POST", ZAKLAD, RECEPCNY, {"cisloIzby": "101", "popis": "Porucha"})
        self.assertEqual(v.status, 503)
        self.uloziste.nedostupne = False
        self.assertEqual(self.volaj("GET", ZAKLAD, RECEPCNY).telo, [])  # ticket nevznikol
        self.vytvor()  # manuálne zopakovanie uspeje


class US002(ProstredieTestCase):
    def test_SC_003_prevzatie_ticketu(self):
        t = self.vytvor()
        v = self.zmen(t["idTicketu"], "Prijata")
        self.assertEqual((v.status, v.telo["stav"]), (201, "Prijata"))

    def test_SC_004_neplatna_zmena_stavu(self):
        t = self.vytvor()
        v = self.zmen(t["idTicketu"], "Vyriesena")
        self.assertEqual(v.status, 409)
        self.assertEqual(self.nacitaj(t["idTicketu"])["stav"], "Nahlasena")

    def test_SC_006_zaciatok_vykonavania(self):
        t = self.vytvor()
        self.dostan(t["idTicketu"], "Prijata")
        v = self.zmen(t["idTicketu"], "Vykonavana")
        self.assertEqual((v.status, v.telo["stav"]), (201, "Vykonavana"))

    def test_SC_009_pracovnik_udrzby_nemoze_vytvorit_ticket(self):
        v = self.volaj("POST", ZAKLAD, UDRZBA, {"cisloIzby": "101", "popis": "Porucha"})
        self.assertEqual(v.status, 403)
        self.assertEqual(self.volaj("GET", ZAKLAD, UDRZBA).telo, [])

    def test_SC_010_zmena_stavu_je_zaznamenana(self):
        t = self.vytvor()
        v = self.zmen(t["idTicketu"], "Prijata")
        historia = v.telo["historiaStavov"]
        self.assertEqual([(h["doStavu"], h["kym"]) for h in historia],
                         [("Nahlasena", RECEPCNY), ("Prijata", UDRZBA)])
        self.assertTrue(all(CAS.match(h["kedy"]) for h in historia))

    def test_SC_012_sucasne_prevzatie_dvoma_pracovnikmi(self):
        t = self.vytvor()
        pocet = 8
        brana = threading.Barrier(pocet)
        statusy = []

        def pokus():
            brana.wait()
            statusy.append(self.zmen(t["idTicketu"], "Prijata").status)

        vlakna = [threading.Thread(target=pokus) for _ in range(pocet)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(15)
        self.assertEqual(sorted(statusy), [201] + [409] * (pocet - 1))
        konecny = self.nacitaj(t["idTicketu"])
        self.assertEqual(konecny["stav"], "Prijata")
        self.assertEqual([h["doStavu"] for h in konecny["historiaStavov"]], ["Nahlasena", "Prijata"])

    def test_SC_013_vyriesenie_ticketu(self):
        t = self.vytvor()
        self.dostan(t["idTicketu"], "Vykonavana")
        v = self.zmen(t["idTicketu"], "Vyriesena")
        self.assertEqual((v.status, v.telo["stav"]), (201, "Vyriesena"))
        self.assertEqual(self.nacitaj(t["idTicketu"], RECEPCNY)["stav"], "Vyriesena")

    def test_SC_014_pracovnik_udrzby_vidi_tickety(self):
        self.vytvor("101", "A")
        self.vytvor("102", "B")
        v = self.volaj("GET", ZAKLAD, UDRZBA)
        self.assertEqual(v.status, 200)
        self.assertEqual([(x["cisloIzby"], x["popis"], x["stav"]) for x in v.telo],
                         [("101", "A", "Nahlasena"), ("102", "B", "Nahlasena")])

    def test_SC_015_zmena_stavu_uzavreteho_ticketu(self):
        t = self.vytvor()
        self.dostan(t["idTicketu"], "Vyriesena")
        for cielovy in ("Nahlasena", "Prijata", "Vykonavana", "Vyriesena"):
            self.assertEqual(self.zmen(t["idTicketu"], cielovy).status, 409)
        self.assertEqual(self.nacitaj(t["idTicketu"])["stav"], "Vyriesena")

    def test_SC_016_nedostupna_sluzba_pri_spracovani(self):
        t = self.vytvor()
        self.uloziste.nedostupne = True
        self.assertEqual(self.zmen(t["idTicketu"], "Prijata").status, 503)
        self.uloziste.nedostupne = False
        self.assertEqual(self.nacitaj(t["idTicketu"])["stav"], "Nahlasena")
        self.assertEqual(self.zmen(t["idTicketu"], "Prijata").status, 201)  # manuálne zopakovanie

    def test_SC_017_neprihlaseny_pouzivatel(self):
        self.vytvor()
        v = self.volaj("GET", ZAKLAD)  # bez X-Role
        self.assertEqual(v.status, 401)
        self.assertNotIsInstance(v.telo, list)


if __name__ == "__main__":
    unittest.main()

"""Akceptačné testy SC-100..SC-127 a SC-156 (US-013..US-015), každý scenár má vlastný test."""
import unittest

from podpora import MANAZER, RECEPCNY, UCTOVNIK, CennikTestCase

POLIA = {"idCennika", "nazov", "od", "do", "polozky", "stav", "zmenil", "zmeneneKedy"}


def tarifa(cena=80, typ="dvojlôžková"):
    return {"typIzby": typ, "cenaZaNoc": cena}


class CennikAkceptaciaTest(CennikTestCase):
    def stav(self, id_cennika):
        return self.cennik(id_cennika).telo["stav"]

    def nic_sa_neulozilo(self):
        self.assertEqual(self.cenniky().telo, {"cenniky": []})

    def test_sc100_vytvorenie(self):
        v = self.vytvor_cennik()
        self.assertEqual((v.status, v.telo["stav"]), (201, "Koncept"))

    def test_sc101_jediny_den(self):
        v = self.vytvor_cennik(self.udaje(do="2026-06-01"))
        self.assertEqual((v.status, v.telo["stav"]), (201, "Koncept"))

    def test_sc102_neplatny_cennik(self):
        pripady = {
            "prázdny názov": self.udaje(nazov=""),
            "názov z medzier": self.udaje(nazov="   "),
            "bez tarify": self.udaje(polozky=[]),
            "opakovaný typ": self.udaje(polozky=[tarifa(), tarifa(90)]),
            "prázdny typ": self.udaje(polozky=[tarifa(typ="")]),
            "typ z medzier": self.udaje(polozky=[tarifa(typ="  ")]),
            "cena 0": self.udaje(polozky=[tarifa(0)]),
            "záporná cena": self.udaje(polozky=[tarifa(-1)]),
            "3 desatinné miesta": self.udaje(polozky=[tarifa(80.005)]),
            "od po do": self.udaje(od="2026-09-01"),
        }
        for nazov, telo in pripady.items():
            with self.subTest(nazov):
                v = self.vytvor_cennik(telo)
                self.assertEqual(v.status, 400, v.telo)
                self.assertTrue(v.telo["detail"])
        self.nic_sa_neulozilo()

    def test_sc103_uprava_konceptu(self):
        i = self.novy_cennik()
        self.assertEqual(self.uprav_cennik(i, self.udaje(polozky=[tarifa(90)])).status, 200)
        self.assertEqual(self.cennik(i).telo["polozky"], [tarifa(90)])

    def test_sc104_neplatna_uprava(self):
        i = self.novy_cennik()
        self.assertEqual(self.uprav_cennik(i, self.udaje(polozky=[tarifa(0)])).status, 400)
        self.assertEqual(self.cennik(i).telo["polozky"], [tarifa(80)])

    def test_sc156_cena_nad_limit(self):
        self.assertEqual(self.vytvor_cennik(self.udaje(polozky=[tarifa(100000.01)])).status, 400)
        self.nic_sa_neulozilo()
        i = self.novy_cennik(polozky=[tarifa(100000)])          # hranica je povolená
        self.assertEqual(self.uprav_cennik(i, self.udaje(polozky=[tarifa(100001)])).status, 400)
        self.assertEqual(self.cennik(i).telo["polozky"], [tarifa(100000)])

    def test_sc105_aktivny_sa_neupravi(self):
        i = self.novy_cennik(aktivny=True)
        pred = self.cennik(i).telo
        v = self.uprav_cennik(i, self.udaje(nazov="Iný"))
        self.assertEqual((v.status, v.telo["dovod"]), (409, "NepovolenaAkciaVStave"))
        self.assertEqual(self.cennik(i).telo, pred)

    def test_sc106_zmazanie_konceptu(self):
        i = self.novy_cennik()
        v = self.zmaz_cennik(i)
        self.assertEqual((v.status, v.telo), (204, None))
        self.assertEqual(self.cennik(i).status, 404)

    def test_sc107_aktivny_sa_nezmaze(self):
        i = self.novy_cennik(aktivny=True)
        self.assertEqual(self.zmaz_cennik(i).status, 409)
        self.assertEqual(self.cennik(i).status, 200)

    def test_sc108_posledny_zapis(self):
        i = self.novy_cennik()
        for cena in (90, 95):
            self.assertEqual(self.uprav_cennik(i, self.udaje(polozky=[tarifa(cena)])).status, 200)
        self.assertEqual(self.cennik(i).telo["polozky"], [tarifa(95)])

    def test_sc109_aktivacia(self):
        i = self.novy_cennik()
        self.assertEqual(self.aktivuj(i).status, 201)
        self.assertEqual(self.stav(i), "Aktivny")

    def test_sc110_spolocny_den(self):
        self.novy_cennik(aktivny=True)
        jesen = self.novy_cennik(nazov="Jeseň", od="2026-08-31", do="2026-11-30")
        v = self.aktivuj(jesen)
        self.assertEqual((v.status, v.telo["dovod"]), (409, "PrekrytieAktivnychCennikov"))
        self.assertEqual(self.stav(jesen), "Koncept")

    def test_sc111_nadvazujuci(self):
        self.novy_cennik(aktivny=True)
        jesen = self.novy_cennik(nazov="Jeseň", od="2026-09-01", do="2026-11-30")
        self.assertEqual(self.aktivuj(jesen).status, 201)
        self.assertEqual(self.stav(jesen), "Aktivny")

    def test_sc112_minule_obdobie(self):
        i = self.novy_cennik(od="2000-01-01", do="2000-12-31")
        self.assertEqual(self.aktivuj(i).status, 201)
        self.assertEqual(self.stav(i), "Aktivny")

    def test_sc113_deaktivacia(self):
        i = self.novy_cennik(aktivny=True)
        self.assertEqual(self.deaktivuj(i).status, 201)
        self.assertEqual(self.stav(i), "Koncept")

    def test_sc114_opakovana_aktivacia(self):
        i = self.novy_cennik(aktivny=True)
        v = self.aktivuj(i)
        self.assertEqual((v.status, v.telo["dovod"]), (409, "NepovolenaAkciaVStave"))

    def test_sc115_deaktivacia_konceptu(self):
        v = self.deaktivuj(self.novy_cennik())
        self.assertEqual((v.status, v.telo["dovod"]), (409, "NepovolenaAkciaVStave"))

    def test_sc116_uctovnik_cita_koncept(self):
        v = self.cennik(self.novy_cennik(), UCTOVNIK)
        self.assertEqual(v.status, 200)
        self.assertEqual((v.telo["nazov"], v.telo["od"], v.telo["do"], v.telo["polozky"], v.telo["stav"]),
                         ("Leto", "2026-06-01", "2026-08-31", [tarifa()], "Koncept"))

    def test_sc117_uctovnik_nemeni(self):
        i = self.novy_cennik()
        pred = self.cenniky().telo
        akcie = {
            "vytvorenie": lambda: self.vytvor_cennik(rola=UCTOVNIK),
            "úprava": lambda: self.uprav_cennik(i, self.udaje(nazov="Iný"), UCTOVNIK),
            "zmazanie": lambda: self.zmaz_cennik(i, UCTOVNIK),
            "aktivácia": lambda: self.aktivuj(i, UCTOVNIK),
            "deaktivácia": lambda: self.deaktivuj(i, UCTOVNIK),
        }
        for nazov, akcia in akcie.items():
            with self.subTest(nazov):
                self.assertEqual(akcia().status, 403)
        self.assertEqual(self.cenniky().telo, pred)

    def test_sc118_recepcny_nema_pristup(self):
        i = self.novy_cennik()
        for v in (self.cenniky(RECEPCNY), self.cennik(i, RECEPCNY)):
            self.assertEqual(v.status, 403)
            self.assertNotIn("cenniky", v.telo)

    def test_sc119_neprihlaseny(self):
        i = self.novy_cennik()
        for v in (self.cenniky(None), self.cennik(i, None)):
            self.assertEqual(v.status, 401)
            self.assertNotIn("cenniky", v.telo)

    def test_sc120_nedostupna_sluzba(self):
        self.uloziste_cennikov.nedostupne = True
        self.assertEqual(self.vytvor_cennik().status, 503)
        self.uloziste_cennikov.nedostupne = False
        self.nic_sa_neulozilo()
        self.assertEqual(self.vytvor_cennik().status, 201)   # ručné zopakovanie

    def test_sc121_posledna_zmena_pri_uprave(self):
        i = self.novy_cennik()
        pred = self.cennik(i).telo["zmeneneKedy"]
        po = self.uprav_cennik(i, self.udaje(nazov="Leto 2")).telo
        self.assertEqual(po["zmenil"], MANAZER)
        self.assertTrue(po["zmeneneKedy"].endswith("Z"))
        self.assertGreaterEqual(po["zmeneneKedy"], pred)

    def test_sc122_zoznam_poradie_a_udaje(self):
        self.novy_cennik(aktivny=True)
        self.novy_cennik(nazov="Jar", od="2026-03-01", do="2026-05-31")
        zoznam = self.cenniky(UCTOVNIK).telo["cenniky"]
        self.assertEqual([c["nazov"] for c in zoznam], ["Jar", "Leto"])
        for c in zoznam:
            self.assertEqual(set(c), POLIA)

    def test_sc123_prazdny_zoznam(self):
        v = self.cenniky()
        self.assertEqual((v.status, v.telo), (200, {"cenniky": []}))

    def test_sc124_typ_izby_velkost_pismen_a_medzery(self):
        v = self.vytvor_cennik(self.udaje(polozky=[tarifa(typ="Dvojlôžková"), tarifa(typ=" dvojlôžková ")]))
        self.assertEqual(v.status, 400)
        self.nic_sa_neulozilo()

    def test_sc125_rovnaky_nazov(self):
        self.assertNotEqual(self.novy_cennik(), self.novy_cennik())
        self.assertEqual([c["nazov"] for c in self.cenniky().telo["cenniky"]], ["Leto", "Leto"])

    def test_sc126_neexistujuci(self):
        v = self.aktivuj("neexistuje")
        self.assertEqual(v.status, 404)
        self.assertIn("neexistuje", v.telo["detail"])

    def test_sc127_aktivacia_je_posledna_zmena(self):
        i = self.novy_cennik()
        pred = self.cennik(i).telo["zmeneneKedy"]
        aktivovany = self.aktivuj(i).telo
        videny = self.cennik(i, UCTOVNIK).telo
        self.assertEqual((videny["zmenil"], videny["zmeneneKedy"]), (MANAZER, aktivovany["zmeneneKedy"]))
        self.assertGreaterEqual(videny["zmeneneKedy"], pred)


if __name__ == "__main__":
    unittest.main()

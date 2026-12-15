"""Acceptance testy SC-247 až SC-255 (ADR-014): stav izby podľa pobytu hosťa."""
import unittest

from podpora import KLUC, RECEPCNY, UDRZBA, ZAKLAD_IZIEB, OtaTestCase, datum

PROBLEM = "application/problem+json"


class PobytAStavIzbyTest(OtaTestCase):
    def ubytovany(self, izba="102"):
        self.rezervuj("R1", izba, 10, 12, "Ubytovana")

    def test_SC_247_check_in_obsadi_izbu(self):
        self.rezervuj("R1", "101", 10, 12)
        self.assertFalse(self.stav_izby("101")["obsadena"])
        self.assertEqual(self.check_in("R1").status, 201)
        s = self.stav_izby("101")
        self.assertEqual((s["obsadena"], s["stav"]), (True, "Pripravena"))
        zoznam = self.volaj("GET", ZAKLAD_IZIEB, RECEPCNY).telo      # BR-076: aj bez záznamu stavu
        self.assertEqual([(i["cisloIzby"], i["obsadena"]) for i in zoznam], [("101", True)])

    def test_SC_248_check_out_uvolni_izbu_na_upratanie(self):
        self.ubytovany()
        self.assertEqual(self.check_out("R1").status, 201)
        s = self.stav_izby("102")
        self.assertEqual((s["obsadena"], s["stav"], s["zmenil"]), (False, "NaUpratanie", RECEPCNY))

    def test_SC_249_objednavka_na_izbu_v_udrzbe_sa_zamietne(self):
        self.zaznamenaj("103", "VUdrzbe")
        v = self.odosli(self.objednavka(izba="103"))
        self.assertEqual((v.status, v.typ, v.telo["dovod"]), (409, PROBLEM, "IzbaVUdrzbe"))
        self.assertEqual(len(self.rezervacie()), 0)

    def test_SC_250_check_in_do_neupratanej_izby_sa_zamietne(self):
        self.zaznamenaj("102", "NaUpratanie")
        self.rezervuj("R1", "102", 10, 12)
        v = self.check_in("R1")
        self.assertEqual((v.status, v.typ, v.telo["dovod"]), (409, PROBLEM, "IzbaNaUpratanie"))
        self.assertEqual(self.rezervacia("R1").stav, "Rezervovana")

    def test_SC_251_pracovnik_udrzby_zaznamena_upratanie(self):
        self.ubytovany()
        self.check_out("R1")
        self.assertEqual(self.zaznamenaj("102", "Pripravena", UDRZBA).status, 201)
        self.assertEqual(self.stav_izby("102")["stav"], "Pripravena")

    def test_SC_252_check_out_izby_v_udrzbe_ponecha_udrzbu(self):
        self.ubytovany()
        self.zaznamenaj("102", "VUdrzbe")
        pred = self.stav_izby("102")
        self.assertEqual(self.check_out("R1").status, 201)
        self.assertEqual(self.stav_izby("102"), {**pred, "obsadena": False})

    def test_SC_253_check_out_sa_nevykona_ak_sa_stav_neda_zapisat(self):
        self.ubytovany()
        self.uloziste_izieb.nedostupne = True
        self.assertEqual(self.check_out("R1").status, 503)
        self.assertEqual(self.rezervacia("R1").stav, "Ubytovana")
        self.uloziste_izieb.nedostupne = False
        self.assertEqual(self.stav_izby("102")["stav"], "Pripravena")

    def test_SC_254_nedostupne_rezervacie_pri_stave_izby(self):
        self.uloziste_rezervacii.nedostupne = True
        for cesta in (ZAKLAD_IZIEB, f"{ZAKLAD_IZIEB}/101"):
            with self.subTest(cesta=cesta):
                v = self.volaj("GET", cesta, RECEPCNY)
                self.assertEqual((v.status, v.typ), (503, PROBLEM))
        self.assertEqual(self.zaznamenaj("101", "VUdrzbe").status, 503)
        self.uloziste_rezervacii.nedostupne = False
        self.assertEqual(self.stav_izby("101")["stav"], "Pripravena")   # nič sa nezapísalo

    def test_SC_255_opakovane_dorucenie_po_zaznamenani_udrzby(self):
        prve = self.odosli(self.objednavka(izba="103"), kluc=KLUC)
        self.assertEqual(prve.status, 201, prve.telo)
        self.zaznamenaj("103", "VUdrzbe")
        druhe = self.odosli(self.objednavka(izba="103"), kluc=KLUC)
        self.assertEqual((druhe.status, druhe.telo), (200, prve.telo))
        self.rezervuj("R9", "103", 10, 12)
        self.assertEqual(self.rezervacia(prve.telo["idRezervacie"]).stav, "Rezervovana")   # neruší sa


if __name__ == "__main__":
    unittest.main()

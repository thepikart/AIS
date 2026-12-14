"""Hraničné prípady R-RESTAPIRozhranie: N4, limity po orezaní, poradie kontrol, atomickosť a HTTP rozhranie."""
import unittest

from podpora import KLUC, OtaTestCase
from integracna_brana.rest_api import OtaRozhranie


class OtaHraniceTest(OtaTestCase):
    def test_telo_ktore_nie_je_objekt_alebo_ma_nespravne_typy(self):
        surove = (b"", b"nie json", b"[]", b"1", b'"x"', b"null", b"\xff", b"[" * 100000)
        for telo in surove:
            with self.subTest(telo=telo[:10]):
                self.assertEqual(self.odosli(surove=telo).status, 400)
        for zmena in ({"navyse": 1}, {"izba": 101}, {"od": 20270610}, {"od": "20270610"}, {"od": "2027-02-30"},
                      {"menoHosta": None}, {"typIzby": ["a"]}):
            with self.subTest(zmena=zmena):
                self.assertEqual(self.odosli({**self.objednavka(), **zmena}).status, 400)
        self.assertEqual(len(self.rezervacie()), 0)

    def test_limity_sa_meraju_po_orezani(self):
        telo = self.objednavka(cislo=f"  {'c' * 100}  ", izba=f" {'i' * 10} ", typ=f" {'t' * 100} ",
                               meno=f" {'m' * 200} ")
        v = self.odosli(telo)
        self.assertEqual(v.status, 201, v.telo)
        r = self.rezervacia(v.telo["idRezervacie"])
        self.assertEqual((r.cislo_objednavky, r.cislo_izby, r.typ_izby), ("c" * 100, "i" * 10, "t" * 100))

    def test_opakovanie_vracia_aktualny_stav(self):
        v = self.odosli()
        self.assertEqual(self.check_in(v.telo["idRezervacie"]).status, 201)
        self.assertEqual(self.odosli().telo, {**v.telo, "stav": "Ubytovana"})

    def test_konflikt_obsahu_predchadza_kontrole_minulosti(self):
        self.odosli()
        v = self.odosli(self.objednavka(od="2026-12-01", do="2026-12-03"))
        self.assertEqual((v.status, v.telo["dovod"]), (409, "RozdielnyObsahObjednavky"))

    def test_nedostupny_profil_nic_neulozi(self):
        def zlyhaj(*_):
            raise OSError()
        self.uloziste_profilov.pridat = zlyhaj
        self.assertEqual(self.odosli().status, 503)
        self.assertEqual(len(self.rezervacie()), 0)

    def test_nedostupny_profil_pri_opakovani(self):
        self.odosli()

        def zlyhaj(*_):
            raise OSError()
        self.uloziste_profilov.meno = zlyhaj
        self.assertEqual(self.odosli().status, 503)

    def test_chybove_odpovede_neobsahuju_meno_hosta(self):
        self.odosli()
        for telo in (self.objednavka(do="2027-06-13"), self.objednavka(cislo="A-2"),
                     {**self.objednavka(), "Ján Novák": 1}):
            self.assertNotIn("Novák", str(self.odosli(telo).telo))

    def test_cenniky_su_zoradene_podla_od(self):
        self.novy_cennik(aktivny=True, nazov="B", od="2026-09-01", do="2026-09-30")
        self.novy_cennik(aktivny=True, nazov="A", od="2026-01-01", do="2026-01-31",
                         polozky=[{"typIzby": "x", "cenaZaNoc": 99999.99}])
        cenniky = self.ceny().telo["cenniky"]
        self.assertEqual([c["nazov"] for c in cenniky], ["A", "B"])
        self.assertEqual(cenniky[0]["polozky"][0]["cenaZaNoc"], 99999.99)

    def test_cesta_a_metoda(self):
        self.assertEqual(self._ota("GET", "/externe-objednavky", KLUC).status, 405)
        self.assertEqual(self._ota("POST", "/aktivne-cenniky", KLUC).status, 405)
        self.assertEqual(self._ota("GET", "/cenniky", KLUC).status, 404)

    def test_server_brany_neposkytuje_rozhranie_personalu(self):
        self.assertEqual(self.volaj("GET", "/rezervacie", "ACT-Recepcny", port=self.port_ota).status, 404)

    def test_prazdny_kluc_alebo_kanal_sa_v_konfiguracii_odmietne(self):
        for kluce in ({"": "kanal"}, {"kluc": " "}):
            with self.assertRaises(ValueError):
                OtaRozhranie(kluce, None, None)


if __name__ == "__main__":
    unittest.main()

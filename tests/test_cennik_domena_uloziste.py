"""Hraničné hodnoty, poradie kontrol (BR-033), vstup podľa contractu a súbežná aktivácia (BR-029)."""
import threading
import unittest

from podpora import MANAZER, RECEPCNY, ZAKLAD_CENNIKOV, CennikTestCase

from manazment_a_cenotvorba.domena import Konflikt
from manazment_a_cenotvorba.sluzby import SpravaCennikovSluzba
from manazment_a_cenotvorba.uloziste import PametoveUlozisteCennikov


class CennikVstupTest(CennikTestCase):
    def surove(self, cena):
        telo = ('{"nazov":"A","od":"2026-06-01","do":"2026-06-02",'
                '"polozky":[{"typIzby":"x","cenaZaNoc":%s}]}' % cena)
        return self.volaj("POST", ZAKLAD_CENNIKOV, MANAZER, surove=telo.encode())

    def test_cena_sa_posudzuje_desiatkovo(self):
        for cena in ("0.01", "80.10", "80.000", "99999.99", "100000.00", "1e5", "1e2"):
            with self.subTest(cena):
                self.assertEqual(self.surove(cena).status, 201)
        for cena in ("0.001", "80.0000000000000000000000000000001", "100000.01",
                     "1e999999", "NaN", "Infinity", "true", '"80"', "null"):
            with self.subTest(cena):
                self.assertEqual(self.surove(cena).status, 400)
        ceny = {c["polozky"][0]["cenaZaNoc"] for c in self.cenniky().telo["cenniky"]}
        self.assertIn(80.1, ceny)

    def test_nezname_polia_a_zly_tvar_su_400(self):
        pripady = [dict(self.udaje(), stav="Aktivny"), dict(self.udaje(), zmenil=MANAZER),
                   self.udaje(od="20260601"), self.udaje(do="2026-02-30"), self.udaje(polozky="x"),
                   self.udaje(polozky=[{"typIzby": "x", "cenaZaNoc": 1, "navyse": 1}]), []]
        for telo in pripady:
            with self.subTest(telo=telo):
                self.assertEqual(self.vytvor_cennik(telo).status, 400)

    def test_texty_sa_orezu_a_diakritika_sa_rozlisuje(self):
        v = self.vytvor_cennik(self.udaje(nazov="  Leto ", polozky=[
            {"typIzby": " lôžko ", "cenaZaNoc": 1}, {"typIzby": "lozko", "cenaZaNoc": 2}]))
        self.assertEqual(v.status, 201)
        self.assertEqual((v.telo["nazov"], [p["typIzby"] for p in v.telo["polozky"]]), ("Leto", ["lôžko", "lozko"]))

    def test_poradie_kontrol(self):
        aktivny = self.novy_cennik(aktivny=True)
        self.assertEqual(self.uprav_cennik("x", {}, None).status, 401)
        self.assertEqual(self.uprav_cennik("x", {}, RECEPCNY).status, 403)
        self.assertEqual(self.uprav_cennik("x", {}).status, 400)
        self.assertEqual(self.uprav_cennik("x", self.udaje()).status, 404)
        self.assertEqual(self.uprav_cennik(aktivny, {}).status, 400)

    def test_neznama_rola_cesta_a_metoda(self):
        self.assertEqual(self.cenniky("ROLE-Neznama").status, 403)
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_CENNIKOV}/a/b/c", MANAZER).status, 404)
        self.assertEqual(self.volaj("PATCH", f"{ZAKLAD_CENNIKOV}/a", MANAZER).status, 405)


class CennikSubehTest(unittest.TestCase):
    def test_zo_subeznych_aktivacii_uspeje_jedina(self):
        sluzba = SpravaCennikovSluzba(PametoveUlozisteCennikov())
        telo = {"nazov": "A", "od": "2026-06-01", "do": "2026-06-30",
                "polozky": [{"typIzby": "x", "cenaZaNoc": 1}]}
        idecka = [sluzba.vytvorit(MANAZER, telo).id_cennika for _ in range(20)]
        bariera, uspechy = threading.Barrier(len(idecka)), []

        def aktivuj(i):
            bariera.wait()
            try:
                uspechy.append(sluzba.aktivovat(MANAZER, i))
            except Konflikt:
                pass

        vlakna = [threading.Thread(target=aktivuj, args=(i,)) for i in idecka]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(5)
        self.assertEqual(len(uspechy), 1)


if __name__ == "__main__":
    unittest.main()

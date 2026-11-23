"""Contract testy voči approved contractu vyhladavanie-rezervacii 0.1.0.

Stdlib nevie parsovať YAML, preto sa z contractu číta text: cesta, operationId, parametre a dokumentované kódy
sa porovnajú s tabuľkou prípadov (každý dokumentovaný kód musí byť v teste vyvolaný a žiadny navyše).
"""
import os
import re
import unittest

from podpora import RECEPCNY, UDRZBA, ZAKLAD_REZERVACII, ProstredieTestCase, datum

CONTRACT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved",
                        "vyhladavanie-rezervacii.openapi.yaml")
PROBLEM = "application/problem+json"
JSON = "application/json"
POLIA = {"idRezervacie", "cisloIzby", "od", "do", "stav", "menoHosta"}
PARAMETRE = {"idRezervacie", "cisloIzby", "od", "do", "stav", "menoHosta"}


def z_contractu():
    cesty, operacie, kody, parametre, aktualna, v_parametroch = set(), [], set(), set(), None, False
    with open(CONTRACT, encoding="utf-8") as f:
        for riadok in f:
            if riadok.startswith("components:"):
                v_parametroch = True
            if not v_parametroch:
                if m := re.match(r"^  (/\S+):\s*$", riadok):
                    cesty.add(m.group(1))
                if m := re.search(r"operationId:\s*(\w+)", riadok):
                    aktualna = m.group(1)
                    operacie.append(aktualna)
                if m := re.match(r"^\s+'(\d{3})':", riadok):
                    kody.add((aktualna, int(m.group(1))))
            elif m := re.match(r"^      name:\s*(\w+)", riadok):
                parametre.add(m.group(1))
    return cesty, operacie, kody, parametre


class VyhladavanieContractTest(ProstredieTestCase):
    def pripady(self):
        self.rezervuj_hosta("R-1", "101", 10, 12, "Jan Novak")

        def nedostupne():
            self.uloziste_rezervacii.nedostupne = True
            try:
                return self.vyhladaj("idRezervacie=R-1")
            finally:
                self.uloziste_rezervacii.nedostupne = False

        return {
            ("vyhladatRezervacie", 200): lambda: self.vyhladaj("idRezervacie=R-1"),
            ("vyhladatRezervacie", 400): lambda: self.vyhladaj(),
            ("vyhladatRezervacie", 401): lambda: self.vyhladaj("idRezervacie=R-1", None),
            ("vyhladatRezervacie", 403): lambda: self.vyhladaj("idRezervacie=R-1", UDRZBA),
            ("vyhladatRezervacie", 503): nedostupne,
        }

    def test_cesta_operacia_a_parametre_zodpovedaju_contractu(self):
        cesty, operacie, _, parametre = z_contractu()
        self.assertEqual(cesty, {ZAKLAD_REZERVACII})
        self.assertEqual(operacie, ["vyhladatRezervacie"])
        self.assertEqual(parametre, PARAMETRE)

    def test_kazdy_dokumentovany_kod_je_vyvolany_a_ziadny_navyse(self):
        _, _, kody, _ = z_contractu()
        pripady = self.pripady()
        self.assertEqual(set(pripady), kody)
        for (operacia, kod), vyvolaj in pripady.items():
            with self.subTest(operacia=operacia, kod=kod):
                v = vyvolaj()
                self.assertEqual(v.status, kod, v.telo)
                self.assertEqual(v.typ, JSON if kod == 200 else PROBLEM)

    def test_chyby_maju_tvar_problem_details(self):
        for kod in (400, 401, 403, 503):
            v = self.pripady()[("vyhladatRezervacie", kod)]()
            with self.subTest(kod=kod):
                self.assertEqual(v.telo["status"], kod)
                self.assertIn("title", v.telo)

    def test_odpoved_200_ma_schemu_VysledokVyhladavania(self):
        self.rezervuj_hosta("R-2", "102", 20, 21, "Eva Kovacova", "Ubytovana")
        v = self.vyhladaj(f"od={datum(1)}&do={datum(31)}")
        self.assertEqual(set(v.telo), {"rezervacie"})
        for r in v.telo["rezervacie"]:
            self.assertEqual(set(r), POLIA)
            self.assertIn(r["stav"], ("Rezervovana", "Ubytovana", "Odhlasena"))
            self.assertRegex(r["od"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertRegex(r["do"], r"^\d{4}-\d{2}-\d{2}$")

    def test_neplatne_vstupy_su_400(self):
        self.rezervuj_hosta("R-1", "101", 10, 12, "Jan Novak")
        for query in (f"od={datum(10)}", f"do={datum(10)}", "od=2026-13-40&do=2026-13-41", "od=x&do=y",
                      "stav=Neznamy", "idRezervacie=", "menoHosta=", "idRezervacie=R-1&idRezervacie=R-2"):
            with self.subTest(query=query):
                v = self.vyhladaj(query)
                self.assertEqual((v.status, v.typ), (400, PROBLEM), v.telo)

    def test_poradie_kontrol_401_403_400(self):
        self.assertEqual(self.vyhladaj("", None).status, 401)         # 401 pred 400
        self.assertEqual(self.vyhladaj("", UDRZBA).status, 403)       # 403 pred 400
        self.assertEqual(self.vyhladaj("", RECEPCNY).status, 400)
        self.assertEqual(self.vyhladaj("stav=Neznamy", "Neznama").status, 403)   # neznáma rola -> 403 (ADR-004)

    def test_ina_metoda_nie_je_povolena(self):
        self.assertEqual(self.volaj("POST", ZAKLAD_REZERVACII + "?idRezervacie=R-1", RECEPCNY).status, 405)

    def test_kalendarove_cesty_su_nezmenene(self):
        self.assertEqual(self.check_in("R-NEEXISTUJE").status, 404)   # POST /rezervacie/{id}/zapisy-check-inu


if __name__ == "__main__":
    unittest.main()

"""Contract testy voči approved contractu sprava-cennikov 0.1.0.

Stdlib nevie parsovať YAML, preto sa z contractu číta text: cesty, metódy, operationId a kódy sa porovnajú
s tabuľkou prípadov (každý dokumentovaný kód musí byť vyvolaný a žiadny navyše).
"""
import os
import re
import unittest

from podpora import MANAZER, RECEPCNY, CennikTestCase

CONTRACT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved",
                        "sprava-cennikov.openapi.yaml")
PROBLEM = "application/problem+json"
JSON = "application/json"
POLIA = {"idCennika", "nazov", "od", "do", "polozky", "stav", "zmenil", "zmeneneKedy"}
OPERACIE = {
    ("/cenniky", "get"): "zobrazitZoznamCennikov",
    ("/cenniky", "post"): "vytvoritCennik",
    ("/cenniky/{idCennika}", "get"): "zobrazitCennik",
    ("/cenniky/{idCennika}", "put"): "upravitCennik",
    ("/cenniky/{idCennika}", "delete"): "zmazatCennik",
    ("/cenniky/{idCennika}/aktivacie", "post"): "aktivovatCennik",
    ("/cenniky/{idCennika}/deaktivacie", "post"): "deaktivovatCennik",
}


def z_contractu():
    operacie, kody, cesta, metoda = {}, set(), None, None
    with open(CONTRACT, encoding="utf-8") as f:
        for riadok in f:
            if riadok.startswith("components:"):
                break
            if m := re.match(r"^  (/\S+):\s*$", riadok):
                cesta = m.group(1)
            elif m := re.match(r"^    (get|post|put|delete|patch):\s*$", riadok):
                metoda = m.group(1)
            elif m := re.search(r"operationId:\s*(\w+)", riadok):
                operacie[(cesta, metoda)] = m.group(1)
            elif m := re.match(r"^        '(\d{3})':", riadok):
                kody.add((operacie[(cesta, metoda)], int(m.group(1))))
    return operacie, kody


class CennikContractTest(CennikTestCase):
    def pripady(self):
        koncept = self.novy_cennik(od="2027-01-01", do="2027-01-31")
        aktivny = self.novy_cennik(aktivny=True)
        na_deaktivaciu = self.novy_cennik(aktivny=True, od="2029-01-01", do="2029-01-31")

        def nedostupne(volanie):
            def spusti():
                self.uloziste_cennikov.nedostupne = True
                try:
                    return volanie()
                finally:
                    self.uloziste_cennikov.nedostupne = False
            return spusti

        def novy():
            return self.novy_cennik(od="2028-01-01", do="2028-01-31")

        na_cenniku = {
            "zobrazitCennik": (200, self.cennik, lambda: koncept),
            "upravitCennik": (200, lambda i, r=MANAZER: self.uprav_cennik(i, self.udaje(), r), novy),
            "zmazatCennik": (204, self.zmaz_cennik, novy),
            "aktivovatCennik": (201, self.aktivuj, novy),
            "deaktivovatCennik": (201, self.deaktivuj, lambda: na_deaktivaciu),
        }
        pripady = {
            ("zobrazitZoznamCennikov", 200): self.cenniky,
            ("zobrazitZoznamCennikov", 401): lambda: self.cenniky(None),
            ("zobrazitZoznamCennikov", 403): lambda: self.cenniky(RECEPCNY),
            ("zobrazitZoznamCennikov", 503): nedostupne(self.cenniky),
            ("vytvoritCennik", 201): self.vytvor_cennik,
            ("vytvoritCennik", 400): lambda: self.vytvor_cennik({}),
            ("vytvoritCennik", 401): lambda: self.vytvor_cennik(rola=None),
            ("vytvoritCennik", 403): lambda: self.vytvor_cennik(rola=RECEPCNY),
            ("vytvoritCennik", 503): nedostupne(self.vytvor_cennik),
        }
        for operacia, (uspech, volanie, cielovy) in na_cenniku.items():
            pripady[(operacia, uspech)] = lambda v=volanie, c=cielovy: v(c())
            pripady[(operacia, 401)] = lambda v=volanie: v(koncept, None)
            pripady[(operacia, 403)] = lambda v=volanie: v(koncept, RECEPCNY)
            pripady[(operacia, 404)] = lambda v=volanie: v("neexistuje")
            pripady[(operacia, 503)] = nedostupne(lambda v=volanie: v(koncept))
        pripady[("upravitCennik", 400)] = lambda: self.uprav_cennik(koncept, {})
        pripady[("upravitCennik", 409)] = lambda: self.uprav_cennik(aktivny, self.udaje())
        pripady[("zmazatCennik", 409)] = lambda: self.zmaz_cennik(aktivny)
        pripady[("aktivovatCennik", 409)] = lambda: self.aktivuj(aktivny)
        pripady[("deaktivovatCennik", 409)] = lambda: self.deaktivuj(koncept)
        return pripady

    def test_cesty_metody_a_operacie(self):
        self.assertEqual(z_contractu()[0], OPERACIE)

    def test_kazdy_dokumentovany_kod_je_vyvolany_a_ziadny_navyse(self):
        _, kody = z_contractu()
        pripady = self.pripady()
        self.assertEqual(set(pripady), kody)
        for (operacia, kod), vyvolaj in pripady.items():
            with self.subTest(operacia=operacia, kod=kod):
                v = vyvolaj()
                self.assertEqual(v.status, kod, v.telo)
                if kod == 204:
                    self.assertIsNone(v.telo)
                elif kod < 300:
                    self.assertEqual(v.typ, JSON)
                    for c in v.telo.get("cenniky", [v.telo]):
                        self.assertEqual(set(c), POLIA)
                else:
                    self.assertEqual((v.typ, v.telo["status"]), (PROBLEM, kod))
                    self.assertIn("title", v.telo)


if __name__ == "__main__":
    unittest.main()

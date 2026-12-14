"""Contract testy voči approved contractu e-faktury 0.1.0 (HTTP aj port statny-portal).

Stdlib nevie parsovať YAML, preto sa z contractu číta text (ako pri parovanie-platieb).
"""
import os
import re
import unittest

from podpora import RECEPCNY, UCTOVNIK, EFakturaTestCase

from fakturacia_a_uctovnictvo.uloziste import UlozisteFakturNedostupne

SCHVALENE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved")
PROBLEM = "application/problem+json"
CESTA = "/faktury/{cisloFaktury}/odoslania"
POLIA = ["cisloFaktury", "stavOdoslania", "odoslal", "odoslaneKedy", "dovodOdmietnutia"]


def text(subor):
    with open(os.path.join(SCHVALENE, subor), encoding="utf-8") as f:
        return f.read()


def z_contractu():
    operacie, kody, cesta, metoda = {}, set(), None, None
    for riadok in text("e-faktury.openapi.yaml").splitlines():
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


class EFakturyContractTest(EFakturaTestCase):
    def setUp(self):
        super().setUp()
        self.faktura_265()

    def test_operacie(self):
        self.assertEqual(z_contractu()[0], {(CESTA, "post"): "odoslatEFakturu",
                                            (CESTA, "get"): "zobrazitStavOdoslania"})

    def test_kazdy_dokumentovany_kod_a_ziadny_navyse(self):
        def nedostupne(volanie):
            def spusti():
                self.uloziste_faktur.nedostupne = True
                try:
                    return volanie()
                finally:
                    self.uloziste_faktur.nedostupne = False
            return spusti

        pripady = [
            ("zobrazitStavOdoslania", 200, self.stav_odoslania),
            ("zobrazitStavOdoslania", 401, lambda: self.stav_odoslania(rola=None)),
            ("zobrazitStavOdoslania", 403, lambda: self.stav_odoslania(rola=RECEPCNY)),
            ("zobrazitStavOdoslania", 404, lambda: self.stav_odoslania("2026-9999")),
            ("zobrazitStavOdoslania", 503, nedostupne(self.stav_odoslania)),
            ("odoslatEFakturu", 400, lambda: self.odosli_fakturu(surove=b"{}")),
            ("odoslatEFakturu", 401, lambda: self.odosli_fakturu(rola=None)),
            ("odoslatEFakturu", 403, lambda: self.odosli_fakturu(rola=RECEPCNY)),
            ("odoslatEFakturu", 404, lambda: self.odosli_fakturu("2026-9999")),
            ("odoslatEFakturu", 503, nedostupne(self.odosli_fakturu)),
            ("odoslatEFakturu", 200, self.odosli_fakturu),
            ("odoslatEFakturu", 409, self.odosli_fakturu),
        ]
        self.assertEqual({(o, k) for o, k, _ in pripady}, z_contractu()[1])
        for operacia, kod, volanie in pripady:
            with self.subTest(operacia=operacia, kod=kod):
                v = volanie()
                self.assertEqual(v.status, kod, v.telo)
                self.assertEqual(v.typ, "application/json" if kod == 200 else PROBLEM)

    def test_polia_odpovede(self):
        v = self.stav_odoslania()
        self.assertEqual(v.telo, {"cisloFaktury": "2026-0001", "stavOdoslania": "Neodoslana", "odoslal": None,
                                  "odoslaneKedy": None, "dovodOdmietnutia": None})           # N6
        self.assertEqual(set(self.odosli_fakturu().telo), set(POLIA))
        self.assertIn(f"required: [{', '.join(POLIA)}]", text("e-faktury.openapi.yaml"))

    def test_port_statny_portal(self):
        self.odosli_fakturu()
        sprava = self.portal.dorucene[0]
        port = text("statny-portal.interface.yaml")
        self.assertIn('provider: "AC-IntegracnaBrana"', port)
        self.assertIn(f"required: [{', '.join(sprava)}]", port)
        for kluc in ("polozkyUbytovania", "polozkySpotreby"):
            self.assertIn(f"required: [{', '.join(sprava[kluc][0])}]", port)

    def test_sluzbu_vystavuje_iba_rozhranie_terminalu(self):      # DEC-4
        for metoda in ("GET", "POST"):
            with self.subTest(metoda=metoda):
                v = self.volaj(metoda, "/faktury/2026-0001/odoslania", UCTOVNIK, port=self.port)
                self.assertIn(v.status, (404, 405))
        self.assertEqual(self.portal.dorucene, [])


if __name__ == "__main__":
    unittest.main()

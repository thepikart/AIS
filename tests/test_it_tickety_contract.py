"""Contract testy voči approved contractom it-tickety a monitorovanie 0.1.0.

Stdlib nevie parsovať YAML, preto sa z contractu číta text (ako pri e-faktury).
"""
import os
import re
import unittest

from podpora_monitoring import BRANA, RECEPCNY, ZAKLAD, MonitoringTestCase

from monitorovaci_system.domena import CIELE

SCHVALENE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved")
PROBLEM = "application/problem+json"
CESTA_VYRIESENIA = "/it-tickety/{idTicketu}/vyriesenia"
POLIA = ["idTicketu", "ciel", "popis", "zdroj", "stav", "vytvorene", "vyriesene"]


def text(subor):
    with open(os.path.join(SCHVALENE, subor), encoding="utf-8") as f:
        return f.read()


def z_contractu():
    operacie, kody, cesta, metoda = {}, set(), None, None
    for riadok in text("it-tickety.openapi.yaml").splitlines():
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


class ItTicketyContractTest(MonitoringTestCase):
    def test_operacie(self):
        self.assertEqual(z_contractu()[0], {(ZAKLAD, "get"): "zobrazitItTickety",
                                            (ZAKLAD, "post"): "vytvoritItTicket",
                                            (CESTA_VYRIESENIA, "post"): "vyriesitItTicket"})

    def test_kazdy_dokumentovany_kod_a_ziadny_navyse(self):
        def nedostupne(volanie):
            def spusti():
                self.uloziste.nedostupne = True
                try:
                    return volanie()
                finally:
                    self.uloziste.nedostupne = False
            return spusti

        id_ticketu = self.zaloz().telo["idTicketu"]
        pripady = [
            ("zobrazitItTickety", 200, self.zobraz),
            ("zobrazitItTickety", 401, lambda: self.zobraz(rola=None)),
            ("zobrazitItTickety", 403, lambda: self.zobraz(rola=RECEPCNY)),
            ("zobrazitItTickety", 503, nedostupne(self.zobraz)),
            ("vytvoritItTicket", 201, self.zaloz),
            ("vytvoritItTicket", 400, lambda: self.zaloz(popis="")),
            ("vytvoritItTicket", 401, lambda: self.zaloz(rola=None)),
            ("vytvoritItTicket", 403, lambda: self.zaloz(rola=RECEPCNY)),
            ("vytvoritItTicket", 503, nedostupne(self.zaloz)),
            ("vyriesitItTicket", 400, lambda: self.vyries(id_ticketu, surove=b"{}")),
            ("vyriesitItTicket", 401, lambda: self.vyries(id_ticketu, rola=None)),
            ("vyriesitItTicket", 403, lambda: self.vyries(id_ticketu, rola=RECEPCNY)),
            ("vyriesitItTicket", 404, lambda: self.vyries("neexistuje")),
            ("vyriesitItTicket", 503, nedostupne(lambda: self.vyries(id_ticketu))),
            ("vyriesitItTicket", 201, lambda: self.vyries(id_ticketu)),
            ("vyriesitItTicket", 409, lambda: self.vyries(id_ticketu)),
        ]
        self.assertEqual({(o, k) for o, k, _ in pripady}, z_contractu()[1])
        for operacia, kod, volanie in pripady:
            with self.subTest(operacia=operacia, kod=kod):
                v = volanie()
                self.assertEqual(v.status, kod, v.telo)
                self.assertEqual(v.typ, PROBLEM if kod >= 400 else "application/json")

    def test_polia_a_hodnoty_ticketu(self):
        v = self.zaloz()
        self.assertEqual(list(v.telo), POLIA)
        openapi = text("it-tickety.openapi.yaml")
        self.assertIn(f"required: [{', '.join(POLIA)}]", openapi)
        self.assertIn(f"enum: [{', '.join(CIELE)}]", openapi)
        self.assertIn(f"enum: [{', '.join(CIELE)}]".replace(", ", '", "').replace("[", '["').replace("]", '"]'),
                      text("monitorovanie.interface.yaml"))

    def test_kontrola_dostupnosti_nie_je_http_operacia(self):      # N1
        self.assertIn("exposed_over_http: false", text("monitorovanie.interface.yaml"))
        self.assertEqual(self.volaj("POST", "/kontroly", RECEPCNY).status, 404)
        [ticket] = self.kontrola(BRANA)
        self.assertEqual(ticket.ciel, BRANA)


if __name__ == "__main__":
    unittest.main()

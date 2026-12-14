"""Contract testy voči approved contractu parovanie-platieb 0.2.0 (HTTP aj port bankovy-system).

Stdlib nevie parsovať YAML, preto sa z contractu číta text (ako pri fakturacia).
"""
import os
import re
import unittest

from podpora import RECEPCNY, UCTOVNIK, ParovanieTestCase

from fakturacia_a_uctovnictvo.porty import PlatbaZBanky
from fakturacia_a_uctovnictvo.uloziste import UlozisteTransakciiNedostupne

SCHVALENE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved")
PROBLEM = "application/problem+json"
POLIA = {"idTransakcie", "datum", "suma", "variabilnySymbol", "platitel", "stav", "cisloFaktury",
         "sposobParovania", "zmenil", "zmeneneKedy"}
OPERACIE = {
    ("/nacitania-transakcii", "post"): "nacitatTransakcie",
    ("/bankove-transakcie", "get"): "zobrazitZoznamTransakcii",
    ("/bankove-transakcie/{idTransakcie}", "get"): "zobrazitTransakciu",
    ("/bankove-transakcie/{idTransakcie}/parovania", "post"): "sparovatTransakciu",
    ("/bankove-transakcie/{idTransakcie}/zrusenia-parovania", "post"): "zrusitParovanie",
}


def text(subor):
    with open(os.path.join(SCHVALENE, subor), encoding="utf-8") as f:
        return f.read()


def z_contractu():
    operacie, kody, cesta, metoda = {}, set(), None, None
    for riadok in text("parovanie-platieb.openapi.yaml").splitlines():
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


def camel(nazov):
    prve, *dalsie = nazov.split("_")
    return prve + "".join(d.capitalize() for d in dalsie)


class ParovanieContractTest(ParovanieTestCase):
    def uloziste_nedostupne(self, ano):
        def zlyhaj(*args):
            raise UlozisteTransakciiNedostupne()

        for metoda in ("pridat_a_sparovat", "najst", "zoznam", "sparovat", "zrusit"):
            if ano:
                setattr(self.uloziste_transakcii, metoda, zlyhaj)
            else:
                self.uloziste_transakcii.__dict__.pop(metoda, None)

    def test_operacie(self):
        self.assertEqual(z_contractu()[0], OPERACIE)

    def test_kazdy_dokumentovany_kod_a_ziadny_navyse(self):
        self.faktura_265()
        self.platba(vs=None)
        self.nacitane()

        def nedostupne(volanie):
            def spusti():
                self.uloziste_nedostupne(True)
                try:
                    return volanie()
                finally:
                    self.uloziste_nedostupne(False)
            return spusti

        pripady = [
            ("nacitatTransakcie", 200, self.nacitaj_banku),
            ("nacitatTransakcie", 400, lambda: self.nacitaj_banku(surove=b"{}")),
            ("nacitatTransakcie", 401, lambda: self.nacitaj_banku(None)),
            ("nacitatTransakcie", 403, lambda: self.nacitaj_banku(RECEPCNY)),
            ("nacitatTransakcie", 503, nedostupne(self.nacitaj_banku)),
            ("zobrazitZoznamTransakcii", 200, self.transakcie),
            ("zobrazitZoznamTransakcii", 401, lambda: self.transakcie(None)),
            ("zobrazitZoznamTransakcii", 403, lambda: self.transakcie(RECEPCNY)),
            ("zobrazitZoznamTransakcii", 503, nedostupne(self.transakcie)),
            ("zobrazitTransakciu", 200, self.transakcia),
            ("zobrazitTransakciu", 401, lambda: self.transakcia(rola=None)),
            ("zobrazitTransakciu", 403, lambda: self.transakcia(rola=RECEPCNY)),
            ("zobrazitTransakciu", 404, lambda: self.transakcia("X")),
            ("zobrazitTransakciu", 503, nedostupne(self.transakcia)),
            ("sparovatTransakciu", 400, lambda: self.sparuj(telo={})),
            ("sparovatTransakciu", 401, lambda: self.sparuj(rola=None)),
            ("sparovatTransakciu", 403, lambda: self.sparuj(rola=RECEPCNY)),
            ("sparovatTransakciu", 404, lambda: self.sparuj("X")),
            ("sparovatTransakciu", 503, nedostupne(self.sparuj)),
            ("sparovatTransakciu", 200, self.sparuj),
            ("sparovatTransakciu", 409, self.sparuj),
            ("zrusitParovanie", 400, lambda: self.zrus(surove=b"{}")),
            ("zrusitParovanie", 401, lambda: self.zrus(rola=None)),
            ("zrusitParovanie", 403, lambda: self.zrus(rola=RECEPCNY)),
            ("zrusitParovanie", 404, lambda: self.zrus("X")),
            ("zrusitParovanie", 503, nedostupne(self.zrus)),
            ("zrusitParovanie", 200, self.zrus),
            ("zrusitParovanie", 409, self.zrus),
        ]
        self.assertEqual({(o, k) for o, k, _ in pripady}, z_contractu()[1])
        for operacia, kod, volanie in pripady:
            with self.subTest(operacia=operacia, kod=kod):
                v = volanie()
                self.assertEqual(v.status, kod, v.telo)
                self.assertEqual(v.typ, "application/json" if kod == 200 else PROBLEM)

    def test_polia_odpovedi(self):
        self.platba(vs=None, platitel=None)
        v = self.nacitaj_banku()
        self.assertEqual(set(v.telo), {"pocetNovych", "pocetSparovanych", "pocetPreskocenych"})
        t = self.transakcia().telo
        self.assertEqual(set(t), POLIA)                                  # N6
        self.assertEqual((t["variabilnySymbol"], t["platitel"], t["cisloFaktury"]), (None, None, None))
        self.assertEqual(t["zmenil"], UCTOVNIK)
        contract = text("parovanie-platieb.openapi.yaml")
        self.assertIn("required: [idTransakcie, datum, suma, variabilnySymbol, platitel, stav, cisloFaktury, "
                      "sposobParovania, zmenil, zmeneneKedy]", contract)

    def test_sluzbu_vystavuje_iba_rozhranie_terminalu(self):      # ADR-009
        self.assertIn("x-exposed-by: AI-RozhranieTerminalu", text("parovanie-platieb.openapi.yaml"))
        for metoda, cesta, _ in (("POST", "/nacitania-transakcii", 0), ("GET", "/bankove-transakcie", 0),
                                 ("GET", "/bankove-transakcie/TX-1", 0),
                                 ("POST", "/bankove-transakcie/TX-1/parovania", 0),
                                 ("POST", "/bankove-transakcie/TX-1/zrusenia-parovania", 0)):
            with self.subTest(cesta=cesta):
                self.assertEqual(self.volaj(metoda, cesta, UCTOVNIK, port=self.port).status, 404)

    def test_port_implementuje_integracna_brana(self):            # ADR-009
        self.assertIn('provider: "AC-IntegracnaBrana"', text("bankovy-system.interface.yaml"))

    def test_port_banky(self):
        polia = [camel(p) for p in PlatbaZBanky._fields]
        self.assertIn(f"required: [{', '.join(polia)}]", text("bankovy-system.interface.yaml"))


if __name__ == "__main__":
    unittest.main()

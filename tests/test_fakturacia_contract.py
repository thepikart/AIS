"""Contract testy voči approved contractu fakturacia 0.1.0 (HTTP aj vnútorné rozhranie).

Stdlib nevie parsovať YAML, preto sa z contractu číta text (ako pri sprava-cennikov).
"""
import os
import re
import unittest

from podpora import RECEPCNY, FakturaTestCase

from evidencia_spotreby.uloziste import KonzumnyListok
from recepcia_a_rezervacie.pre_fakturaciu import RezervaciaPreFakturaciu

SCHVALENE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved")
PROBLEM = "application/problem+json"
JSON = "application/json"
POLIA = {"cisloFaktury", "vystaveneKedy", "vystavil", "idRezervacie", "menoHosta", "izba", "od", "do",
         "polozkyUbytovania", "polozkySpotreby", "sumaSpolu", "stav"}
OPERACIE = {
    ("/faktury", "get"): "zobrazitZoznamFaktur",
    ("/faktury", "post"): "vystavitFakturu",
    ("/faktury/{cisloFaktury}", "get"): "zobrazitFakturu",
}


def text(subor):
    with open(os.path.join(SCHVALENE, subor), encoding="utf-8") as f:
        return f.read()


def z_contractu():
    operacie, kody, cesta, metoda = {}, set(), None, None
    for riadok in text("fakturacia.openapi.yaml").splitlines():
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


class FakturaContractTest(FakturaTestCase):
    def test_operacie(self):
        self.assertEqual(z_contractu()[0], OPERACIE)

    def test_kazdy_dokumentovany_kod_a_ziadny_navyse(self):
        self.aktivny_cennik()
        self.odhlasena("R1")
        self.odhlasena("R2", stav="Ubytovana")
        cislo = self.vystavena("R1")["cisloFaktury"]

        def nedostupne(volanie):
            def spusti():
                self.uloziste_faktur.nedostupne = True
                try:
                    return volanie()
                finally:
                    self.uloziste_faktur.nedostupne = False
            return spusti

        def nova():
            self.odhlasena("R3")
            return self.vystav("R3")

        pripady = {
            ("zobrazitZoznamFaktur", 200): self.faktury,
            ("zobrazitZoznamFaktur", 401): lambda: self.faktury(None),
            ("zobrazitZoznamFaktur", 403): lambda: self.faktury(RECEPCNY),
            ("zobrazitZoznamFaktur", 503): nedostupne(self.faktury),
            ("vystavitFakturu", 201): nova,
            ("vystavitFakturu", 400): lambda: self.vystav(telo={}),
            ("vystavitFakturu", 401): lambda: self.vystav(rola=None),
            ("vystavitFakturu", 403): lambda: self.vystav(rola=RECEPCNY),
            ("vystavitFakturu", 404): lambda: self.vystav("NEEXISTUJE"),
            ("vystavitFakturu", 409): lambda: self.vystav("R2"),
            ("vystavitFakturu", 503): nedostupne(lambda: self.vystav("R1")),
            ("zobrazitFakturu", 200): lambda: self.faktura(cislo),
            ("zobrazitFakturu", 401): lambda: self.faktura(cislo, None),
            ("zobrazitFakturu", 403): lambda: self.faktura(cislo, RECEPCNY),
            ("zobrazitFakturu", 404): lambda: self.faktura("2026-9999"),
            ("zobrazitFakturu", 503): nedostupne(lambda: self.faktura(cislo)),
        }
        self.assertEqual(set(pripady), z_contractu()[1])
        for (operacia, kod), volanie in pripady.items():
            with self.subTest(operacia=operacia, kod=kod):
                v = volanie()
                self.assertEqual(v.status, kod, v.telo)
                self.assertEqual(v.typ, JSON if kod < 300 else PROBLEM)
                if kod >= 400:
                    self.assertEqual(v.telo["status"], kod)

    def test_polia_faktury_a_poloziek(self):
        self.aktivny_cennik()
        self.odhlasena()
        self.spotreba()
        f = self.vystavena()
        self.assertEqual(set(f), POLIA)
        self.assertEqual(set(f["polozkyUbytovania"][0]), {"typIzby", "cenaZaNoc", "pocetNoci", "suma"})
        self.assertEqual(set(f["polozkySpotreby"][0]), {"nazovPolozky", "mnozstvo", "jednotkovaCena", "suma"})
        self.assertRegex(f["cisloFaktury"], r"^[0-9]{4}-[0-9]{4}$")

    def test_vnutorne_rozhranie(self):
        contract = text("fakturacia-zdroje.interface.yaml")
        povinne = [set(m.split(", ")) for m in re.findall(r"required: \[([^\]]+)\]", contract)]
        self.assertIn({camel(p) for p in RezervaciaPreFakturaciu._fields}, povinne)
        self.assertIn({camel(p) for p in KonzumnyListok._fields}, povinne)


if __name__ == "__main__":
    unittest.main()

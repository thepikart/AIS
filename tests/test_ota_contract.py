"""Contract testy voči approved contractu ota-rozhranie 0.1.0 (kontrola textu YAML, bez knižnice)."""
import os
import re
import unittest

from podpora import OtaTestCase

APPROVED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved")


def nacitaj(nazov):
    with open(os.path.join(APPROVED, nazov), encoding="utf-8") as f:
        return f.read()


class OtaContractTest(OtaTestCase):
    def setUp(self):
        super().setUp()
        self.api = nacitaj("ota-rozhranie.openapi.yaml")

    def schema(self, nazov):
        """Zoznam required polí schémy z components/schemas."""
        blok = re.split(rf"^    {nazov}:$", self.api, flags=re.M)[1]
        return set(re.search(r"required: \[(.*?)\]", blok).group(1).split(", "))

    def operacia(self, cesta, metoda):
        blok = re.split(rf"^  {cesta}:$", self.api, flags=re.M)[1]
        blok = re.split(r"^  /|^components:", blok, flags=re.M)[0]
        self.assertIn(f"\n    {metoda}:\n", blok)
        return blok

    def test_cesty_a_operation_id(self):
        cesty = re.findall(r"^  (/\S+):$", self.api, flags=re.M)
        self.assertEqual(cesty, ["/externe-objednavky", "/aktivne-cenniky"])
        self.assertEqual(re.findall(r"operationId: (\w+)", self.api), ["odoslatRezervaciu", "zobrazitAktivneCenniky"])

    def test_stavove_kody_odoslania(self):
        blok = self.operacia("/externe-objednavky", "post")
        ziskane = [self.odosli().status, self.odosli().status, self.odosli({}).status,
                   self.odosli(kluc=None).status, self.odosli(self.objednavka(cislo="A-2")).status]
        self.uloziste_rezervacii.nedostupne = True
        ziskane.append(self.odosli().status)
        self.assertEqual(ziskane, [201, 200, 400, 401, 409, 503])
        self.assertEqual(set(re.findall(r"^        '(\d+)':", blok, flags=re.M)), {str(s) for s in ziskane})

    def test_stavove_kody_cennikov(self):
        blok = self.operacia("/aktivne-cenniky", "get")
        ziskane = [self.ceny().status, self.ceny(kluc=None).status]
        self.uloziste_cennikov.nedostupne = True
        ziskane.append(self.ceny().status)
        self.assertEqual(ziskane, [200, 401, 503])
        self.assertEqual(set(re.findall(r"^        '(\d+)':", blok, flags=re.M)), {str(s) for s in ziskane})

    def test_polia_poziadavky_a_odpovede(self):
        self.assertEqual(set(self.objednavka()), self.schema("ExternaObjednavka"))
        self.assertEqual(set(self.odosli().telo), self.schema("PotvrdenieRezervacie"))
        self.novy_cennik(aktivny=True)
        telo = self.ceny().telo
        self.assertEqual(set(telo), self.schema("ZoznamAktivnychCennikov"))
        self.assertEqual(set(telo["cenniky"][0]), self.schema("AktivnyCennik"))
        self.assertEqual(set(telo["cenniky"][0]["polozky"][0]), self.schema("Tarifa"))

    def test_hlavicka_s_klucom(self):
        self.assertIn("name: X-API-Key", self.api)

    def test_vnutorne_volania(self):
        itf = nacitaj("ota-zdroje.interface.yaml")
        self.assertIn("required: [idRezervacie, stav, vytvorena]", itf)
        from recepcia_a_rezervacie.prijem_objednavok import PrijataObjednavka
        self.assertEqual(PrijataObjednavka._fields, ("id_rezervacie", "stav", "vytvorena"))


if __name__ == "__main__":
    unittest.main()

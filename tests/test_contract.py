"""Contract testy voči approved contractu servisne-tickety 0.1.1.

Stdlib nevie parsovať YAML, preto sa z contractu číta text: cesty, operationId a dokumentované kódy
sa porovnajú s tabuľkou prípadov (každý dokumentovaný kód musí byť v teste vyvolaný a žiadny navyše).
"""
import os
import re
import unittest

from podpora import RECEPCNY, UDRZBA, ZAKLAD, ProstredieTestCase

CONTRACT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved",
                        "servisne-tickety.openapi.yaml")
CAS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")
PROBLEM = "application/problem+json"
JSON = "application/json"


def z_contractu():
    cesty, operacie, kody, aktualna = set(), [], set(), None
    with open(CONTRACT, encoding="utf-8") as f:
        for riadok in f:
            if riadok.startswith("components:"):
                break
            if m := re.match(r"^  (/\S+):\s*$", riadok):
                cesty.add(m.group(1))
            if m := re.search(r"operationId:\s*(\w+)", riadok):
                aktualna = m.group(1)
                operacie.append(aktualna)
            if m := re.match(r"^\s+'(\d{3})':", riadok):
                kody.add((aktualna, int(m.group(1))))
    return cesty, operacie, kody


class ContractTest(ProstredieTestCase):
    def pripady(self):
        """(operationId, kód) -> funkcia, ktorá daný kód vyvolá."""
        def zalozen():
            return self.vytvor()["idTicketu"]

        def nedostupne(f):
            def vnutri():
                self.uloziste.nedostupne = True
                try:
                    return f()
                finally:
                    self.uloziste.nedostupne = False
            return vnutri

        def s_ticketom(f):
            return lambda: f(zalozen())

        return {
            ("vytvoritServisnyTicket", 201): lambda: self.volaj("POST", ZAKLAD, RECEPCNY, {"cisloIzby": "1", "popis": "x"}),
            ("vytvoritServisnyTicket", 400): lambda: self.volaj("POST", ZAKLAD, RECEPCNY, {"popis": "x"}),
            ("vytvoritServisnyTicket", 401): lambda: self.volaj("POST", ZAKLAD, None, {"cisloIzby": "1", "popis": "x"}),
            ("vytvoritServisnyTicket", 403): lambda: self.volaj("POST", ZAKLAD, UDRZBA, {"cisloIzby": "1", "popis": "x"}),
            ("vytvoritServisnyTicket", 503): nedostupne(lambda: self.volaj("POST", ZAKLAD, RECEPCNY, {"cisloIzby": "1", "popis": "x"})),
            ("zobrazitServisneTickety", 200): lambda: self.volaj("GET", ZAKLAD, UDRZBA),
            ("zobrazitServisneTickety", 401): lambda: self.volaj("GET", ZAKLAD),
            ("zobrazitServisneTickety", 403): lambda: self.volaj("GET", ZAKLAD, "ACT-Ina"),
            ("zobrazitServisneTickety", 503): nedostupne(lambda: self.volaj("GET", ZAKLAD, RECEPCNY)),
            ("zobrazitServisnyTicket", 200): s_ticketom(lambda i: self.volaj("GET", f"{ZAKLAD}/{i}", RECEPCNY)),
            ("zobrazitServisnyTicket", 401): s_ticketom(lambda i: self.volaj("GET", f"{ZAKLAD}/{i}")),
            ("zobrazitServisnyTicket", 403): s_ticketom(lambda i: self.volaj("GET", f"{ZAKLAD}/{i}", "ACT-Ina")),
            ("zobrazitServisnyTicket", 404): lambda: self.volaj("GET", f"{ZAKLAD}/neexistuje", UDRZBA),
            ("zobrazitServisnyTicket", 503): s_ticketom(lambda i: nedostupne(lambda: self.volaj("GET", f"{ZAKLAD}/{i}", UDRZBA))()),
            ("zmenitStavServisnehoTicketu", 201): s_ticketom(lambda i: self.zmen(i, "Prijata")),
            ("zmenitStavServisnehoTicketu", 400): s_ticketom(lambda i: self.zmen(i, "Neznamy")),
            ("zmenitStavServisnehoTicketu", 401): s_ticketom(lambda i: self.volaj("POST", f"{ZAKLAD}/{i}/zmeny-stavu", None, {"cielovyStav": "Prijata"})),
            ("zmenitStavServisnehoTicketu", 403): s_ticketom(lambda i: self.zmen(i, "Prijata", rola=RECEPCNY)),
            ("zmenitStavServisnehoTicketu", 404): lambda: self.zmen("neexistuje", "Prijata"),
            ("zmenitStavServisnehoTicketu", 409): s_ticketom(lambda i: self.zmen(i, "Vyriesena")),
            ("zmenitStavServisnehoTicketu", 503): s_ticketom(lambda i: nedostupne(lambda: self.zmen(i, "Prijata"))()),
        }

    def test_operacie_a_kody_zodpovedaju_approved_contractu(self):
        cesty, operacie, kody = z_contractu()
        self.assertEqual(cesty, {"/servisne-tickety", "/servisne-tickety/{idTicketu}",
                                 "/servisne-tickety/{idTicketu}/zmeny-stavu"})
        self.assertEqual(sorted(operacie), sorted({o for o, _ in self.pripady()}))
        self.assertEqual(kody, set(self.pripady()))

    def test_kazdy_dokumentovany_kod_je_vyvolany_so_spravnym_typom_obsahu(self):
        for (operacia, kod), vyvolaj in self.pripady().items():
            with self.subTest(operacia=operacia, kod=kod):
                v = vyvolaj()
                self.assertEqual(v.status, kod, v.telo)
                if kod >= 400:
                    self.assertEqual(v.typ, PROBLEM)
                    self.assertEqual(v.telo["status"], kod)
                    self.assertIn("title", v.telo)
                else:
                    self.assertEqual(v.typ, JSON)

    def test_tvar_servisneho_ticketu(self):
        t = self.vytvor("101", "Porucha")
        self.assertEqual(set(t), {"idTicketu", "cisloIzby", "popis", "nahlasil", "vytvoreneKedy", "stav", "historiaStavov"})
        self.assertIsInstance(t["idTicketu"], str)
        self.assertTrue(t["idTicketu"])
        self.assertRegex(t["vytvoreneKedy"], CAS)
        for z in t["historiaStavov"]:
            self.assertEqual(set(z), {"doStavu", "kym", "kedy"})

    def test_klient_nesmie_nastavit_stav_ani_dalsie_polia(self):
        v = self.volaj("POST", ZAKLAD, RECEPCNY, {"cisloIzby": "1", "popis": "x", "stav": "Vyriesena"})
        self.assertEqual(v.status, 400)
        self.assertEqual(self.zmen(self.vytvor()["idTicketu"], "Prijata").status, 201)
        v = self.volaj("POST", f"{ZAKLAD}/{self.vytvor()['idTicketu']}/zmeny-stavu", UDRZBA,
                       {"cielovyStav": "Prijata", "navyse": 1})
        self.assertEqual(v.status, 400)

    def test_prazdny_a_neplatny_vstup_je_400(self):
        for telo in (b"", b"{nie json", b"[]", b'{"cisloIzby": "", "popis": "x"}',
                     b'{"cisloIzby": 5, "popis": "x"}'):
            with self.subTest(telo=telo):
                self.assertEqual(self.volaj("POST", ZAKLAD, RECEPCNY, surove=telo).status, 400)

    # ADR-004: neznáma rola 403; poradie kontrol 401, 403, 400, 404, 409
    def test_neznama_hodnota_role_je_403(self):
        self.assertEqual(self.volaj("POST", ZAKLAD, "ACT-Hotelovy-Manazer", {"cisloIzby": "1", "popis": "x"}).status, 403)

    def test_prazdna_rola_je_401(self):
        self.assertEqual(self.volaj("GET", ZAKLAD, "   ").status, 401)

    def test_poradie_kontrol(self):
        # 403 pred 400: nepovolená rola s neplatným telom
        self.assertEqual(self.volaj("POST", ZAKLAD, UDRZBA, surove=b"{nie json").status, 403)
        # 403 pred 404: recepčný mení stav neexistujúceho ticketu
        self.assertEqual(self.zmen("neexistuje", "Prijata", rola=RECEPCNY).status, 403)
        # 400 pred 404: neplatný vstup pre neexistujúci ticket
        self.assertEqual(self.zmen("neexistuje", "Neznamy").status, 400)
        # 404 pred 409
        self.assertEqual(self.zmen("neexistuje", "Vyriesena").status, 404)
        # 401 pred všetkým
        self.assertEqual(self.volaj("POST", ZAKLAD, None, surove=b"{nie json").status, 401)


if __name__ == "__main__":
    unittest.main()

"""Contract testy voči approved contractu stav-izby 0.1.0.

Stdlib nevie parsovať YAML, preto sa z contractu číta text: cesty, operationId a dokumentované kódy
sa porovnajú s tabuľkou prípadov (každý dokumentovaný kód musí byť v teste vyvolaný a žiadny navyše).
"""
import os
import re
import unittest

from podpora import RECEPCNY, UDRZBA, ZAKLAD_IZIEB, ProstredieTestCase

CONTRACT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved",
                        "stav-izby.openapi.yaml")
CAS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")
PROBLEM = "application/problem+json"
JSON = "application/json"
POLIA = {"cisloIzby", "stav", "zmenil", "zmeneneKedy", "obsadena"}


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


class StavIzbyContractTest(ProstredieTestCase):
    def pripady(self):
        """(operationId, kód) -> funkcia, ktorá daný kód vyvolá."""
        def nedostupne(f):
            def vnutri():
                self.uloziste_izieb.nedostupne = True
                try:
                    return f()
                finally:
                    self.uloziste_izieb.nedostupne = False
            return vnutri

        zoznam, jedna, zmena = ZAKLAD_IZIEB, f"{ZAKLAD_IZIEB}/101", f"{ZAKLAD_IZIEB}/101/zmeny-stavu"
        return {
            ("zobrazitStavyIzieb", 200): lambda: self.volaj("GET", zoznam, RECEPCNY),
            ("zobrazitStavyIzieb", 401): lambda: self.volaj("GET", zoznam),
            ("zobrazitStavyIzieb", 403): lambda: self.volaj("GET", zoznam, "ACT-Ina"),
            ("zobrazitStavyIzieb", 503): nedostupne(lambda: self.volaj("GET", zoznam, RECEPCNY)),
            ("zobrazitStavIzby", 200): lambda: self.volaj("GET", jedna, UDRZBA),
            ("zobrazitStavIzby", 401): lambda: self.volaj("GET", jedna),
            ("zobrazitStavIzby", 403): lambda: self.volaj("GET", jedna, "ACT-Ina"),
            ("zobrazitStavIzby", 503): nedostupne(lambda: self.volaj("GET", jedna, RECEPCNY)),
            ("zaznamenatStavIzby", 201): lambda: self.zaznamenaj("201", "VUdrzbe"),   # každý prípad má vlastnú izbu
            ("zaznamenatStavIzby", 400): lambda: self.zaznamenaj("101", "Neznamy"),
            ("zaznamenatStavIzby", 401): lambda: self.volaj("POST", zmena, None, {"cielovyStav": "VUdrzbe"}),
            ("zaznamenatStavIzby", 403): lambda: self.zaznamenaj("101", "VUdrzbe", rola=RECEPCNY),
            ("zaznamenatStavIzby", 409): lambda: self.zaznamenaj("301", "Pripravena"),   # izba bez záznamu je Pripravena
            ("zaznamenatStavIzby", 503): nedostupne(lambda: self.zaznamenaj("101", "VUdrzbe")),
        }

    def test_operacie_a_kody_zodpovedaju_approved_contractu(self):
        cesty, operacie, kody = z_contractu()
        self.assertEqual(cesty, {"/stavy-izieb", "/stavy-izieb/{cisloIzby}", "/stavy-izieb/{cisloIzby}/zmeny-stavu"})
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

    def test_tvar_stavu_izby(self):
        bez_zaznamu = self.stav_izby("101")
        self.assertEqual(set(bez_zaznamu), POLIA)
        self.assertEqual((bez_zaznamu["zmenil"], bez_zaznamu["zmeneneKedy"]), (None, None))
        v = self.zaznamenaj("101", "VUdrzbe")
        self.assertEqual(set(v.telo), POLIA)
        self.assertEqual((v.telo["zmenil"], v.telo["stav"]), (UDRZBA, "VUdrzbe"))
        self.assertRegex(v.telo["zmeneneKedy"], CAS)
        for s in self.volaj("GET", ZAKLAD_IZIEB, RECEPCNY).telo:
            self.assertEqual(set(s), POLIA)

    def test_klient_nenastavuje_rolu_ani_cas(self):
        v = self.volaj("POST", f"{ZAKLAD_IZIEB}/101/zmeny-stavu", UDRZBA,
                       {"cielovyStav": "VUdrzbe", "zmenil": "ACT-Recepcny"})
        self.assertEqual(v.status, 400)
        self.assertIsNone(self.stav_izby("101")["zmenil"])

    def test_prazdny_a_neplatny_vstup_je_400(self):
        for telo in (b"", b"{nie json", b"[]", b"{}", b'{"cielovyStav": null}'):
            with self.subTest(telo=telo):
                self.assertEqual(self.volaj("POST", f"{ZAKLAD_IZIEB}/101/zmeny-stavu", UDRZBA, surove=telo).status, 400)

    def test_izba_sa_neoveruje_a_nema_404(self):
        self.assertEqual(self.stav_izby("neexistujuca-izba-999")["stav"], "Pripravena")
        self.assertEqual(self.zaznamenaj("neexistujuca-izba-999", "VUdrzbe").status, 201)

    # ADR-004: neznáma rola 403; poradie kontrol 401, 403, 400, 409
    def test_poradie_kontrol(self):
        telo = b"{nie json"
        cesta = f"{ZAKLAD_IZIEB}/101/zmeny-stavu"
        self.assertEqual(self.volaj("POST", cesta, None, surove=telo).status, 401)
        self.assertEqual(self.volaj("POST", cesta, RECEPCNY, surove=telo).status, 403)   # 403 pred 400
        self.assertEqual(self.volaj("POST", cesta, "ACT-Ina", {"cielovyStav": "VUdrzbe"}).status, 403)
        self.assertEqual(self.zaznamenaj("101", "Neznamy").status, 400)                   # 400 pred 409
        self.assertEqual(self.zaznamenaj("101", "Pripravena").status, 409)

    def test_prazdna_rola_je_401(self):
        self.assertEqual(self.volaj("GET", ZAKLAD_IZIEB, "   ").status, 401)

    def test_nepodporovana_metoda_a_cesta(self):
        self.assertEqual(self.volaj("DELETE", f"{ZAKLAD_IZIEB}/101", UDRZBA).status, 405)
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_IZIEB}/101/zmeny-stavu", UDRZBA).status, 405)
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_IZIEB}/101/ine", UDRZBA).status, 404)


if __name__ == "__main__":
    unittest.main()

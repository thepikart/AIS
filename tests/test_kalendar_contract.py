"""Contract testy voči approved contractu kalendar-obsadenosti 0.1.0.

Stdlib nevie parsovať YAML, preto sa z contractu číta text: cesty, operationId a dokumentované kódy
sa porovnajú s tabuľkou prípadov (každý dokumentovaný kód musí byť v teste vyvolaný a žiadny navyše).
"""
import json
import os
import re
import unittest

from podpora import (RECEPCNY, UDRZBA, ZAKLAD_OBSADENOSTI, ZAKLAD_REZERVACII, ProstredieTestCase, datum)

CONTRACT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec", "contracts", "approved",
                        "kalendar-obsadenosti.openapi.yaml")
CAS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")
PROBLEM = "application/problem+json"
JSON = "application/json"
POLIA_REZERVACIE = {"idRezervacie", "cisloIzby", "od", "do", "stav", "zmenil", "zmeneneKedy"}
POLIA_DNA = {"datum", "rezervovana", "obsadena", "blokovana"}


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


class KalendarContractTest(ProstredieTestCase):
    def _nedostupne(self, uloziste, f):
        def vnutri():
            uloziste.nedostupne = True
            try:
                return f()
            finally:
                uloziste.nedostupne = False
        return vnutri

    def pripady(self):
        """(operationId, kód) -> funkcia, ktorá daný kód vyvolá (každý prípad má vlastnú rezerváciu)."""
        kal = lambda rola=RECEPCNY: self.kalendar(datum(9), datum(13), rola)   # noqa: E731
        det = lambda rola=RECEPCNY, den=datum(11): self.detail("101", den, rola)   # noqa: E731
        izby, rez = self.uloziste_izieb, self.uloziste_rezervacii
        return {
            ("zobrazitKalendarObsadenosti", 200): kal,
            ("zobrazitKalendarObsadenosti", 400): lambda: self.kalendar(datum(14), datum(10)),
            ("zobrazitKalendarObsadenosti", 401): lambda: kal(None),
            ("zobrazitKalendarObsadenosti", 403): lambda: kal(UDRZBA),
            ("zobrazitKalendarObsadenosti", 503): self._nedostupne(izby, kal),
            ("zobrazitDetailIzbyADna", 200): det,
            ("zobrazitDetailIzbyADna", 400): lambda: det(den="nie-datum"),
            ("zobrazitDetailIzbyADna", 401): lambda: det(None),
            ("zobrazitDetailIzbyADna", 403): lambda: det(UDRZBA),
            ("zobrazitDetailIzbyADna", 503): self._nedostupne(izby, det),
            ("zapisatCheckIn", 201): lambda: self.check_in("IN-OK"),
            ("zapisatCheckIn", 401): lambda: self.check_in("IN-OK", None),
            ("zapisatCheckIn", 403): lambda: self.check_in("IN-OK", UDRZBA),
            ("zapisatCheckIn", 404): lambda: self.check_in("neexistuje"),
            ("zapisatCheckIn", 409): lambda: self.check_in("IN-409"),
            ("zapisatCheckIn", 503): self._nedostupne(izby, lambda: self.check_in("IN-503")),
            ("zapisatCheckOut", 201): lambda: self.check_out("OUT-OK"),
            ("zapisatCheckOut", 401): lambda: self.check_out("OUT-OK", None),
            ("zapisatCheckOut", 403): lambda: self.check_out("OUT-OK", UDRZBA),
            ("zapisatCheckOut", 404): lambda: self.check_out("neexistuje"),
            ("zapisatCheckOut", 409): lambda: self.check_out("OUT-409"),
            ("zapisatCheckOut", 503): self._nedostupne(rez, lambda: self.check_out("OUT-503")),
        }

    def priprav(self):
        self.rezervuj("R-DETAIL", "101", 10, 12)
        self.rezervuj("IN-OK", "201", 10, 12)
        self.rezervuj("IN-409", "202", 10, 12, "Ubytovana")
        self.rezervuj("IN-503", "203", 10, 12)
        self.rezervuj("OUT-OK", "301", 10, 12, "Ubytovana")
        self.rezervuj("OUT-409", "302", 10, 12)
        self.rezervuj("OUT-503", "303", 10, 12, "Ubytovana")

    def test_operacie_a_kody_zodpovedaju_approved_contractu(self):
        cesty, operacie, kody = z_contractu()
        self.assertEqual(cesty, {"/obsadenosti-izieb", "/obsadenosti-izieb/{cisloIzby}/dni/{datum}",
                                 "/rezervacie/{idRezervacie}/zapisy-check-inu",
                                 "/rezervacie/{idRezervacie}/zapisy-check-outu"})
        self.assertEqual(sorted(operacie), sorted({o for o, _ in self.pripady()}))
        self.assertEqual(kody, set(self.pripady()))

    def test_kazdy_dokumentovany_kod_je_vyvolany_so_spravnym_typom_obsahu(self):
        for (operacia, kod), vyvolaj in self.pripady().items():
            with self.subTest(operacia=operacia, kod=kod):
                self.priprav()
                v = vyvolaj()
                self.assertEqual(v.status, kod, v.telo)
                if kod >= 400:
                    self.assertEqual(v.typ, PROBLEM)
                    self.assertEqual(v.telo["status"], kod)
                    self.assertIn("title", v.telo)
                else:
                    self.assertEqual(v.typ, JSON)
                self.uloziste_rezervacii._rezervacie.clear()   # čistý stav pre ďalší prípad

    def test_tvar_rezervacie_a_cas_rfc_3339_utc(self):
        self.rezervuj("R1", "101", 10, 12, host="Jana Novakova")
        v = self.check_in("R1")
        self.assertEqual(set(v.telo), POLIA_REZERVACIE)
        self.assertRegex(v.telo["zmeneneKedy"], CAS)
        self.assertEqual((v.telo["od"], v.telo["do"], v.telo["cisloIzby"]), (datum(10), datum(12), "101"))
        self.assertNotIn("Novakova", json.dumps(v.telo))

    def test_tvar_kalendara_a_detailu(self):
        self.rezervuj("R1", "101", 10, 12)
        k = self.kalendar(datum(9), datum(13)).telo
        self.assertEqual(set(k), {"od", "do", "izby"})
        self.assertEqual(set(k["izby"][0]), {"cisloIzby", "dni"})
        self.assertEqual([d["datum"] for d in k["izby"][0]["dni"]], [datum(i) for i in range(9, 14)])
        for d in k["izby"][0]["dni"]:
            self.assertEqual(set(d), POLIA_DNA)
        det = self.detail("101", datum(11)).telo
        self.assertEqual(set(det), {"cisloIzby", "datum", "rezervovana", "obsadena", "blokovana", "rezervacie"})
        self.assertEqual(set(det["rezervacie"][0]), {"idRezervacie", "od", "do", "stav"})

    def test_klient_nenastavuje_rolu_ani_cas(self):
        self.rezervuj("R1", "101", 10, 12)
        v = self.volaj("POST", f"{ZAKLAD_REZERVACII}/R1/zapisy-check-inu", RECEPCNY, {"zmenil": "ACT-Ina"})
        self.assertEqual((v.status, v.telo["zmenil"]), (201, RECEPCNY))

    def test_dovod_409(self):
        self.zaznamenaj("104", "VUdrzbe")
        self.rezervuj("A", "104", 10, 12)
        self.rezervuj("B", "105", 10, 12, "Ubytovana")
        self.assertEqual(self.check_in("A").telo["dovod"], "IzbaVUdrzbe")
        self.assertEqual(self.check_in("B").telo["dovod"], "NeplatnyPrechodRezervacie")

    # DEC-19: 401, 403, 404, 409 (neplatný prechod), potom stav izby (503, 409 IzbaVUdrzbe)
    def test_poradie_kontrol_pri_check_ine(self):
        self.rezervuj("R1", "101", 10, 12, "Ubytovana")
        self.uloziste_izieb.nedostupne = True
        self.assertEqual(self.check_in("R1", None).status, 401)
        self.assertEqual(self.check_in("R1", UDRZBA).status, 403)
        self.assertEqual(self.check_in("neexistuje").status, 404)
        self.assertEqual(self.check_in("R1").status, 409)   # už ubytovaná: 409 má prednosť pred 503
        self.rezervuj("R2", "102", 10, 12)
        self.assertEqual(self.check_in("R2").status, 503)

    def test_poradie_kontrol_pri_citani(self):
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_OBSADENOSTI}?od=zle", None).status, 401)
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_OBSADENOSTI}?od=zle", UDRZBA).status, 403)   # 403 pred 400
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_OBSADENOSTI}?od=zle", RECEPCNY).status, 400)
        self.assertEqual(self.volaj("GET", ZAKLAD_OBSADENOSTI, RECEPCNY).status, 400)   # chýbajú parametre
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_OBSADENOSTI}?od={datum(9)}", RECEPCNY).status, 400)

    def test_izba_sa_neoveruje_a_detail_nema_404(self):
        v = self.detail("neexistujuca-izba-999", datum(11))
        self.assertEqual((v.status, v.telo["rezervacie"]), (200, []))

    def test_prazdna_rola_je_401(self):
        self.assertEqual(self.kalendar(datum(9), datum(13), "   ").status, 401)

    def test_nepodporovana_metoda_a_cesta(self):
        self.assertEqual(self.volaj("POST", f"{ZAKLAD_OBSADENOSTI}?od={datum(9)}&do={datum(10)}", RECEPCNY).status, 405)
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_REZERVACII}/R1/zapisy-check-inu", RECEPCNY).status, 405)
        self.assertEqual(self.volaj("POST", f"{ZAKLAD_REZERVACII}/R1/ine", RECEPCNY).status, 404)
        self.assertEqual(self.volaj("GET", f"{ZAKLAD_OBSADENOSTI}/101/ine/{datum(11)}", RECEPCNY).status, 404)


if __name__ == "__main__":
    unittest.main()

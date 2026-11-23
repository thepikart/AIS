"""Acceptance testy: jeden test = jeden scenár SC-079..SC-099
(spec/stories/features/US-011.feature, US-012.feature). Dni sú dni decembra 2026."""
import json
import unittest

from podpora import RECEPCNY, UDRZBA, ProstredieTestCase, datum

PROBLEM = "application/problem+json"


def idcka(odpoved):
    return [r["idRezervacie"] for r in odpoved.telo["rezervacie"]]


class US011(ProstredieTestCase):
    def _ok(self, query, rola=RECEPCNY):
        v = self.vyhladaj(query, rola)
        self.assertEqual(v.status, 200, v.telo)
        return v

    def test_SC_079_vyhladanie_podla_identifikatora(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        self.rezervuj_hosta("R-200", "102", 10, 12, "Eva Kovacova")
        self.assertEqual(idcka(self._ok("idRezervacie=R-100")), ["R-100"])

    def test_SC_080_vyhladanie_podla_izby(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        self.rezervuj_hosta("R-101", "101", 14, 15, "Eva Kovacova")
        self.rezervuj_hosta("R-200", "102", 10, 12, "Peter Maly")
        self.assertEqual(idcka(self._ok("cisloIzby=101")), ["R-100", "R-101"])

    def test_SC_081_vyhladanie_podla_stavu(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak", "Rezervovana")
        self.rezervuj_hosta("R-200", "102", 10, 12, "Eva Kovacova", "Ubytovana")
        self.assertEqual(idcka(self._ok("stav=Ubytovana")), ["R-200"])

    def test_SC_082_vyhladanie_podla_obdobia_najde_prekryvajucu_sa_rezervaciu(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        self.rezervuj_hosta("R-300", "101", 20, 22, "Eva Kovacova")
        self.assertEqual(idcka(self._ok(f"od={datum(12)}&do={datum(15)}")), ["R-100"])

    def test_SC_083_vyhladanie_podla_casti_mena_bez_velkosti_pismen_a_diakritiky(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Ján Novák")
        self.rezervuj_hosta("R-200", "102", 10, 12, "Eva Kováčová")
        self.assertEqual(idcka(self._ok("menoHosta=novak")), ["R-100"])
        self.assertEqual(idcka(self._ok("menoHosta=KOVAC")), ["R-200"])
        self.assertEqual(idcka(self._ok("menoHosta=%C3%A1k")), ["R-100"])   # "ák" je zhodné s "ak" v "Novák"

    def test_SC_084_kombinacia_kriterii_plati_sucasne(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak", "Rezervovana")
        self.rezervuj_hosta("R-101", "101", 14, 15, "Eva Kovacova", "Ubytovana")
        self.rezervuj_hosta("R-200", "102", 10, 12, "Peter Maly", "Rezervovana")
        self.assertEqual(idcka(self._ok("cisloIzby=101&stav=Rezervovana")), ["R-100"])

    def test_SC_085_ziadna_zhoda_je_prazdny_vysledok_bez_chyby(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        v = self._ok("idRezervacie=R-999")
        self.assertEqual(v.telo, {"rezervacie": []})

    def test_SC_086_vyhladavanie_bez_kriteria_sa_zamietne(self):
        v = self.vyhladaj()
        self.assertEqual((v.status, v.typ), (400, PROBLEM))

    def test_SC_087_obdobie_so_zaciatkom_po_konci_sa_zamietne(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        v = self.vyhladaj(f"od={datum(14)}&do={datum(10)}")
        self.assertEqual((v.status, v.typ), (400, PROBLEM))

    def test_SC_088_rezervacia_koniaca_pred_zaciatkom_obdobia_sa_nenajde(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        self.assertEqual(self._ok(f"od={datum(13)}&do={datum(15)}").telo, {"rezervacie": []})

    def test_SC_089_odhlasena_rezervacia_je_vo_vysledku(self):
        self.rezervuj_hosta("R-400", "103", 10, 12, "Jan Novak", "Odhlasena")
        v = self._ok("cisloIzby=103")
        self.assertEqual([(r["idRezervacie"], r["stav"]) for r in v.telo["rezervacie"]], [("R-400", "Odhlasena")])

    def test_SC_090_vyhladanie_nemeni_rezervaciu(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        pred = vars(self.rezervacia("R-100")).copy()
        self._ok("idRezervacie=R-100")
        self.assertEqual(vars(self.rezervacia("R-100")), pred)
        self.assertEqual(self.rezervacia("R-100").stav, "Rezervovana")
        self.assertEqual(self.uloziste_profilov.meno("PROFIL-R-100"), "Jan Novak")


class US012(ProstredieTestCase):
    def test_SC_091_vysledok_obsahuje_urcene_udaje_rezervacie(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        v = self.vyhladaj("idRezervacie=R-100")
        self.assertEqual(v.status, 200, v.telo)
        self.assertEqual(v.telo["rezervacie"], [{
            "idRezervacie": "R-100", "cisloIzby": "101", "od": datum(10), "do": datum(12),
            "stav": "Rezervovana", "menoHosta": "Jan Novak"}])

    def test_SC_092_vysledok_neobsahuje_dalsie_udaje_hosta(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        v = self.vyhladaj("idRezervacie=R-100")
        polozka = v.telo["rezervacie"][0]
        self.assertEqual(polozka["menoHosta"], "Jan Novak")
        self.assertEqual(set(polozka), {"idRezervacie", "cisloIzby", "od", "do", "stav", "menoHosta"})
        self.assertNotIn("PROFIL-R-100", json.dumps(v.telo))   # referencia na profil sa neposkytuje
        self.assertNotIn("zmenil", polozka)

    def test_SC_093_vysledok_je_zoradeny_podla_od_a_potom_podla_idrezervacie(self):
        self.rezervuj_hosta("R-200", "101", 5, 6, "Jan Novak")
        self.rezervuj_hosta("R-100", "102", 10, 12, "Eva Kovacova")
        self.rezervuj_hosta("R-101", "103", 10, 11, "Peter Maly")
        v = self.vyhladaj(f"od={datum(1)}&do={datum(31)}")
        self.assertEqual(idcka(v), ["R-200", "R-100", "R-101"])


class OpravneniaADostupnost(ProstredieTestCase):
    def test_SC_094_pracovnik_udrzby_nemoze_vyhladavat(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        v = self.vyhladaj("idRezervacie=R-100", UDRZBA)
        self.assertEqual((v.status, v.typ), (403, PROBLEM))
        self.assertNotIn("Jan Novak", json.dumps(v.telo))

    def test_SC_095_neprihlaseny_pouzivatel_nemoze_vyhladavat(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        v = self.vyhladaj("idRezervacie=R-100", None)
        self.assertEqual((v.status, v.typ), (401, PROBLEM))

    def test_SC_096_nedostupna_sluzba_vyhladavania(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        self.uloziste_rezervacii.nedostupne = True
        v = self.vyhladaj("idRezervacie=R-100")
        self.assertEqual((v.status, v.typ), (503, PROBLEM))
        self.uloziste_rezervacii.nedostupne = False
        self.assertEqual(self.vyhladaj("idRezervacie=R-100").status, 200)   # ručné zopakovanie

    def test_SC_097_nova_rezervacia_je_viditelna_pri_najblizsom_vyhladani(self):
        self.assertEqual(self.vyhladaj("idRezervacie=R-500").telo, {"rezervacie": []})
        self.rezervuj_hosta("R-500", "101", 10, 12, "Jan Novak")
        self.assertEqual(idcka(self.vyhladaj("idRezervacie=R-500")), ["R-500"])

    def test_SC_099_rezervacia_bez_profilu_hosta_zlyha_ako_chyba_integrity(self):
        self.rezervuj("R-600", "101", 10, 12, host="PROFIL-NEEXISTUJE")
        v = self.vyhladaj("idRezervacie=R-600")
        self.assertEqual((v.status, v.typ), (503, PROBLEM))
        self.assertNotIn("menoHosta", json.dumps(v.telo))

    def test_SC_098_vyhladavanie_nezavisi_od_stavu_izieb(self):
        self.rezervuj_hosta("R-100", "101", 10, 12, "Jan Novak")
        self.uloziste_izieb.nedostupne = True
        v = self.vyhladaj("idRezervacie=R-100")
        self.assertEqual(v.status, 200, v.telo)
        self.assertEqual(idcka(v), ["R-100"])


if __name__ == "__main__":
    unittest.main()

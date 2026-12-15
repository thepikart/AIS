"""Acceptance testy: jeden test = jeden scenár SC-036..SC-078
(spec/stories/features/US-007.feature .. US-010.feature). Dni sú dni decembra 2026."""
import json
import re
import threading
import unittest

from podpora import RECEPCNY, UDRZBA, ProstredieTestCase, datum

CAS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")  # RFC 3339 UTC
PROBLEM = "application/problem+json"


def izba(kalendar, cislo):
    nalezene = [i for i in kalendar["izby"] if i["cisloIzby"] == cislo]
    return nalezene[0] if nalezene else None


def dni(kalendar, cislo, kluc):
    """Čísla dní (december 2026), v ktorých má izba príznak `kluc`."""
    return [int(d["datum"][-2:]) for d in izba(kalendar, cislo)["dni"] if d[kluc]]


class US007(ProstredieTestCase):
    def _kal(self, od=9, do=13, rola=RECEPCNY):
        v = self.kalendar(datum(od), datum(do), rola)
        self.assertEqual(v.status, 200, v.telo)
        return v.telo

    def test_SC_036_rezervovana_izba(self):
        self.rezervuj("R1", "101", 10, 12)
        self.assertEqual(dni(self._kal(9, 13), "101", "rezervovana"), [10, 11, 12])

    def test_SC_037_obsadena_izba(self):
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")
        self.assertEqual(dni(self._kal(10, 12), "102", "obsadena"), [10, 11, 12])

    def test_SC_038_odhlasena_rezervacia_nerezervuje_ani_neobsadzuje(self):
        self.rezervuj("R1", "103", 10, 12, "Odhlasena")
        k = self._kal(10, 12)
        self.assertEqual(dni(k, "103", "rezervovana"), [])   # izba sa zobrazí (DEC-17), bez príznaku
        self.assertEqual(dni(k, "103", "obsadena"), [])

    def test_SC_039_prekryvajuce_sa_rezervacie_su_viditelne_naraz(self):
        self.rezervuj("R1", "107", 10, 12, "Ubytovana")
        self.rezervuj("R2", "107", 12, 14, "Rezervovana")
        k = self._kal(10, 14)
        self.assertIn(12, dni(k, "107", "obsadena"))
        self.assertIn(12, dni(k, "107", "rezervovana"))

    def test_SC_040_izba_v_udrzbe_je_blokovana(self):
        self.assertEqual(self.zaznamenaj("104", "VUdrzbe").status, 201)
        self.assertEqual(dni(self._kal(9, 13), "104", "blokovana"), [9, 10, 11, 12, 13])   # DEC-17

    def test_SC_041_pripravena_izba_a_izba_bez_zaznamu_nie_su_blokovane(self):
        self.zaznamenaj("105", "VUdrzbe")
        self.zaznamenaj("105", "Pripravena")
        self.rezervuj("R1", "106", 10, 11)   # izba 106 nemá záznam stavu
        k = self._kal()
        self.assertEqual(dni(k, "105", "blokovana"), [])
        self.assertEqual(dni(k, "106", "blokovana"), [])

    def test_SC_042_kalendar_nezobrazuje_udaje_hosta(self):
        self.rezervuj("R1", "101", 10, 12, host="Jana Novakova")
        v = self.kalendar(datum(9), datum(13))
        self.assertNotIn("Novakova", json.dumps(v.telo))
        self.assertNotIn("host", json.dumps(v.telo).lower())

    def test_SC_043_zobrazene_izby_maju_rezervaciu_alebo_zaznam_stavu(self):
        self.rezervuj("R1", "101", 10, 12)
        self.rezervuj("R2", "200", 20, 22)   # mimo obdobia
        self.zaznamenaj("105", "VUdrzbe")
        self.assertEqual({i["cisloIzby"] for i in self._kal(9, 13)["izby"]}, {"101", "105"})

    def test_SC_044_obdobie_s_zaciatkom_po_konci_sa_zamietne(self):
        v = self.kalendar(datum(14), datum(10))
        self.assertEqual((v.status, v.typ), (400, PROBLEM))

    def test_SC_045_pracovnik_udrzby_nema_pristup_ku_kalendaru(self):
        self.assertEqual(self.kalendar(datum(9), datum(13), UDRZBA).status, 403)

    def test_SC_046_neprihlaseny_pouzivatel_nevidi_kalendar(self):
        self.assertEqual(self.kalendar(datum(9), datum(13), None).status, 401)

    def test_SC_047_nedostupny_stav_izby_pri_zobrazeni_kalendara(self):
        self.uloziste_izieb.nedostupne = True
        v = self.kalendar(datum(9), datum(13))
        self.assertEqual((v.status, v.typ), (503, PROBLEM))
        self.uloziste_izieb.nedostupne = False
        self.assertEqual(self.kalendar(datum(9), datum(13)).status, 200)   # akciu možno zopakovať ručne

    def test_SC_048_zmena_stavu_izby_je_viditelna_pri_najblizsom_citani(self):
        self.rezervuj("R1", "104", 10, 11)
        self.assertEqual(dni(self._kal(), "104", "blokovana"), [])
        self.zaznamenaj("104", "VUdrzbe")
        self.assertEqual(dni(self._kal(), "104", "blokovana"), [9, 10, 11, 12, 13])


class US008(ProstredieTestCase):
    def test_SC_049_detail_izby_a_dna_s_rezervaciou(self):
        self.rezervuj("R1", "101", 10, 12, host="Jana Novakova")
        v = self.detail("101", datum(11))
        self.assertEqual(v.status, 200, v.telo)
        self.assertEqual(v.telo["rezervacie"], [{"idRezervacie": "R1", "od": datum(10), "do": datum(12),
                                                  "stav": "Rezervovana"}])
        self.assertTrue(v.telo["rezervovana"])
        self.assertNotIn("Novakova", json.dumps(v.telo))

    def test_SC_050_detail_dna_s_dvoma_rezervaciami(self):
        self.rezervuj("R1", "107", 10, 12, "Ubytovana")
        self.rezervuj("R2", "107", 12, 14)
        v = self.detail("107", datum(12))
        self.assertEqual({r["idRezervacie"]: r["stav"] for r in v.telo["rezervacie"]},
                         {"R1": "Ubytovana", "R2": "Rezervovana"})
        self.assertTrue(v.telo["obsadena"] and v.telo["rezervovana"])

    def test_SC_051_detail_dna_bez_rezervacie(self):
        self.rezervuj("R1", "101", 10, 12)
        v = self.detail("101", datum(20))
        self.assertEqual(v.status, 200)
        self.assertEqual(v.telo["rezervacie"], [])
        self.assertFalse(v.telo["rezervovana"] or v.telo["obsadena"])

    def test_SC_070_neprihlaseny_pouzivatel_nevidi_detail(self):
        self.assertEqual(self.detail("101", datum(11), None).status, 401)

    def test_SC_071_pracovnik_udrzby_nema_pristup_k_detailu(self):
        self.assertEqual(self.detail("101", datum(11), UDRZBA).status, 403)

    def test_SC_072_detail_s_neplatnym_dnom_sa_zamietne(self):
        for den in ("nie-datum", "2026-13-40", "2026-12-1"):
            with self.subTest(den=den):
                v = self.detail("101", den)
                self.assertEqual((v.status, v.typ), (400, PROBLEM))

    def test_SC_073_nedostupny_stav_izby_pri_zobrazeni_detailu(self):
        self.uloziste_izieb.nedostupne = True
        v = self.detail("101", datum(11))
        self.assertEqual((v.status, v.typ), (503, PROBLEM))


class US009(ProstredieTestCase):
    def test_SC_052_zapis_check_inu(self):
        self.rezervuj("R1", "101", 10, 12)
        v = self.check_in("R1")
        self.assertEqual((v.status, v.telo["stav"]), (201, "Ubytovana"))
        self.assertEqual(self.rezervacia("R1").stav, "Ubytovana")
        self.assertEqual(dni(self.kalendar(datum(10), datum(12)).telo, "101", "obsadena"), [10, 11, 12])

    def test_SC_053_check_in_nezmeni_stav_izby(self):
        self.zaznamenaj("101", "VUdrzbe")
        self.zaznamenaj("101", "Pripravena")
        pred = self.stav_izby("101")
        self.rezervuj("R1", "101", 10, 12)
        self.assertEqual(self.check_in("R1").status, 201)
        self.assertEqual(self.stav_izby("101"), {**pred, "obsadena": True})   # záznam sa nemení

    def test_SC_054_check_in_do_izby_v_udrzbe_sa_zamietne(self):
        self.zaznamenaj("104", "VUdrzbe")
        self.rezervuj("R1", "104", 10, 12)
        v = self.check_in("R1")
        self.assertEqual((v.status, v.typ, v.telo["dovod"]), (409, PROBLEM, "IzbaVUdrzbe"))
        self.assertIn("údržb", v.telo["detail"])
        self.assertEqual(self.rezervacia("R1").stav, "Rezervovana")

    def test_SC_055_opakovany_check_in_sa_zamietne(self):
        self.rezervuj("R1", "101", 10, 12, "Ubytovana")
        v = self.check_in("R1")
        self.assertEqual((v.status, v.telo["dovod"]), (409, "NeplatnyPrechodRezervacie"))
        self.assertEqual(self.rezervacia("R1").stav, "Ubytovana")

    def test_SC_056_check_in_neznamej_rezervacie_sa_zamietne(self):
        v = self.check_in("neexistuje")
        self.assertEqual((v.status, v.typ), (404, PROBLEM))

    def test_SC_057_check_in_odhlasenej_rezervacie_sa_zamietne(self):
        self.rezervuj("R1", "101", 10, 12, "Odhlasena")
        self.assertEqual(self.check_in("R1").status, 409)
        self.assertEqual(self.rezervacia("R1").stav, "Odhlasena")

    def test_SC_058_check_in_zaznamena_rolu_a_cas(self):
        self.rezervuj("R1", "101", 10, 12)
        v = self.check_in("R1")
        self.assertEqual(v.telo["zmenil"], RECEPCNY)
        self.assertRegex(v.telo["zmeneneKedy"], CAS)
        self.assertEqual(self.rezervacia("R1").zmenil, RECEPCNY)

    def test_SC_059_pracovnik_udrzby_nemoze_zapisat_check_in(self):
        self.rezervuj("R1", "101", 10, 12)
        self.assertEqual(self.check_in("R1", UDRZBA).status, 403)
        self.assertEqual(self.rezervacia("R1").stav, "Rezervovana")

    def test_SC_060_nedostupny_stav_izby_pri_check_ine(self):
        self.rezervuj("R1", "101", 10, 12)
        self.uloziste_izieb.nedostupne = True
        v = self.check_in("R1")
        self.assertEqual((v.status, v.typ), (503, PROBLEM))
        self.assertEqual(self.rezervacia("R1").stav, "Rezervovana")
        self.uloziste_izieb.nedostupne = False
        self.assertEqual(self.check_in("R1").status, 201)   # akciu možno zopakovať ručne

    def test_SC_061_subezny_check_in_tej_istej_rezervacie(self):
        self.rezervuj("R1", "101", 10, 12)
        vysledky, bariera = [], threading.Barrier(8)

        def volaj():
            bariera.wait()
            vysledky.append(self.check_in("R1").status)

        vlakna = [threading.Thread(target=volaj) for _ in range(8)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(30)
        self.assertEqual(sorted(vysledky), [201] + [409] * 7)
        self.assertEqual(self.rezervacia("R1").stav, "Ubytovana")

    def test_SC_062_check_in_je_mozny_v_lubovolny_den_voci_obdobiu_rezervacie(self):
        self.rezervuj("R1", "101", 10, 12)   # zápis prebieha dnes, nie v dňoch 10. až 12.
        self.assertEqual(self.check_in("R1").status, 201)

    def test_SC_074_neprihlaseny_pouzivatel_nemoze_zapisat_check_in(self):
        self.rezervuj("R1", "101", 10, 12)
        self.assertEqual(self.check_in("R1", None).status, 401)
        self.assertEqual(self.rezervacia("R1").stav, "Rezervovana")


class US010(ProstredieTestCase):
    def test_SC_063_zapis_check_outu(self):
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")
        v = self.check_out("R1")
        self.assertEqual((v.status, v.telo["stav"]), (201, "Odhlasena"))
        self.assertEqual(dni(self.kalendar(datum(10), datum(12)).telo, "102", "obsadena"), [])

    def test_SC_064_check_out_nezmeni_stav_izby_a_nekontroluje_ho(self):
        self.zaznamenaj("102", "VUdrzbe")
        pred = self.stav_izby("102")
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")
        self.assertEqual(self.check_out("R1").status, 201)
        self.assertEqual(self.stav_izby("102"), pred)

    def test_SC_065_check_out_rezervacie_ktora_nie_je_ubytovana_sa_zamietne(self):
        self.rezervuj("R1", "102", 10, 12)
        v = self.check_out("R1")
        self.assertEqual((v.status, v.telo["dovod"]), (409, "NeplatnyPrechodRezervacie"))
        self.assertEqual(self.rezervacia("R1").stav, "Rezervovana")

    def test_SC_066_opakovany_check_out_sa_zamietne(self):
        self.rezervuj("R1", "102", 10, 12, "Odhlasena")
        self.assertEqual(self.check_out("R1").status, 409)
        self.assertEqual(self.rezervacia("R1").stav, "Odhlasena")

    def test_SC_067_check_out_neznamej_rezervacie_sa_zamietne(self):
        self.assertEqual(self.check_out("neexistuje").status, 404)

    def test_SC_068_check_out_sa_nevykona_ak_su_stavy_izieb_nedostupne(self):
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")
        self.uloziste_izieb.nedostupne = True
        v = self.check_out("R1")
        self.assertEqual((v.status, v.typ), (503, PROBLEM))
        self.assertEqual(self.rezervacia("R1").stav, "Ubytovana")

    def test_SC_069_check_out_je_mozny_v_lubovolny_den_voci_obdobiu_rezervacie(self):
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")   # zápis prebieha dnes, nie v dňoch 10. až 12.
        self.assertEqual(self.check_out("R1").status, 201)

    def test_SC_075_pracovnik_udrzby_nemoze_zapisat_check_out(self):
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")
        self.assertEqual(self.check_out("R1", UDRZBA).status, 403)
        self.assertEqual(self.rezervacia("R1").stav, "Ubytovana")

    def test_SC_076_neprihlaseny_pouzivatel_nemoze_zapisat_check_out(self):
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")
        self.assertEqual(self.check_out("R1", None).status, 401)
        self.assertEqual(self.rezervacia("R1").stav, "Ubytovana")

    def test_SC_077_nedostupna_sluzba_rezervacii_pri_check_oute(self):
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")
        self.uloziste_rezervacii.nedostupne = True
        v = self.check_out("R1")
        self.assertEqual((v.status, v.typ), (503, PROBLEM))
        self.uloziste_rezervacii.nedostupne = False
        self.assertEqual(self.rezervacia("R1").stav, "Ubytovana")
        self.assertEqual(self.check_out("R1").status, 201)   # akciu možno zopakovať ručne

    def test_SC_078_check_out_zaznamena_rolu_a_cas(self):
        self.rezervuj("R1", "102", 10, 12, "Ubytovana")
        v = self.check_out("R1")
        self.assertEqual(v.telo["zmenil"], RECEPCNY)
        self.assertRegex(v.telo["zmeneneKedy"], CAS)


if __name__ == "__main__":
    unittest.main()

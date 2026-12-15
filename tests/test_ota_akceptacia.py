"""Akceptačné testy US-021 až US-023 (SC-180 až SC-213), R-RESTAPIRozhranie."""
import socket
import threading
import unittest
from datetime import date, datetime, timezone

from podpora import KLUC, KLUC_2, MANAZER, OtaTestCase, RECEPCNY, ZAKLAD_CENNIKOV
from integracna_brana.rest_api import CAS_POZIADAVKY, OtaRozhranie, vytvor_server
from hotelova_aplikacia.vnutorne_volania import StavIzbyOdUdrzby
from recepcia_a_rezervacie.prijem_objednavok import PrijemObjednavokSluzba


class OdoslanieRezervacieTest(OtaTestCase):
    def prijata(self, **udaje):
        v = self.odosli(self.objednavka(**udaje))
        self.assertEqual(v.status, 201, v.telo)
        return v.telo

    def zamietnuta(self, v, status):
        pocet = len(self.rezervacie())
        self.assertEqual(v.status, status, v.telo)
        self.assertEqual(v.typ, "application/problem+json")
        self.assertEqual(len(self.rezervacie()), pocet)

    def existujuca(self, od, do, stav="Rezervovana", izba="101"):
        self.uloziste_profilov.pridat("H0", "Iný Hosť")
        self.uloziste_rezervacii.pridat(self._rezervacia(izba, od, do, stav))

    @staticmethod
    def _rezervacia(izba, od, do, stav):
        from recepcia_a_rezervacie.domena import Rezervacia
        return Rezervacia("R0", izba, date(2027, 6, od), date(2027, 6, do), "H0", stav)

    def test_sc_180_objednavka_vytvori_rezervaciu(self):
        telo = self.prijata()
        self.assertEqual(telo["stav"], "Rezervovana")
        najdene = self.vyhladaj("menoHosta=Nov%C3%A1k").telo["rezervacie"]
        self.assertEqual([r["idRezervacie"] for r in najdene], [telo["idRezervacie"]])

    def test_sc_181_povod_a_odpoved_bez_osobnych_udajov(self):
        telo = self.prijata()
        r = self.rezervacia(telo["idRezervacie"])
        self.assertEqual((r.kanal, r.cislo_objednavky, r.prijata_kedy), ("kanal-1", "A-1", self.teraz))
        self.assertIsNone(r.zmenil)
        self.assertNotIn("Novák", str(telo))

    def test_sc_182_bez_platneho_kluca(self):
        for kluc in (None, "cudzi-retazec"):
            with self.subTest(kluc=kluc):
                self.zamietnuta(self.odosli(kluc=kluc), 401)

    def test_sc_183_neuplna_alebo_neplatna_objednavka(self):
        chyby = [{p: None} for p in ("cisloObjednavky", "izba", "typIzby", "od", "do", "menoHosta")]
        chyby += [{"od": "2027-06-12", "do": "2027-06-10"}, {"od": "2020-01-01", "do": "2020-01-02"},
                  {"cisloObjednavky": "x" * 101}, {"typIzby": "x" * 101}, {"menoHosta": "x" * 201},
                  {"izba": "x" * 11}]
        for zmena in chyby:
            telo = {k: v for k, v in {**self.objednavka(), **zmena}.items() if v is not None}
            with self.subTest(zmena=zmena):
                self.zamietnuta(self.odosli(telo), 400)

    def test_sc_184_jednodnova_rezervacia(self):
        self.assertEqual(self.prijata(od="2027-06-10", do="2027-06-10")["stav"], "Rezervovana")

    def test_sc_185_prekrytie(self):
        for stav in ("Rezervovana", "Ubytovana"):
            with self.subTest(stav=stav):
                self.existujuca(10, 12, stav)
                v = self.odosli(self.objednavka(od="2027-06-12", do="2027-06-14"))
                self.zamietnuta(v, 409)
                self.assertEqual(v.telo["dovod"], "PrekrytieRezervacie")

    def test_sc_186_nadvazujuce_obdobie(self):
        self.existujuca(10, 12)
        self.prijata(od="2027-06-13", do="2027-06-14")

    def test_sc_187_odhlasena_neblokuje(self):
        self.existujuca(10, 12, "Odhlasena")
        self.prijata()

    def test_sc_188_izba_v_udrzbe_objednavku_neprijme(self):
        self.assertEqual(self.zaznamenaj("104", "VUdrzbe").status, 201)
        v = self.odosli(self.objednavka(izba="104"))
        self.zamietnuta(v, 409)
        self.assertEqual(v.telo["dovod"], "IzbaVUdrzbe")

    def test_sc_189_subezne_objednavky(self):
        vysledky = []
        vlakna = [threading.Thread(target=lambda k=k: vysledky.append(self.odosli(self.objednavka(), kluc=k).status))
                  for k in (KLUC, KLUC_2)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(10)
        self.assertEqual(sorted(vysledky), [201, 409])
        self.assertEqual(len(self.rezervacie()), 1)

    def test_sc_190_kluc_pred_udajmi(self):
        self.zamietnuta(self.odosli({"izba": "101"}, kluc="zly"), 401)

    def test_sc_191_udaje_pred_prekrytim(self):
        self.existujuca(10, 12)
        telo = self.objednavka()
        del telo["menoHosta"]
        self.zamietnuta(self.odosli(telo), 400)

    def test_sc_204_kluc_sa_neposkytuje(self):
        for v in (self.odosli(), self.odosli(), self.odosli({}), self.odosli(kluc="zly"), self.ceny()):
            self.assertNotIn("testovaci-kluc", str(v.telo))

    def test_sc_205_prihlaseny_pracovnik_bez_kluca(self):
        self.zamietnuta(self.odosli(kluc=None, rola=RECEPCNY), 401)

    def test_sc_206_odpoved_iba_identifikator_a_stav(self):
        self.assertEqual(set(self.prijata()), {"idRezervacie", "stav"})

    def test_sc_207_medzery_izbu_nerozlisuju(self):
        self.existujuca(10, 12)
        self.zamietnuta(self.odosli(self.objednavka(izba=" 101 ", od="2027-06-11", do="2027-06-13")), 409)

    def test_sc_208_udaj_iba_z_medzier(self):
        for pole in ("cisloObjednavky", "izba", "typIzby", "menoHosta"):
            with self.subTest(pole=pole):
                self.zamietnuta(self.odosli({**self.objednavka(), pole: "   "}), 400)

    def test_sc_211_kazda_rezervacia_ma_vlastny_profil(self):
        prva = self.rezervacia(self.prijata()["idRezervacie"])
        druha = self.rezervacia(self.prijata(cislo="A-2", izba="102")["idRezervacie"])
        self.assertNotEqual(prva.host, druha.host)
        self.assertEqual(self.uloziste_profilov.meno(prva.host), "Ján Novák")

    def test_sc_212_den_prijatia_v_utc(self):
        self.teraz = datetime(2027, 6, 10, 23, 30, tzinfo=timezone.utc)
        self.prijata(od="2027-06-10")

    def test_sc_213_zaciatok_pred_dnom_prijatia(self):
        self.teraz = datetime(2027, 6, 10, 0, 30, tzinfo=timezone.utc)
        self.zamietnuta(self.odosli(self.objednavka(od="2027-06-09")), 400)


class LimityTest(OtaTestCase):
    def otvor(self, hlavicky, port=None):
        """Pošle iba hlavičky (telo nedokončí) a vráti otvorené spojenie."""
        s = socket.create_connection(("127.0.0.1", port or self.port_ota), timeout=8)
        self.addCleanup(s.close)
        s.sendall(("POST /externe-objednavky HTTP/1.1\r\nHost: x\r\n" + hlavicky + "\r\n").encode())
        return s

    def test_sc_214_pobyt_90_dni(self):
        v = self.odosli(self.objednavka(od="2027-01-01", do="2027-03-31"))
        self.assertEqual(v.status, 201, v.telo)

    def test_sc_215_pobyt_dlhsi_ako_90_dni(self):
        v = self.odosli(self.objednavka(od="2027-01-01", do="2027-04-01"))
        self.assertEqual((v.status, len(self.rezervacie())), (400, 0))

    def test_sc_216_privelka_objednavka(self):
        v = self.odosli(surove=b" " * (16 * 1024 + 1))
        self.assertEqual((v.status, len(self.rezervacie())), (400, 0))

    def test_sc_217_bez_kluca_sa_telo_necaka(self):
        s = self.otvor("Content-Length: 1000000000\r\n")
        self.assertIn(b" 401 ", s.recv(4096))

    def test_sc_218_nedokoncena_poziadavka(self):
        ota = OtaRozhranie({KLUC: "kanal-1"}, PrijemObjednavokSluzba(self.uloziste_rezervacii,
                                                                  self.uloziste_profilov,
                                                                  StavIzbyOdUdrzby(self.stav_izieb)),
                           self.sprava_cennikov)
        port = self._spusti(ota, lambda r: vytvor_server(r, cas_poziadavky=0.5))
        s = self.otvor(f"X-API-Key: {KLUC}\r\nContent-Length: 500\r\n", port)
        try:
            odpoved = s.recv(4096)
        except ConnectionError:
            odpoved = b""
        self.assertNotIn(b" 201 ", odpoved)
        self.assertEqual(len(self.rezervacie()), 0)
        self.assertEqual(CAS_POZIADAVKY, 10)


class OpakovaneDorucenieTest(OtaTestCase):
    def setUp(self):
        super().setUp()
        self.prve = self.odosli()
        self.assertEqual(self.prve.status, 201, self.prve.telo)

    def znova(self, kluc=KLUC, **udaje):
        return self.odosli(self.objednavka(**udaje), kluc=kluc)

    def ta_ista(self, v):
        self.assertEqual((v.status, v.telo), (200, self.prve.telo))
        self.assertEqual(len(self.rezervacie()), 1)

    def konflikt(self, v):
        self.assertEqual((v.status, v.telo["dovod"]), (409, "RozdielnyObsahObjednavky"))
        self.assertEqual(len(self.rezervacie()), 1)

    def test_sc_192_rovnaka_objednavka(self):
        self.ta_ista(self.znova())

    def test_sc_193_rovnake_cislo_iny_obsah(self):
        self.konflikt(self.znova(do="2027-06-13"))
        self.assertEqual(self.rezervacia(self.prve.telo["idRezervacie"]).do.isoformat(), "2027-06-12")

    def test_sc_194_rovnake_cislo_od_ineho_kanala(self):
        v = self.znova(kluc=KLUC_2, izba="102")
        self.assertEqual(v.status, 201, v.telo)
        self.assertNotEqual(v.telo["idRezervacie"], self.prve.telo["idRezervacie"])

    def test_sc_195_opakovanie_po_zaciatku_pobytu(self):
        self.teraz = datetime(2027, 7, 1, tzinfo=timezone.utc)
        self.ta_ista(self.znova())

    def test_sc_209_typ_izby_bez_ohladu_na_velkost_pismen(self):
        self.ta_ista(self.znova(typ="dvojlôžková"))

    def test_sc_210_meno_presne(self):
        self.konflikt(self.znova(meno="ján novák"))


class NedostupnostTest(OtaTestCase):
    def test_sc_196_nedostupna_sluzba(self):
        self.uloziste_rezervacii.nedostupne = True
        self.assertEqual(self.odosli().status, 503)
        self.assertEqual(len(self.rezervacie()), 0)
        self.assertEqual(self.uloziste_profilov._profily, {})

    def test_sc_197_zopakovanie_po_vypadku(self):
        self.uloziste_rezervacii.nedostupne = True
        self.assertEqual(self.odosli().status, 503)
        self.uloziste_rezervacii.nedostupne = False
        self.assertEqual(self.odosli().status, 201)
        self.assertEqual(len(self.rezervacie()), 1)


class AktivneCennikyTest(OtaTestCase):
    def cennik_leto(self, aktivny=True, **udaje):
        return self.novy_cennik(aktivny=aktivny, **udaje)

    def test_sc_198_kanal_cita_aktivne_cenniky(self):
        self.cennik_leto()
        v = self.ceny()
        self.assertEqual(v.status, 200, v.telo)
        self.assertEqual(v.telo, {"cenniky": [{"nazov": "Leto", "od": "2026-06-01", "do": "2026-08-31",
                                               "polozky": [{"typIzby": "dvojlôžková", "cenaZaNoc": 80}]}]})

    def test_sc_199_koncept_sa_neposkytuje(self):
        self.cennik_leto()
        self.cennik_leto(aktivny=False, nazov="Zima", od="2026-12-01", do="2026-12-31")
        self.assertEqual([c["nazov"] for c in self.ceny().telo["cenniky"]], ["Leto"])

    def test_sc_200_ziadny_aktivny_cennik(self):
        self.cennik_leto(aktivny=False)
        v = self.ceny()
        self.assertEqual((v.status, v.telo), (200, {"cenniky": []}))

    def test_sc_201_citanie_nic_nemeni(self):
        id_cennika = self.cennik_leto()
        pred = self.cennik(id_cennika).telo
        self.ceny()
        self.assertEqual(self.cennik(id_cennika).telo, pred)

    def test_sc_202_bez_platneho_kluca(self):
        self.cennik_leto()
        for kluc in (None, "cudzi-retazec"):
            with self.subTest(kluc=kluc):
                v = self.ceny(kluc=kluc)
                self.assertEqual(v.status, 401)
                self.assertNotIn("cenniky", v.telo)
        self.assertEqual(self.volaj("GET", ZAKLAD_CENNIKOV, MANAZER).status, 200)

    def test_sc_203_nedostupne_cenniky(self):
        self.uloziste_cennikov.nedostupne = True
        self.assertEqual(self.ceny().status, 503)


if __name__ == "__main__":
    unittest.main()

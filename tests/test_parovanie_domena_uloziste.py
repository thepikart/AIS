"""Hraničné prípady párovania: BR-045..053 a voľby contractu N3..N9."""
import threading
import unittest
from datetime import datetime, timezone
from decimal import Decimal

from podpora import RECEPCNY, UCTOVNIK, ParovanieTestCase

from fakturacia_a_uctovnictvo.parovanie import MIMO_ROZSAHU, NEPLATNA, BankovaTransakcia, posud
from fakturacia_a_uctovnictvo.porty import PlatbaZBanky

KEDY = datetime(2026, 12, 13, tzinfo=timezone.utc)


def vysledok(**zmeny):
    pole = {"id_transakcie": "TX", "datum": "2026-12-01", "suma": 265, "mena": "EUR",
            "variabilny_symbol": None, "platitel": None, **zmeny}
    return posud(PlatbaZBanky(**pole), "rola", KEDY)


class PosudenieTest(unittest.TestCase):
    def test_hranice_platnosti(self):
        for zmeny in ({"id_transakcie": "a" * 100}, {"suma": 0.01}, {"suma": Decimal("1000000000.00")},
                      {"variabilny_symbol": "1" * 10}, {"platitel": "a" * 200}):
            with self.subTest(zmeny=zmeny):
                self.assertIsInstance(vysledok(**zmeny), BankovaTransakcia)

    def test_neplatne(self):
        for zmeny in ({"id_transakcie": "  "}, {"id_transakcie": "a" * 101}, {"id_transakcie": 5},
                      {"datum": "2026-02-30"}, {"datum": "20261201"}, {"datum": 20261201},
                      {"suma": None}, {"suma": "265"}, {"suma": True}, {"suma": float("nan")},
                      {"suma": float("inf")}, {"suma": 10 ** 30}, {"mena": None}, {"mena": ""}, {"mena": 978},
                      {"variabilny_symbol": 20260001}, {"platitel": 5}):
            with self.subTest(zmeny=zmeny):
                self.assertEqual(vysledok(**zmeny), NEPLATNA)

    def test_mimo_rozsahu_ma_prednost_pred_platnostou(self):   # N3
        for zmeny in ({"suma": 0}, {"suma": -1, "datum": None}, {"mena": "CZK", "id_transakcie": None}):
            with self.subTest(zmeny=zmeny):
                self.assertEqual(vysledok(**zmeny), MIMO_ROZSAHU)

    def test_prazdny_volitelny_udaj_je_chybajuci(self):        # N4
        t = vysledok(variabilny_symbol="", platitel="")
        self.assertEqual((t.variabilny_symbol, t.platitel), (None, None))


class UlozenieAPoradieTest(ParovanieTestCase):
    def test_duplicita_v_jednom_nacitani(self):
        self.platba("A", suma=1, vs=None)
        self.platba("A", suma=2, vs=None)
        self.assertEqual(self.nacitane(), (1, 0, 1))
        self.assertEqual(self.transakcia("A").telo["suma"], 1)

    def test_necitatelna_odpoved_banky_neulozi_nic(self):      # N9
        self.platba(vs=None)
        self.banka.platby.append({"idTransakcie": "X"})
        self.assertEqual(self.nacitaj_banku().status, 503)
        self.assertEqual(self.transakcie().telo["transakcie"], [])

    def test_nedostupna_fakturacia_neulozi_nic(self):
        self.platba(vs=None)
        self.uloziste_faktur.nedostupne = True
        self.assertEqual(self.nacitaj_banku().status, 503)
        self.assertEqual(self.uloziste_transakcii.zoznam(), [])

    def test_telo_tam_kde_nema_byt(self):                      # N7
        self.assertEqual(self.nacitaj_banku(surove=b"{}").status, 400)
        self.assertEqual(self.zrus(surove=b"{}").status, 400)
        self.assertEqual(self.nacitaj_banku(RECEPCNY, surove=b"{}").status, 403)

    def test_neplatny_vstup_parovania_pred_existenciou(self):
        for telo in ({}, {"cisloFaktury": " "}, {"cisloFaktury": 1}, {"cisloFaktury": "x", "navyse": 1}, []):
            with self.subTest(telo=telo):
                self.assertEqual(self.sparuj("NEZNAMA", telo=telo).status, 400)
        self.assertEqual(self.sparuj("NEZNAMA", surove=b"{zle").status, 400)

    def test_poradie_dovodov_409(self):                        # N5
        self.faktura_265()
        self.platba("A")
        self.platba("B", suma=1, vs=None)
        self.nacitane()
        self.assertEqual(self.sparuj("A").telo["dovod"], "TransakciaUzSparovana")
        self.assertEqual(self.sparuj("B").telo["dovod"], "FakturaUzSparovana")

    def test_identifikator_s_lomkou_a_medzerou(self):          # N8
        self.platba("A/1 č", vs=None)
        self.nacitane()
        v = self.transakcia("A%2F1%20%C4%8D")
        self.assertEqual((v.status, v.telo["idTransakcie"]), (200, "A/1 č"))

    def test_cas_poslednej_zmeny(self):
        self.faktura_265()
        self.platba(vs=None)
        self.nacitane()
        self.teraz = datetime(2026, 12, 14, 8, 0, tzinfo=timezone.utc)
        self.assertEqual(self.sparuj().telo["zmeneneKedy"], "2026-12-14T08:00:00.000Z")

    def test_subezne_nacitanie_ulozi_a_sparuje_raz(self):
        self.faktura_265()
        self.platba()
        bariera, vysledky = threading.Barrier(2), []

        def pokus():
            bariera.wait()
            vysledky.append(self.nacitane())

        vlakna = [threading.Thread(target=pokus) for _ in range(2)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(10)
        self.assertEqual(sorted(vysledky), [(0, 0, 1), (1, 1, 0)])

    def test_nepodporovana_metoda_a_neznama_cesta(self):
        self.assertEqual(self.volaj("DELETE", "/bankove-transakcie/A", UCTOVNIK).status, 405)
        self.assertEqual(self.volaj("GET", "/bankove-transakcie/A/ine", UCTOVNIK).status, 404)


if __name__ == "__main__":
    unittest.main()

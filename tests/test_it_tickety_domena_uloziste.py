"""Hraničné prípady: poradie chýb, neplatné vstupy, súbežná kontrola a nedostupné úložisko."""
import threading
import unittest

from podpora_monitoring import APLIKACIA, BRANA, INZINIER, RECEPCNY, MonitoringTestCase

from monitorovaci_system.uloziste import UlozisteNedostupne


class HranicnePripadyTest(MonitoringTestCase):
    def test_poradie_chyb(self):      # N5
        id_ticketu = self.zaloz().telo["idTicketu"]
        self.vyries(id_ticketu)
        self.assertEqual(self.vyries(id_ticketu, rola=None, surove=b"{}").status, 401)
        self.assertEqual(self.vyries(id_ticketu, rola=RECEPCNY, surove=b"{}").status, 403)
        self.assertEqual(self.vyries("neexistuje", surove=b"{}").status, 400)

    def test_neplatne_vstupy_zalozenia(self):
        for surove in (b"", b"nie json", b"[]", b'{"ciel": "Banka", "popis": "x"}',
                       b'{"ciel": "IntegracnaBrana", "popis": 1}',
                       b'{"ciel": "IntegracnaBrana", "popis": "x", "stav": "Vyrieseny"}'):
            with self.subTest(surove=surove):
                self.assertEqual(self.zaloz(surove=surove).status, 400)
        self.assertEqual(self.tickety(), [])

    def test_popis_so_surrogate_nic_neulozi(self):      # VERIFY F-1, QR-027
        for popis in (rb"\ud800", rb"text \udfff"):
            with self.subTest(popis=popis):
                v = self.zaloz(surove=b'{"ciel": "IntegracnaBrana", "popis": "' + popis + b'"}')
                self.assertEqual(v.status, 400)
        self.assertEqual(self.zobraz().status, 200)
        self.assertEqual(self.tickety(), [])

    def test_popis_s_parom_surrogate_je_platny(self):
        v = self.zaloz(surove=rb'{"ciel": "IntegracnaBrana", "popis": "\ud83d\ude00"}')
        self.assertEqual((v.status, v.telo["popis"]), (201, "\U0001F600"))

    def test_telo_po_castiach(self):
        telo = b'{"ciel": "IntegracnaBrana", "popis": "x"}'
        self.assertEqual(self.volaj("POST", "/it-tickety", INZINIER, surove=iter([telo[:10], telo[10:]])).status, 201)

    def test_nepodporovana_metoda(self):
        self.assertEqual(self.volaj("DELETE", "/it-tickety").status, 405)

    def test_oba_ciele_nedostupne(self):
        self.assertEqual([t.ciel for t in self.kontrola(APLIKACIA, BRANA)], [APLIKACIA, BRANA])

    def test_subezne_kontroly_nevytvoria_dva_tickety(self):      # BR-068
        self.neodpoveda = {BRANA}
        start = threading.Barrier(8)

        def skontroluj():
            start.wait(5)
            self.monitorovanie.skontrolovat_dostupnost()

        vlakna = [threading.Thread(target=skontroluj) for _ in range(8)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(10)
        self.assertEqual(len(self.tickety()), 1)

    def test_kontrola_pri_nedostupnom_ulozisti_nic_neulozi(self):      # QR-027
        self.uloziste.nedostupne = True
        with self.assertRaises(UlozisteNedostupne):
            self.kontrola(APLIKACIA, BRANA)
        self.uloziste.nedostupne = False
        self.assertEqual(self.tickety(), [])


if __name__ == "__main__":
    unittest.main()

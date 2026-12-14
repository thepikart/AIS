"""Akceptačné testy SC-232..246 (US-026, US-027)."""
import threading
import unittest

from podpora_monitoring import APLIKACIA, BRANA, INZINIER, RECEPCNY, MonitoringTestCase


class ZistenieVypadkuTest(MonitoringTestCase):
    def test_sc232_nedostupny_ciel_vytvori_ticket(self):
        self.kontrola(BRANA)
        [t] = self.tickety()
        self.assertEqual((t["ciel"], t["stav"], t["zdroj"], t["vytvorene"]["kto"]),
                         (BRANA, "Otvoreny", "automaticky", "monitoring"))
        self.assertTrue(t["popis"].strip())

    def test_sc233_dostupny_ciel_nevytvori_ticket(self):
        self.assertEqual(self.kontrola(), [])
        self.assertEqual(self.tickety(), [])

    def test_sc234_pokracujuci_vypadok_nevytvori_dalsi_ticket(self):
        self.kontrola(APLIKACIA)
        self.assertEqual(self.kontrola(APLIKACIA), [])
        self.assertEqual(len(self.tickety()), 1)

    def test_sc235_novy_vypadok_po_vyrieseni(self):
        [prvy] = self.kontrola(BRANA)
        self.vyries(prvy.id_ticketu)
        [druhy] = self.kontrola(BRANA)
        self.assertNotEqual(prvy.id_ticketu, druhy.id_ticketu)
        self.assertEqual([t["stav"] for t in self.tickety()], ["Vyrieseny", "Otvoreny"])

    def test_sc236_obnovenie_ticket_neuzavrie(self):
        self.kontrola(BRANA)
        self.kontrola()
        self.assertEqual([t["stav"] for t in self.tickety()], ["Otvoreny"])

    def test_sc237_rucny_ticket_nebrani_automatickemu(self):
        self.zaloz(APLIKACIA)
        self.assertEqual(len(self.kontrola(APLIKACIA)), 1)
        self.assertEqual([t["zdroj"] for t in self.tickety()], ["rucne", "automaticky"])


class PracaSTicketmiTest(MonitoringTestCase):
    def test_sc238_rucne_zalozenie(self):
        v = self.zaloz(APLIKACIA, "Pomalá odozva")
        self.assertEqual(v.status, 201)
        self.assertEqual(v.telo["stav"], "Otvoreny")
        self.assertEqual(v.telo["vytvorene"], {"kto": INZINIER, "kedy": "2026-12-14T12:00:00.000Z"})
        self.assertIsNone(v.telo["vyriesene"])

    def test_sc239_ticket_bez_popisu_nevznikne(self):
        self.assertEqual(self.zaloz(popis="   ").status, 400)
        self.assertEqual(self.zaloz(surove=b'{"ciel": "HotelovaAplikacia"}').status, 400)
        self.assertEqual(self.tickety(), [])

    def test_sc240_zobrazenie(self):
        self.kontrola(BRANA)
        self.zaloz(APLIKACIA, "Pomalá odozva")
        v = self.zobraz()
        self.assertEqual(v.status, 200)
        self.assertEqual([(t["ciel"], t["stav"]) for t in v.telo], [(BRANA, "Otvoreny"), (APLIKACIA, "Otvoreny")])
        self.assertTrue(all(t["popis"] for t in v.telo))

    def test_sc241_vyriesenie(self):
        v = self.vyries(self.zaloz().telo["idTicketu"])
        self.assertEqual(v.status, 201)
        self.assertEqual(v.telo["stav"], "Vyrieseny")
        self.assertEqual(v.telo["vyriesene"], {"kto": INZINIER, "kedy": "2026-12-14T12:00:00.000Z"})

    def test_sc242_opakovane_vyriesenie_sa_zamietne(self):
        id_ticketu = self.zaloz().telo["idTicketu"]
        prve = self.vyries(id_ticketu).telo["vyriesene"]
        self.teraz = self.teraz.replace(hour=13)
        self.assertEqual(self.vyries(id_ticketu).status, 409)
        self.assertEqual(self.tickety()[0]["vyriesene"], prve)

    def test_sc243_subezne_vyriesenie(self):
        id_ticketu = self.zaloz().telo["idTicketu"]
        start, kody = threading.Barrier(2), []

        def vyries():
            start.wait(5)
            kody.append(self.vyries(id_ticketu).status)

        vlakna = [threading.Thread(target=vyries) for _ in range(2)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(10)
        self.assertEqual(sorted(kody), [201, 409])

    def test_sc244_neprihlaseny(self):
        self.zaloz()
        v = self.zobraz(rola=None)
        self.assertEqual(v.status, 401)
        self.assertNotIn("Pomalá", str(v.telo))

    def test_sc245_ina_rola_nemoze_riesit(self):
        id_ticketu = self.zaloz().telo["idTicketu"]
        self.assertEqual(self.vyries(id_ticketu, rola=RECEPCNY).status, 403)
        self.assertEqual(self.tickety()[0]["stav"], "Otvoreny")

    def test_sc246_nedostupna_sluzba(self):
        id_ticketu = self.zaloz().telo["idTicketu"]
        self.uloziste.nedostupne = True
        self.assertEqual(self.vyries(id_ticketu).status, 503)
        self.uloziste.nedostupne = False
        self.assertEqual(self.tickety()[0]["stav"], "Otvoreny")


if __name__ == "__main__":
    unittest.main()

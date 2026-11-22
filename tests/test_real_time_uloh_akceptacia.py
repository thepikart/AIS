"""Acceptance testy: jeden test = jeden scenár
(spec/stories/features/US-005.feature, US-006.feature; R-RealTimeAktualizaciaUloh, QR-005).

Real-time = zmena servisného ticketu je viditeľná pri najbližšom čítaní (DEC-2); bez push a bez eventov.
"""
import unittest

from podpora import RECEPCNY, UDRZBA, ZAKLAD, ProstredieTestCase


class US005(ProstredieTestCase):
    def test_SC_033_recepcny_vidi_zmenu_stavu_pri_najblizsom_zobrazeni(self):
        t = self.vytvor("101", "Netesní kohútik")
        self.assertEqual(self.zmen(t["idTicketu"], "Prijata").status, 201)  # pracovník údržby prevzal ticket
        v = self.volaj("GET", f"{ZAKLAD}/{t['idTicketu']}", RECEPCNY)
        self.assertEqual(v.status, 200)
        self.assertEqual(v.telo["stav"], "Prijata")


class US006(ProstredieTestCase):
    def test_SC_034_pracovnik_udrzby_vidi_novy_ticket_pri_najblizsom_zobrazeni(self):
        self.assertEqual(self.volaj("GET", ZAKLAD, UDRZBA).telo, [])
        t = self.vytvor("205", "Pokazená klíma")  # recepčný zaeviduje požiadavku
        v = self.volaj("GET", ZAKLAD, UDRZBA)
        self.assertEqual(v.status, 200)
        self.assertEqual([(x["idTicketu"], x["stav"]) for x in v.telo], [(t["idTicketu"], "Nahlasena")])

    def test_SC_035_pracovnik_udrzby_vidi_zmenu_stavu_pri_najblizsom_zobrazeni(self):
        t = self.vytvor("101", "Netesní kohútik")
        self.assertEqual(self.zmen(t["idTicketu"], "Prijata").status, 201)  # pracovník údržby prevzal ticket
        v = self.volaj("GET", f"{ZAKLAD}/{t['idTicketu']}", UDRZBA)
        self.assertEqual(v.status, 200)
        self.assertEqual(v.telo["stav"], "Prijata")


if __name__ == "__main__":
    unittest.main()

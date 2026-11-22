"""Unit testy domény: lifecycle (LC-DO-UdrzbovaPoziadavka), BR-003, BR-004."""
import unittest
from datetime import datetime, timezone

import podpora  # noqa: F401  (nastaví cestu k src)
from udrzba_a_servis.domena import (NeplatnyPrechod, ROLA_PRACOVNIK_UDRZBY, ROLA_RECEPCNY, STAVY, ServisnyTicket)

T = datetime(2026, 1, 1, tzinfo=timezone.utc)


def novy():
    return ServisnyTicket.vytvor("101", "Porucha", ROLA_RECEPCNY, T)


class DomenaTest(unittest.TestCase):
    def test_novy_ticket_je_nahlasena_a_vznik_je_v_historii(self):
        t = novy()
        self.assertEqual(t.stav, "Nahlasena")
        self.assertEqual([(z.do_stavu, z.kym) for z in t.historia_stavov], [("Nahlasena", ROLA_RECEPCNY)])

    def test_povolene_prechody_v_poradi(self):
        t = novy()
        for stav in ("Prijata", "Vykonavana", "Vyriesena"):
            t.zmen_stav(stav, ROLA_PRACOVNIK_UDRZBY, T)
            self.assertEqual(t.stav, stav)
        self.assertEqual([z.do_stavu for z in t.historia_stavov],
                         ["Nahlasena", "Prijata", "Vykonavana", "Vyriesena"])

    def test_kazdy_nepovoleny_prechod_je_zamietnuty_a_nic_nezmeni(self):
        povolene = {("Nahlasena", "Prijata"), ("Prijata", "Vykonavana"), ("Vykonavana", "Vyriesena")}
        postup = ["Nahlasena", "Prijata", "Vykonavana", "Vyriesena"]
        for i, z in enumerate(postup):
            for do in STAVY:
                if (z, do) in povolene:
                    continue
                with self.subTest(z=z, do=do):
                    t = novy()
                    for stav in postup[1:i + 1]:
                        t.zmen_stav(stav, ROLA_PRACOVNIK_UDRZBY, T)
                    pred = (t.stav, t.historia_stavov)
                    with self.assertRaises(NeplatnyPrechod):
                        t.zmen_stav(do, ROLA_PRACOVNIK_UDRZBY, T)
                    self.assertEqual((t.stav, t.historia_stavov), pred)

    def test_historia_sa_neda_upravit_zvonka(self):  # BR-003
        t = novy()
        self.assertIsInstance(t.historia_stavov, tuple)
        with self.assertRaises(AttributeError):
            t.historia_stavov[0].kym = "x"
        with self.assertRaises(AttributeError):
            t.historia_stavov = ()

    def test_jedinecnost_sa_nevynucuje(self):  # BR-004
        a, b = novy(), novy()
        self.assertNotEqual(a.id_ticketu, b.id_ticketu)


if __name__ == "__main__":
    unittest.main()

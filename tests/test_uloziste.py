"""Test atomicity zmeny v úložisku (BR-005)."""
import threading
import time
import unittest
from datetime import datetime, timezone

import podpora  # noqa: F401  (nastaví cestu k src)
from udrzba_a_servis.domena import NeplatnyPrechod, ROLA_RECEPCNY, ServisnyTicket
from udrzba_a_servis.uloziste import PametoveUloziste

T = datetime(2026, 1, 1, tzinfo=timezone.utc)


class UlozisteTest(unittest.TestCase):
    def test_zmena_stavu_je_atomicka(self):
        uloziste = PametoveUloziste()
        ticket = ServisnyTicket.vytvor("101", "Porucha", ROLA_RECEPCNY, T)
        uloziste.pridat(ticket)
        vysledky = []

        def zmena(t):
            povolene = t.stav == "Nahlasena"
            time.sleep(0.2)  # druhý pokus by medzitým videl starý stav, ak by zmena nebola atomická
            if not povolene:
                raise NeplatnyPrechod("zamietnuté")
            t.stav = "Prijata"

        def pokus():
            try:
                uloziste.upravit(ticket.id_ticketu, zmena)
                vysledky.append("ok")
            except NeplatnyPrechod:
                vysledky.append("zamietnute")

        vlakna = [threading.Thread(target=pokus) for _ in range(2)]
        for v in vlakna:
            v.start()
        for v in vlakna:
            v.join(15)
        self.assertEqual(sorted(vysledky), ["ok", "zamietnute"])
        self.assertEqual(uloziste.najst(ticket.id_ticketu).stav, "Prijata")


if __name__ == "__main__":
    unittest.main()

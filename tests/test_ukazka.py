"""Ukážkové spustenie (ADR-013): seeder pokrýva akcie všetkých obrazoviek a kontrola dostupnosti funguje."""
import threading
import unittest

import podpora  # noqa: F401
from monitorovaci_system.sluzby import ItTicketySluzba, MonitorovanieSluzba
from monitorovaci_system.uloziste import PametoveUlozisteItTicketov
from ukazka.aplikacia import zostavit
from ukazka.monitorovanie import CIELE, odpoveda
from ukazka.seeder import MANAZER, RECEPCNY, UCTOVNIK, naplnit, ukazkovy_it_ticket
from hotelova_aplikacia.recepcne_rozhranie import vytvor_server

DEVOPS = "ROLE-DevOpsCloudInzinier"


class SeederTest(unittest.TestCase):
    def setUp(self):
        self.a = zostavit({"kluc": "kanal"})
        naplnit(self.a)

    def test_kazda_obrazovka_ma_udaje(self):   # SC-D1
        self.assertEqual({t.stav for t in self.a.servisne.zoznam(RECEPCNY)},
                         {"Nahlasena", "Prijata", "Vykonavana", "Vyriesena"})
        self.assertEqual({s.stav for s in self.a.stav_izieb.zoznam(RECEPCNY)}, {"Pripravena", "VUdrzbe", "NaUpratanie"})
        self.assertEqual({c.stav for c in self.a.cenniky.zoznam(MANAZER)}, {"Aktivny", "Koncept"})
        self.assertEqual(len(self.a.fakturacia.zoznam(UCTOVNIK)), 3)
        self.assertEqual({t.stav for t in self.a.parovanie.zoznam(UCTOVNIK)}, {"Sparovana", "Nesparovana"})

    def test_akcie_su_vykonatelne(self):
        kalendar = self.a.recepcne
        for cesta in ("/rezervacie/REZ-1001/zapisy-check-inu", "/rezervacie/REZ-1002/zapisy-check-outu"):
            self.assertEqual(kalendar.spracuj("POST", cesta, RECEPCNY, b"").status, 201, cesta)
        self.assertEqual(self.a.fakturacia.vystavit(UCTOVNIK, {"idRezervacie": "REZ-0904"}).cislo_faktury[-4:], "0004")
        self.assertEqual(self.a.parovanie.nacitat(UCTOVNIK, b""), (1, 1, 2))


class MonitoringTest(unittest.TestCase):
    def test_vypadok_vytvori_ticket_pre_kazdy_ciel(self):   # SC-D5
        uloziste = PametoveUlozisteItTicketov()
        tickety = ItTicketySluzba(uloziste)
        ukazkovy_it_ticket(tickety)
        server = vytvor_server(zostavit({"kluc": "kanal"}).recepcne)
        vlakno = threading.Thread(target=server.serve_forever, daemon=True)
        vlakno.start()
        adresa = ("127.0.0.1", server.server_address[1])
        self.assertTrue(odpoveda(adresa))           # aj 404 je odpoveď (BR-067)
        server.shutdown()
        server.server_close()
        self.assertFalse(odpoveda(adresa))

        monitoring = MonitorovanieSluzba(uloziste, lambda ciel: odpoveda(adresa))
        self.assertEqual({t.ciel for t in monitoring.skontrolovat_dostupnost()}, set(CIELE))
        self.assertEqual(monitoring.skontrolovat_dostupnost(), [])      # BR-068
        self.assertEqual(len(tickety.zobrazit(DEVOPS)), 3)


if __name__ == "__main__":
    unittest.main()

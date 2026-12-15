"""Kontrola component boundaries pre AC-RecepciaARezervacie (R-InteraktivnyKalendarObsadenosti).

AC-RecepciaARezervacie nezávisí priamo od AC-UdrzbaAServis ani AC-HotelovaAplikacia (stav izby číta cez port,
adaptér INT-006 je v AC-HotelovaAplikacia, ADR-006); AC-UdrzbaAServis nezávisí od AC-RecepciaARezervacie.
Adaptér používa iba aplikačné API AC-UdrzbaAServis (import na úrovni 0, nie relatívny).
"""
import unittest

import podpora  # noqa: F401
from test_hranice import importy


class HraniceKalendarTest(unittest.TestCase):
    def test_recepcia_nezavisi_od_udrzby_ani_hotelovej_aplikacie(self):
        for subor, modul, uroven in importy("recepcia_a_rezervacie"):
            with self.subTest(subor=subor, modul=modul):
                self.assertNotIn(modul, {"udrzba_a_servis", "hotelova_aplikacia"})

    def test_udrzba_nezavisi_od_recepcie(self):
        for subor, modul, uroven in importy("udrzba_a_servis"):
            with self.subTest(subor=subor, modul=modul):
                self.assertNotEqual(modul, "recepcia_a_rezervacie")

    def test_adapter_int_006_cita_iba_cez_aplikacne_api_udrzby(self):
        for subor, modul, uroven in importy("hotelova_aplikacia"):
            if modul in {"udrzba_a_servis", "recepcia_a_rezervacie"}:
                with self.subTest(subor=subor, modul=modul):
                    self.assertEqual(uroven, 0)

    def test_stav_izby_sa_nezapisuje(self):
        # DO-StavIzby zapisuje iba AC-UdrzbaAServis (ADR-005, ADR-014); adaptér volá jeho službu (INT-022),
        # nie všeobecný zápis stavu.
        with open(podpora.os.path.join(podpora.os.path.dirname(podpora.os.path.abspath(__file__)), "..", "src",
                                       "hotelova_aplikacia", "vnutorne_volania.py"), encoding="utf-8") as f:
            zdroj = f.read()
        self.assertNotIn(".zaznamenat(", zdroj)


if __name__ == "__main__":
    unittest.main()

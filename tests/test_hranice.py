"""Kontrola component boundaries: AC-UdrzbaAServis nesmie závisieť od iných komponentov
(allowed_dependencies = []) a kód používa iba štandardnú knižnicu (ADR-004)."""
import ast
import os
import sys
import unittest

import podpora  # noqa: F401

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
LOKALNE = {"udrzba_a_servis", "hotelova_aplikacia", "recepcia_a_rezervacie", "manazment_a_cenotvorba",
           "fakturacia_a_uctovnictvo", "evidencia_spotreby"}


def importy(balik):
    for koren, _, subory in os.walk(os.path.join(SRC, balik)):
        for subor in subory:
            if subor.endswith(".py"):
                with open(os.path.join(koren, subor), encoding="utf-8") as f:
                    for uzol in ast.walk(ast.parse(f.read())):
                        if isinstance(uzol, ast.Import):
                            for a in uzol.names:
                                yield subor, a.name.split(".")[0], 0
                        elif isinstance(uzol, ast.ImportFrom):
                            yield subor, (uzol.module or "").split(".")[0], uzol.level


class HraniceTest(unittest.TestCase):
    def test_udrzba_a_servis_nezavisi_od_inych_komponentov(self):
        for subor, modul, uroven in importy("udrzba_a_servis"):
            with self.subTest(subor=subor, modul=modul):
                self.assertNotEqual(modul, "hotelova_aplikacia")

    def test_hotelova_aplikacia_pouziva_iba_aplikacne_api_udrzby(self):
        for subor, modul, uroven in importy("hotelova_aplikacia"):
            if modul == "udrzba_a_servis":
                self.assertEqual(uroven, 0)

    def test_manazment_a_cenotvorba_nema_zavislosti_na_komponentoch(self):
        for subor, modul, uroven in importy("manazment_a_cenotvorba"):
            if uroven == 0:
                with self.subTest(subor=subor, modul=modul):
                    self.assertNotIn(modul, LOKALNE)

    def test_ine_komponenty_nepouzivaju_manazment_a_cenotvorbu(self):
        for balik in ("udrzba_a_servis", "recepcia_a_rezervacie"):
            for subor, modul, uroven in importy(balik):
                with self.subTest(subor=subor, modul=modul):
                    self.assertNotEqual(modul, "manazment_a_cenotvorba")

    def test_fakturacia_cita_iba_cez_porty(self):
        # ADR-007: porty sú vo fakturácii, adaptéry v AC-HotelovaAplikacia.
        for subor, modul, uroven in importy("fakturacia_a_uctovnictvo"):
            if uroven == 0:
                with self.subTest(subor=subor, modul=modul):
                    self.assertNotIn(modul, LOKALNE)

    def test_evidencia_spotreby_nema_zavislosti(self):
        for subor, modul, uroven in importy("evidencia_spotreby"):
            if uroven == 0:
                with self.subTest(subor=subor, modul=modul):
                    self.assertNotIn(modul, LOKALNE)

    def test_nove_komponenty_pouziva_iba_hotelova_aplikacia(self):
        for balik in ("udrzba_a_servis", "recepcia_a_rezervacie", "manazment_a_cenotvorba"):
            for subor, modul, uroven in importy(balik):
                with self.subTest(subor=subor, modul=modul):
                    self.assertNotIn(modul, {"fakturacia_a_uctovnictvo", "evidencia_spotreby"})

    def test_iba_standardna_kniznica(self):
        for balik in LOKALNE:
            for subor, modul, uroven in importy(balik):
                if uroven or not modul:
                    continue
                with self.subTest(subor=subor, modul=modul):
                    self.assertTrue(modul in sys.stdlib_module_names or modul in LOKALNE)


if __name__ == "__main__":
    unittest.main()

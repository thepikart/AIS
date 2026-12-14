"""Kontrola component boundaries: AC-UdrzbaAServis nesmie závisieť od iných komponentov
(allowed_dependencies = []) a kód používa iba štandardnú knižnicu (ADR-004)."""
import ast
import os
import sys
import unittest

import podpora  # noqa: F401

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
LOKALNE = {"udrzba_a_servis", "hotelova_aplikacia", "recepcia_a_rezervacie", "manazment_a_cenotvorba",
           "fakturacia_a_uctovnictvo", "evidencia_spotreby",
           "integracna_brana", "monitorovaci_system"}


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

    def test_brana_zavisi_iba_od_portu_fakturacie(self):
        # ADR-009: brána implementuje port; od fakturácie neberie nič iné.
        # ADR-010: REST API pre OTA navyše volá recepciu a cenotvorbu; nič ďalšie.
        with open(os.path.join(SRC, "integracna_brana", "bankove_vypisy.py"), encoding="utf-8") as f:
            lokalne = [u.module for u in ast.walk(ast.parse(f.read()))
                       if isinstance(u, ast.ImportFrom) and u.module.split(".")[0] in LOKALNE]
        self.assertEqual(lokalne, ["fakturacia_a_uctovnictvo.porty"])
        for subor, modul, uroven in importy("integracna_brana"):
            if uroven == 0 and modul in LOKALNE:
                povolene = {"bankove_vypisy.py": {"fakturacia_a_uctovnictvo"},
                            "rest_api.py": {"recepcia_a_rezervacie", "manazment_a_cenotvorba"},
                            "e_faktury.py": {"fakturacia_a_uctovnictvo"}}
                self.assertIn(modul, povolene.get(subor, set()), subor)

    def test_branu_nepouziva_ziadny_komponent(self):
        for balik in LOKALNE - {"integracna_brana"}:
            for subor, modul, uroven in importy(balik):
                with self.subTest(balik=balik, subor=subor, modul=modul):
                    self.assertNotEqual(modul, "integracna_brana")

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

    def test_monitoring_je_oddeleny_od_komponentov(self):
        # DEC-3, DEC-4: zastupuje SSW-MonitorovaciSystem, nie je Application Component.
        for balik in LOKALNE:
            for subor, modul, uroven in importy(balik):
                if uroven == 0 and modul in LOKALNE:
                    with self.subTest(balik=balik, subor=subor, modul=modul):
                        if balik == "monitorovaci_system":
                            self.assertEqual(modul, balik)
                        else:
                            self.assertNotEqual(modul, "monitorovaci_system")

    def test_iba_standardna_kniznica(self):
        for balik in LOKALNE:
            for subor, modul, uroven in importy(balik):
                if uroven or not modul:
                    continue
                with self.subTest(subor=subor, modul=modul):
                    self.assertTrue(modul in sys.stdlib_module_names or modul in LOKALNE)


if __name__ == "__main__":
    unittest.main()

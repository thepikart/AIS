"""Úložisko DO-UctovnyDoklad: in-memory implementácia (ADR-004). Faktúry sa nemenia ani nemažú (BR-038)."""
import threading
from datetime import timezone

from .domena import FAKTURA_EXISTUJE, FakturaNenajdena, Konflikt


class UlozisteFakturNedostupne(Exception):
    pass


def _existuje():
    return Konflikt(FAKTURA_EXISTUJE, "Pre rezerváciu už existuje faktúra.")


class PametoveUlozisteFaktur:
    def __init__(self):
        self._faktury = {}
        self._poradia = {}
        self._zamok = threading.Lock()

    def over_ze_neexistuje(self, id_rezervacie):
        with self._zamok:
            if any(f.id_rezervacie == id_rezervacie for f in self._faktury.values()):
                raise _existuje()

    def vystavit(self, id_rezervacie, hodiny, zostav):
        """Atomicky: jedna faktúra na rezerváciu (BR-034) a ročný rad bez medzier (BR-040).

        Číslo sa spotrebuje iba po úspešnom uložení; zostav(cislo, kedy) vráti faktúru.
        """
        with self._zamok:
            if any(f.id_rezervacie == id_rezervacie for f in self._faktury.values()):
                raise _existuje()
            kedy = hodiny()
            rok = kedy.astimezone(timezone.utc).year
            poradie = self._poradia.get(rok, 0) + 1
            faktura = zostav(f"{rok:04d}-{poradie:04d}", kedy)
            self._faktury[faktura.cislo_faktury] = faktura
            self._poradia[rok] = poradie
            return faktura

    def najst(self, cislo_faktury):
        with self._zamok:
            if cislo_faktury not in self._faktury:
                raise FakturaNenajdena("Faktúra neexistuje.")
            return self._faktury[cislo_faktury]

    def zoznam(self):
        with self._zamok:
            return list(self._faktury.values())

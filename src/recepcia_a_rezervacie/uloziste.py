"""Port úložiska DO-ZaznamRezervacie a jeho in-memory implementácia (ADR-004).

PostgreSQL adaptér je mimo rozsahu; dáta sa po reštarte stratia.
`pridat` slúži iba na vloženie rezervácií, ktoré vznikli mimo tohto komponentu (DEC-9).
"""
import copy
import threading
from abc import ABC, abstractmethod
from typing import Callable, Optional

from .domena import Rezervacia


class UlozisteRezervaciiNedostupne(Exception):
    """Úložisko rezervácií je dočasne nedostupné (QR-001, QR-006)."""


class UlozisteRezervacii(ABC):
    @abstractmethod
    def pridat(self, rezervacia: Rezervacia) -> None: ...

    @abstractmethod
    def najst(self, id_rezervacie: str) -> Optional[Rezervacia]: ...

    @abstractmethod
    def zoznam(self) -> list: ...

    @abstractmethod
    def upravit(self, id_rezervacie: str, zmena: Callable[[Rezervacia], None]) -> Optional[Rezervacia]:
        """Atomicky aplikuje zmenu (BR-018); vráti None, ak rezervácia neexistuje; výnimka zmeny nič nezmení."""


class PametoveUlozisteRezervacii(UlozisteRezervacii):
    def __init__(self):
        self._rezervacie = {}
        self._zamok = threading.Lock()

    def pridat(self, rezervacia):
        with self._zamok:
            self._rezervacie[rezervacia.id_rezervacie] = copy.deepcopy(rezervacia)

    def najst(self, id_rezervacie):
        with self._zamok:
            r = self._rezervacie.get(id_rezervacie)
            return copy.deepcopy(r) if r is not None else None

    def zoznam(self):
        with self._zamok:
            return [copy.deepcopy(r) for r in self._rezervacie.values()]

    def upravit(self, id_rezervacie, zmena):
        with self._zamok:
            r = self._rezervacie.get(id_rezervacie)
            if r is None:
                return None
            zmena(r)
            return copy.deepcopy(r)


class UlozisteProfilovHosta(ABC):
    """Port DO-ProfilHosta (vlastní AC-RecepciaARezervacie, DEC-11). Pre vyhľadávanie sa číta iba meno hosťa."""

    @abstractmethod
    def pridat(self, id_hosta: str, meno: str) -> None: ...

    @abstractmethod
    def meno(self, id_hosta: str) -> Optional[str]: ...


class PametoveUlozisteProfilovHosta(UlozisteProfilovHosta):
    """Profily hostí vznikajú mimo tohto Requirementu (DEC-3); `pridat` slúži iba na vloženie existujúcich údajov."""

    def __init__(self):
        self._profily = {}
        self._zamok = threading.Lock()

    def pridat(self, id_hosta, meno):
        with self._zamok:
            self._profily[id_hosta] = meno

    def meno(self, id_hosta):
        with self._zamok:
            return self._profily.get(id_hosta)

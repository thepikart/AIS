"""Port úložiska DO-ZaznamRezervacie a jeho in-memory implementácia (ADR-004).

PostgreSQL adaptér je mimo rozsahu; dáta sa po reštarte stratia.
`pridat` vkladá existujúce rezervácie; rezervácie z objednávok OTA vznikajú cez `prijat`.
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
    def prijat(self, rozhodni: Callable[[list], Rezervacia]) -> Rezervacia:
        """Atomicky: rozhodni(vsetky) vráti existujúcu alebo novú rezerváciu; nová sa uloží (BR-056, BR-057).
        Výnimka nič neuloží."""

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

    def prijat(self, rozhodni):
        with self._zamok:
            r = rozhodni(list(self._rezervacie.values()))
            self._rezervacie.setdefault(r.id_rezervacie, copy.deepcopy(r))
            return copy.deepcopy(r)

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
    """`pridat` vkladá existujúce profily aj nový profil z objednávky OTA (R-RESTAPIRozhranie DEC-22)."""

    def __init__(self):
        self._profily = {}
        self._zamok = threading.Lock()

    def pridat(self, id_hosta, meno):
        with self._zamok:
            self._profily[id_hosta] = meno

    def meno(self, id_hosta):
        with self._zamok:
            return self._profily.get(id_hosta)

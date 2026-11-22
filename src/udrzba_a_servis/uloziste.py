"""Port úložiska servisných ticketov a jeho in-memory implementácia (ADR-004).

PostgreSQL adaptér je mimo rozsahu; dáta sa po reštarte stratia.
"""
import copy
import threading
from abc import ABC, abstractmethod
from typing import Callable, Optional

from .domena import ServisnyTicket, StavIzby


class UlozisteNedostupne(Exception):
    """Úložisko je dočasne nedostupné (QR-001)."""


class UlozisteTicketov(ABC):
    @abstractmethod
    def pridat(self, ticket: ServisnyTicket) -> None: ...

    @abstractmethod
    def najst(self, id_ticketu: str) -> Optional[ServisnyTicket]: ...

    @abstractmethod
    def zoznam(self) -> list: ...

    @abstractmethod
    def upravit(self, id_ticketu: str, zmena: Callable[[ServisnyTicket], None]) -> Optional[ServisnyTicket]:
        """Atomicky aplikuje zmenu (BR-005); vráti None, ak ticket neexistuje."""


class PametoveUloziste(UlozisteTicketov):
    def __init__(self):
        self._tickety = {}
        self._zamok = threading.Lock()

    def pridat(self, ticket):
        with self._zamok:
            self._tickety[ticket.id_ticketu] = copy.deepcopy(ticket)

    def najst(self, id_ticketu):
        with self._zamok:
            ticket = self._tickety.get(id_ticketu)
            return copy.deepcopy(ticket) if ticket is not None else None

    def zoznam(self):
        with self._zamok:
            return [copy.deepcopy(t) for t in self._tickety.values()]

    def upravit(self, id_ticketu, zmena):
        with self._zamok:
            ticket = self._tickety.get(id_ticketu)
            if ticket is None:
                return None
            zmena(ticket)
            return copy.deepcopy(ticket)


class UlozisteStavovIzieb(ABC):
    """Port úložiska DO-StavIzby; uchováva sa iba posledný stav izby (BR-010)."""

    @abstractmethod
    def najst(self, cislo: str) -> Optional[StavIzby]: ...

    @abstractmethod
    def zoznam(self) -> list: ...

    @abstractmethod
    def zaznamenat(self, cislo: str, zmena: Callable[[Optional[StavIzby]], StavIzby]) -> StavIzby:
        """Atomicky vypočíta a uloží nový stav z aktuálneho (BR-011); výnimka zmeny nič nezmení."""


class PametoveUlozisteStavovIzieb(UlozisteStavovIzieb):
    def __init__(self):
        self._izby = {}
        self._zamok = threading.Lock()

    def najst(self, cislo):
        with self._zamok:
            return self._izby.get(cislo)

    def zoznam(self):
        with self._zamok:
            return list(self._izby.values())

    def zaznamenat(self, cislo, zmena):
        with self._zamok:
            novy = zmena(self._izby.get(cislo))
            self._izby[cislo] = novy
            return novy

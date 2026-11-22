"""Port úložiska servisných ticketov a jeho in-memory implementácia (ADR-004).

PostgreSQL adaptér je mimo rozsahu; dáta sa po reštarte stratia.
"""
import copy
import threading
from abc import ABC, abstractmethod
from typing import Callable, Optional

from .domena import ServisnyTicket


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

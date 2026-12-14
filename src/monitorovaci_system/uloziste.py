"""Port úložiska IT ticketov a jeho in-memory implementácia (DEC-8); po reštarte sa tickety stratia."""
import threading
from abc import ABC, abstractmethod
from dataclasses import replace

from .domena import AUTOMATICKY, OTVORENY, ItTicket, TicketNenajdeny, TicketUzVyrieseny, Zaznam


class UlozisteNedostupne(Exception):
    """Úložisko je dočasne nedostupné; nič sa neuložilo (QR-027)."""


class UlozisteItTicketov(ABC):
    @abstractmethod
    def pridat(self, ticket: ItTicket) -> None: ...

    @abstractmethod
    def pridat_automaticke(self, tickety: list) -> list:
        """Atomicky uloží tie, pre ktorých cieľ nie je otvorený automatický ticket (BR-068); vráti ich."""

    @abstractmethod
    def zoznam(self) -> list: ...

    @abstractmethod
    def vyriesit(self, id_ticketu: str, zaznam: Zaznam) -> ItTicket:
        """Atomický prechod Otvoreny -> Vyrieseny; uspeje iba prvý (BR-070, BR-073)."""


class PametoveUlozisteItTicketov(UlozisteItTicketov):
    def __init__(self):
        self._tickety = {}
        self._zamok = threading.Lock()

    def pridat(self, ticket):
        with self._zamok:
            self._tickety[ticket.id_ticketu] = ticket

    def pridat_automaticke(self, tickety):
        with self._zamok:
            otvorene = {t.ciel for t in self._tickety.values() if t.zdroj == AUTOMATICKY and t.stav == OTVORENY}
            nove = [t for t in tickety if t.ciel not in otvorene]
            self._tickety.update((t.id_ticketu, t) for t in nove)
            return nove

    def zoznam(self):
        with self._zamok:
            return list(self._tickety.values())

    def vyriesit(self, id_ticketu, zaznam):
        with self._zamok:
            ticket = self._tickety.get(id_ticketu)
            if ticket is None:
                raise TicketNenajdeny("IT ticket neexistuje.")
            if ticket.stav != OTVORENY:
                raise TicketUzVyrieseny("IT ticket už je vyriešený.")
            self._tickety[id_ticketu] = replace(ticket, vyriesene=zaznam)
            return self._tickety[id_ticketu]

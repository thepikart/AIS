"""DO-ITTicket a jeho lifecycle LC-DO-ITTicket."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

CIELE = ("HotelovaAplikacia", "IntegracnaBrana")   # BR-067
ROLA_INZINIER = "ROLE-DevOpsCloudInzinier"
MONITORING = "monitoring"                          # BR-071: kto pri automatickom vzniku
AUTOMATICKY, RUCNE = "automaticky", "rucne"
OTVORENY, VYRIESENY = "Otvoreny", "Vyrieseny"


class NeopravnenyPristup(Exception):
    pass


class NeplatnyVstup(Exception):
    pass


class TicketNenajdeny(Exception):
    pass


class TicketUzVyrieseny(Exception):
    pass


@dataclass(frozen=True)
class Zaznam:
    kto: str
    kedy: datetime


@dataclass(frozen=True)
class ItTicket:
    id_ticketu: str
    ciel: str
    popis: str
    zdroj: str
    vytvorene: Zaznam
    vyriesene: Optional[Zaznam] = None

    @property
    def stav(self):
        return OTVORENY if self.vyriesene is None else VYRIESENY

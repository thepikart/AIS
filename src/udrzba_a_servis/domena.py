"""DO-UdrzbovaPoziadavka a jeho lifecycle (LC-DO-UdrzbovaPoziadavka).

Rules: BR-003 (historia_stavov sa iba pridáva), BR-004 (jedinečnosť sa nevynucuje).
"""
import uuid
from dataclasses import dataclass
from datetime import datetime

ROLA_RECEPCNY = "ACT-Recepcny"
ROLA_PRACOVNIK_UDRZBY = "ACT-PracovnikUdrzby"

NAHLASENA = "Nahlasena"
PRIJATA = "Prijata"
VYKONAVANA = "Vykonavana"
VYRIESENA = "Vyriesena"
STAVY = (NAHLASENA, PRIJATA, VYKONAVANA, VYRIESENA)

# Jediné povolené prechody; zrušenie ani opätovné otvorenie neexistuje.
PRECHODY = {NAHLASENA: PRIJATA, PRIJATA: VYKONAVANA, VYKONAVANA: VYRIESENA}


class NeplatnyPrechod(Exception):
    """Požadovaný prechod stavu nie je podľa lifecycle povolený."""


@dataclass(frozen=True)
class ZaznamZmenyStavu:
    do_stavu: str
    kym: str
    kedy: datetime


class ServisnyTicket:
    def __init__(self, id_ticketu: str, cislo_izby: str, popis: str,
                 nahlasil: str, vytvorene_kedy: datetime):
        self.id_ticketu = id_ticketu
        self.cislo_izby = cislo_izby
        self.popis = popis
        self.nahlasil = nahlasil
        self.vytvorene_kedy = vytvorene_kedy
        self.stav = NAHLASENA
        # BR-003: aj vznik ticketu je zaznamenaný.
        self._historia = [ZaznamZmenyStavu(NAHLASENA, nahlasil, vytvorene_kedy)]

    @classmethod
    def vytvor(cls, cislo_izby: str, popis: str, kym: str, kedy: datetime) -> "ServisnyTicket":
        return cls(uuid.uuid4().hex, cislo_izby, popis, kym, kedy)

    @property
    def historia_stavov(self) -> tuple:
        return tuple(self._historia)

    def zmen_stav(self, cielovy_stav: str, kym: str, kedy: datetime) -> None:
        """Vykoná prechod alebo vyvolá NeplatnyPrechod; pri chybe sa nič nezmení."""
        if PRECHODY.get(self.stav) != cielovy_stav:
            raise NeplatnyPrechod(f"Prechod zo stavu {self.stav} do stavu {cielovy_stav} nie je povolený.")
        self.stav = cielovy_stav
        self._historia.append(ZaznamZmenyStavu(cielovy_stav, kym, kedy))

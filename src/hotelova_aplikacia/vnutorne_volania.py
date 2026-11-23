"""Adaptér INT-006 (ADR-006): AC-RecepciaARezervacie číta stav izby od AC-UdrzbaAServis.

Používa iba aplikačné API AS-RealTimeStavIzieb pod rolou ACT-Recepcny, iba čítanie;
DO-StavIzby mení iba AC-UdrzbaAServis (ADR-005).
"""
from recepcia_a_rezervacie.porty import CitanieStavuIzieb, StavIzbNedostupny
from udrzba_a_servis.domena import ROLA_RECEPCNY
from udrzba_a_servis.sluzby import RealTimeStavIzbiebSluzba
from udrzba_a_servis.uloziste import UlozisteNedostupne


class StavIzbyOdUdrzby(CitanieStavuIzieb):
    def __init__(self, sluzba: RealTimeStavIzbiebSluzba):
        self._sluzba = sluzba

    def stav(self, cislo_izby):
        try:
            return self._sluzba.zobrazit(ROLA_RECEPCNY, cislo_izby).stav
        except UlozisteNedostupne:
            raise StavIzbNedostupny() from None

    def stavy(self):
        try:
            return {s.cislo: s.stav for s in self._sluzba.zoznam(ROLA_RECEPCNY)}
        except UlozisteNedostupne:
            raise StavIzbNedostupny() from None

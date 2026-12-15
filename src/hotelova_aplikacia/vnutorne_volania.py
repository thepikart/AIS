"""Adaptér INT-006 a INT-022 (ADR-006, ADR-014): AC-RecepciaARezervacie číta stav izby od AC-UdrzbaAServis
a po check-oute ho žiada o zápis NaUpratanie.

Používa iba aplikačné API AS-RealTimeStavIzieb pod rolou ACT-Recepcny; DO-StavIzby zapisuje iba AC-UdrzbaAServis.
"""
from evidencia_spotreby.sluzby import SpotrebaSluzba
from evidencia_spotreby.uloziste import UlozisteSpotrebyNedostupne
from fakturacia_a_uctovnictvo.porty import (CennikNaOcenenie, CitanieCennikov, CitanieRezervacie, CitanieSpotreby,
                                             ZdrojNedostupny)
from manazment_a_cenotvorba.domena import ROLA_UCTOVNIK
from manazment_a_cenotvorba.sluzby import SpravaCennikovSluzba
from manazment_a_cenotvorba.uloziste import UlozisteCennikovNedostupne
from recepcia_a_rezervacie.porty import CitanieStavuIzieb, StavIzbNedostupny
from recepcia_a_rezervacie.pre_fakturaciu import RezervaciaPreFakturaciuSluzba
from recepcia_a_rezervacie.uloziste import UlozisteRezervaciiNedostupne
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

    def zapisat_na_upratanie(self, cislo_izby):
        try:
            self._sluzba.zapisat_na_upratanie(ROLA_RECEPCNY, cislo_izby)
        except UlozisteNedostupne:
            raise StavIzbNedostupny() from None

    def stavy(self):
        try:
            return {s.cislo: s.stav for s in self._sluzba.zoznam(ROLA_RECEPCNY)}
        except UlozisteNedostupne:
            raise StavIzbNedostupny() from None


class RezervaciaPreFakturaciu(CitanieRezervacie):
    """Adaptér INT-012: čítanie jednej rezervácie a mena hosťa od AC-RecepciaARezervacie (ADR-007)."""

    def __init__(self, sluzba: RezervaciaPreFakturaciuSluzba):
        self._sluzba = sluzba

    def precitat(self, id_rezervacie):
        try:
            return self._sluzba.precitat(id_rezervacie)
        except UlozisteRezervaciiNedostupne:
            raise ZdrojNedostupny() from None


class CennikyPreFakturaciu(CitanieCennikov):
    """Adaptér INT-011: zoznam cenníkov (sprava-cennikov 0.2.0) pod rolou účtovníka, iba čítanie."""

    def __init__(self, sluzba: SpravaCennikovSluzba):
        self._sluzba = sluzba

    def cenniky(self):
        try:
            return [CennikNaOcenenie(c.stav, c.udaje.od, c.udaje.do,
                                     tuple((t.typ_izby, t.cena_za_noc) for t in c.udaje.polozky))
                    for c in self._sluzba.zoznam(ROLA_UCTOVNIK)]
        except UlozisteCennikovNedostupne:
            raise ZdrojNedostupny() from None


class SpotrebaPreFakturaciu(CitanieSpotreby):
    """Adaptér INT-013: konzumné lístky rezervácie od AC-EvidenciaSpotreby, iba čítanie."""

    def __init__(self, sluzba: SpotrebaSluzba):
        self._sluzba = sluzba

    def listky(self, id_rezervacie):
        try:
            return self._sluzba.precitat_konzumne_listky(id_rezervacie)
        except UlozisteSpotrebyNedostupne:
            raise ZdrojNedostupny() from None

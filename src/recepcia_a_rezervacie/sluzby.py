"""AS-SpravaRezervaciiACheckIn (INT-005): kalendár obsadenosti, detail izby a dňa, check-in a check-out.

Všetky operácie povoľuje iba ACT-Recepcny (DEC-2, QR-007). Chýbajúcu rolu (401) rieši rozhranie.
Poradie kontrol (DEC-19): oprávnenie (403) -> vstup (400) -> existencia (404) -> prechod (409)
-> stav izby (503 / 409 IzbaVUdrzbe). Check-out stav izby nečíta (BR-015, DEC-15).
Stav izby sa iba číta cez port (INT-006); nikdy sa nemení (BR-015).
"""
import re
from datetime import date, datetime, timedelta, timezone
from typing import NamedTuple

from .domena import (IzbaNaUpratanie, IzbaVUdrzbe, NeplatnyPrechodRezervacie, REZERVOVANA, ROLA_RECEPCNY, Rezervacia, UBYTOVANA, priznaky_dna)
from .porty import CitanieStavuIzieb, NA_UPRATANIE, V_UDRZBE
from .uloziste import UlozisteRezervacii

_DATUM = re.compile(r"^\d{4}-\d{2}-\d{2}$")   # RFC 3339 full-date


class NeopravnenyPristup(Exception):
    pass


class NeplatnyVstup(Exception):
    pass


class RezervaciaNenajdena(Exception):
    pass


class DenKalendara(NamedTuple):
    datum: date
    rezervovana: bool
    obsadena: bool
    blokovana: bool


class IzbaKalendara(NamedTuple):
    cislo_izby: str
    dni: list


class Kalendar(NamedTuple):
    od: date
    do: date
    izby: list


class DetailIzbyADna(NamedTuple):
    cislo_izby: str
    datum: date
    rezervovana: bool
    obsadena: bool
    blokovana: bool
    rezervacie: list


def _teraz():
    return datetime.now(timezone.utc)


def _over_rolu(rola):
    if rola != ROLA_RECEPCNY:
        raise NeopravnenyPristup("Rola nemá oprávnenie na túto akciu.")


def _datum(hodnota, nazov):
    if not isinstance(hodnota, str) or not _DATUM.match(hodnota):
        raise NeplatnyVstup(f"Údaj {nazov} chýba alebo nie je platný dátum.")
    try:
        return date.fromisoformat(hodnota)
    except ValueError:
        raise NeplatnyVstup(f"Údaj {nazov} nie je platný dátum.") from None


class ObsadeneIzbySluzba:
    """INT-023 (ADR-014): izby s ubytovaným hosťom, bez údajov hosťa (BR-013, BR-075)."""

    def __init__(self, uloziste: UlozisteRezervacii):
        self._uloziste = uloziste

    def obsadene_izby(self) -> set:
        return {r.cislo_izby for r in self._uloziste.zoznam() if r.stav == UBYTOVANA}


class KalendarObsadenostiSluzba:
    def __init__(self, uloziste: UlozisteRezervacii, stavy_izieb: CitanieStavuIzieb, hodiny=_teraz):
        self._uloziste = uloziste
        self._stavy = stavy_izieb
        self._hodiny = hodiny

    def kalendar(self, rola, od_text, do_text) -> Kalendar:
        _over_rolu(rola)
        od, do = _datum(od_text, "od"), _datum(do_text, "do")
        if od > do:
            raise NeplatnyVstup("Začiatok obdobia nesmie byť po konci (BR-017).")
        rezervacie = self._uloziste.zoznam()
        stavy = self._stavy.stavy()
        dni = [od + timedelta(days=i) for i in range((do - od).days + 1)]
        # BR-017: izby s rezerváciou v období (aj Odhlasena) alebo so záznamom stavu.
        izby = {r.cislo_izby for r in rezervacie if r.od <= do and r.do >= od} | set(stavy)
        vysledok = []
        for cislo in sorted(izby):
            moje = [r for r in rezervacie if r.cislo_izby == cislo]
            blokovana = stavy.get(cislo) == V_UDRZBE   # platí vo všetkých dňoch obdobia (DEC-17)
            vysledok.append(IzbaKalendara(cislo, [DenKalendara(d, *priznaky_dna(moje, d, blokovana)) for d in dni]))
        return Kalendar(od, do, vysledok)

    def detail(self, rola, cislo_izby, datum_text) -> DetailIzbyADna:
        _over_rolu(rola)
        den = _datum(datum_text, "datum")
        if not cislo_izby:
            raise NeplatnyVstup("Číslo izby chýba.")
        rezervacie = [r for r in self._uloziste.zoznam() if r.cislo_izby == cislo_izby and r.zasahuje(den)]
        blokovana = self._stavy.stav(cislo_izby) == V_UDRZBE
        rezervovana, obsadena, blokovana = priznaky_dna(rezervacie, den, blokovana)
        return DetailIzbyADna(cislo_izby, den, rezervovana, obsadena, blokovana, rezervacie)

    def check_in(self, rola, id_rezervacie) -> Rezervacia:
        _over_rolu(rola)
        r = self._najst(id_rezervacie)
        if r.stav != REZERVOVANA:
            raise NeplatnyPrechodRezervacie(f"Check-in nie je povolený pre rezerváciu v stave {r.stav}.")
        stav_izby = self._stavy.stav(r.cislo_izby)
        if stav_izby == V_UDRZBE:
            raise IzbaVUdrzbe("Izba je v údržbe, check-in sa zamietne.")
        if stav_izby == NA_UPRATANIE:
            raise IzbaNaUpratanie("Izba čaká na upratanie, check-in sa zamietne.")
        kedy = self._hodiny()
        # Prechod sa vykoná atomicky; pri súbehu uspeje prvý, ďalší dostane NeplatnyPrechodRezervacie (BR-018).
        return self._zmenit(id_rezervacie, lambda x: x.check_in(ROLA_RECEPCNY, kedy))

    def check_out(self, rola, id_rezervacie) -> Rezervacia:
        _over_rolu(rola)
        r = self._najst(id_rezervacie)
        kedy = self._hodiny()

        def zmena(x):
            # Oboje alebo nič: najprv sa overí prechod, potom sa zapíše stav izby a až potom rezervácia.
            if x.stav != UBYTOVANA:
                raise NeplatnyPrechodRezervacie(f"Check-out nie je povolený pre rezerváciu v stave {x.stav}.")
            self._stavy.zapisat_na_upratanie(x.cislo_izby)
            x.check_out(ROLA_RECEPCNY, kedy)

        return self._zmenit(r.id_rezervacie, zmena)

    def _najst(self, id_rezervacie) -> Rezervacia:
        r = self._uloziste.najst(id_rezervacie) if id_rezervacie else None
        if r is None:
            raise RezervaciaNenajdena("Rezervácia neexistuje.")
        return r

    def _zmenit(self, id_rezervacie, zmena) -> Rezervacia:
        r = self._uloziste.upravit(id_rezervacie, zmena)
        if r is None:
            raise RezervaciaNenajdena("Rezervácia neexistuje.")
        return r

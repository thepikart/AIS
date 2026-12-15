"""Application Services komponentu AC-UdrzbaAServis.

- ServisneTicketySluzba (AS-ServisneTickety, INT-001): actor ACT-Recepcny (BR-001).
- SpravaUlohAPoziadaviekUdrzbySluzba (AS-SpravaUlohAPoziadaviekUdrzby, INT-002): actor ACT-PracovnikUdrzby (BR-002).
- RealTimeStavIzbiebSluzba (AS-RealTimeStavIzieb, INT-003, INT-004): zápis ACT-PracovnikUdrzby, čítanie obaja (BR-006).

Poradie kontrol (ADR-004): oprávnenie (403) -> vstup (400) -> existencia (404) -> prechod (409).
Neznáma rola nemá oprávnenie (403). Chýbajúcu rolu (401) rieši rozhranie.
"""
from datetime import datetime, timezone

from .domena import (ROLA_PRACOVNIK_UDRZBY, ROLA_RECEPCNY, STAVY, STAVY_IZBY, ServisnyTicket, StavIzby,
                     stav_izby_bez_zaznamu, stav_po_odchode_hosta, zaznamenaj_stav_izby)
from .uloziste import UlozisteStavovIzieb, UlozisteTicketov


class NeopravnenyPristup(Exception):
    pass


class NeplatnyVstup(Exception):
    pass


class TicketNenajdeny(Exception):
    pass


def _teraz():
    return datetime.now(timezone.utc)


def _over_rolu(rola, povolena):
    if rola != povolena:
        raise NeopravnenyPristup("Rola nemá oprávnenie na túto akciu.")


def _zobraz(uloziste, id_ticketu):
    ticket = uloziste.najst(id_ticketu)
    if ticket is None:
        raise TicketNenajdeny("Servisný ticket neexistuje.")
    return ticket


class ServisneTicketySluzba:
    def __init__(self, uloziste: UlozisteTicketov, hodiny=_teraz):
        self._uloziste = uloziste
        self._hodiny = hodiny

    def vytvorit(self, rola, data) -> ServisnyTicket:
        _over_rolu(rola, ROLA_RECEPCNY)
        if not isinstance(data, dict):
            raise NeplatnyVstup("Telo požiadavky musí byť JSON objekt.")
        nezname = set(data) - {"cisloIzby", "popis"}
        if nezname:
            raise NeplatnyVstup("Neznáme údaje: " + ", ".join(sorted(nezname)) + ".")
        for pole in ("cisloIzby", "popis"):
            hodnota = data.get(pole)
            if not isinstance(hodnota, str) or len(hodnota) < 1:
                raise NeplatnyVstup(f"Povinný údaj {pole} chýba alebo je neplatný.")
        # Existencia izby sa neoveruje (ADR-003); jedinečnosť sa nevynucuje (BR-004).
        ticket = ServisnyTicket.vytvor(data["cisloIzby"], data["popis"], ROLA_RECEPCNY, self._hodiny())
        self._uloziste.pridat(ticket)
        return ticket

    def zobrazit(self, rola, id_ticketu) -> ServisnyTicket:
        _over_rolu(rola, ROLA_RECEPCNY)
        return _zobraz(self._uloziste, id_ticketu)

    def zoznam(self, rola) -> list:
        _over_rolu(rola, ROLA_RECEPCNY)
        return self._uloziste.zoznam()


class SpravaUlohAPoziadaviekUdrzbySluzba:
    def __init__(self, uloziste: UlozisteTicketov, hodiny=_teraz):
        self._uloziste = uloziste
        self._hodiny = hodiny

    def zobrazit(self, rola, id_ticketu) -> ServisnyTicket:
        _over_rolu(rola, ROLA_PRACOVNIK_UDRZBY)
        return _zobraz(self._uloziste, id_ticketu)

    def zoznam(self, rola) -> list:
        _over_rolu(rola, ROLA_PRACOVNIK_UDRZBY)
        return self._uloziste.zoznam()

    def zmenit_stav(self, rola, id_ticketu, data) -> ServisnyTicket:
        _over_rolu(rola, ROLA_PRACOVNIK_UDRZBY)
        if not isinstance(data, dict) or set(data) != {"cielovyStav"} or data["cielovyStav"] not in STAVY:
            raise NeplatnyVstup("Povinný údaj cielovyStav chýba alebo je neplatný.")
        cielovy = data["cielovyStav"]
        kedy = self._hodiny()
        # NeplatnyPrechod (409) vyvolá doména; úložisko prechod vykoná atomicky (BR-005).
        ticket = self._uloziste.upravit(id_ticketu, lambda t: t.zmen_stav(cielovy, rola, kedy))
        if ticket is None:
            raise TicketNenajdeny("Servisný ticket neexistuje.")
        return ticket


class RealTimeStavIzbiebSluzba:
    """AS-RealTimeStavIzieb (INT-003, INT-004): zaznamenanie a čítanie DO-StavIzby (BR-006).

    Stav izby mení iba táto služba (ADR-005); servisné tickety ho nemenia (BR-007).
    """

    def __init__(self, uloziste: UlozisteStavovIzieb, hodiny=_teraz):
        self._uloziste = uloziste
        self._hodiny = hodiny

    @staticmethod
    def _over_citanie(rola):
        if rola not in (ROLA_RECEPCNY, ROLA_PRACOVNIK_UDRZBY):
            raise NeopravnenyPristup("Rola nemá oprávnenie na túto akciu.")

    def zobrazit(self, rola, cislo_izby) -> StavIzby:
        self._over_citanie(rola)
        return self._uloziste.najst(cislo_izby) or stav_izby_bez_zaznamu(cislo_izby)

    def zoznam(self, rola) -> list:
        self._over_citanie(rola)
        return self._uloziste.zoznam()

    def over_zapis(self, rola, cislo_izby, data) -> None:
        """Kontrola roly a vstupu (401/403/400) bez zápisu."""
        _over_rolu(rola, ROLA_PRACOVNIK_UDRZBY)
        if (not isinstance(data, dict) or set(data) != {"cielovyStav"}
                or data["cielovyStav"] not in STAVY_IZBY or not cislo_izby):
            raise NeplatnyVstup("Povinný údaj cielovyStav chýba alebo je neplatný.")

    def zapisat_na_upratanie(self, rola, cislo_izby) -> None:
        """INT-022: zápis pri check-oute, o ktorý žiada recepcia (BR-074)."""
        _over_rolu(rola, ROLA_RECEPCNY)
        kedy = self._hodiny()
        self._uloziste.zaznamenat(cislo_izby, lambda a: stav_po_odchode_hosta(a, cislo_izby, rola, kedy))

    def zaznamenat(self, rola, cislo_izby, data) -> StavIzby:
        self.over_zapis(rola, cislo_izby, data)
        cielovy = data["cielovyStav"]
        kedy = self._hodiny()
        # Existencia izby sa neoveruje (ADR-003); NeplatnyPrechod (409) vyvolá doména atomicky v úložisku (BR-011).
        return self._uloziste.zaznamenat(
            cislo_izby, lambda aktualny: zaznamenaj_stav_izby(aktualny, cislo_izby, cielovy, rola, kedy))

"""Práca s IT ticketmi (US-027) a kontrola dostupnosti (US-026)."""
import json
import uuid
from datetime import datetime, timezone

from .domena import (AUTOMATICKY, CIELE, MONITORING, ROLA_INZINIER, RUCNE, ItTicket, NeopravnenyPristup,
                     NeplatnyVstup, Zaznam)


def _teraz():
    return datetime.now(timezone.utc)


def _nove_id():
    return str(uuid.uuid4())


def _over_rolu(rola):
    if rola != ROLA_INZINIER:   # BR-066, QR-026
        raise NeopravnenyPristup("Rola nemá oprávnenie pracovať s IT ticketmi.")


class ItTicketySluzba:
    def __init__(self, uloziste, hodiny=_teraz):
        self._uloziste = uloziste
        self._hodiny = hodiny

    def zobrazit(self, rola):
        _over_rolu(rola)
        return self._uloziste.zoznam()

    def vytvorit(self, rola, telo_bajty):
        _over_rolu(rola)
        try:
            telo = json.loads(telo_bajty.decode("utf-8"))
        except (ValueError, RecursionError):
            raise NeplatnyVstup("Telo nie je platný JSON.")
        if not isinstance(telo, dict) or set(telo) != {"ciel", "popis"}:   # BR-072
            raise NeplatnyVstup("Očakávajú sa práve polia ciel a popis.")
        ciel, popis = telo["ciel"], telo["popis"]
        if ciel not in CIELE:
            raise NeplatnyVstup("Neznámy cieľ.")
        if not isinstance(popis, str) or not popis.strip():
            raise NeplatnyVstup("Popis musí byť neprázdny text.")
        try:
            popis.encode("utf-8")   # osamotený surrogate z JSON by sa nedal zapísať do žiadnej odpovede
        except UnicodeEncodeError:
            raise NeplatnyVstup("Popis obsahuje neplatný znak.")
        ticket = ItTicket(_nove_id(), ciel, popis, RUCNE, Zaznam(rola, self._hodiny()))
        self._uloziste.pridat(ticket)
        return ticket

    def vyriesit(self, rola, id_ticketu, telo_bajty):
        _over_rolu(rola)
        if telo_bajty:   # N5
            raise NeplatnyVstup("Vyriešenie nemá telo.")
        return self._uloziste.vyriesit(id_ticketu, Zaznam(rola, self._hodiny()))


class MonitorovanieSluzba:
    """contract monitorovanie 0.1.0; spúšťač kontroly ani protokol sa neurčujú (ADR-012)."""

    def __init__(self, uloziste, zistit_dostupnost, hodiny=_teraz):
        self._uloziste = uloziste
        self._zistit_dostupnost = zistit_dostupnost   # ciel -> bool, True ak cieľ odpovie (BR-067)
        self._hodiny = hodiny

    def skontrolovat_dostupnost(self):
        """Vráti tickety vytvorené touto kontrolou. Dostupný cieľ nič nemení (BR-069)."""
        nedostupne = [ciel for ciel in CIELE if not self._zistit_dostupnost(ciel)]
        if not nedostupne:
            return []
        vytvorene = Zaznam(MONITORING, self._hodiny())
        return self._uloziste.pridat_automaticke([
            ItTicket(_nove_id(), ciel, f"Cieľ {ciel} neodpovedal na kontrolu dostupnosti.", AUTOMATICKY, vytvorene)
            for ciel in nedostupne])

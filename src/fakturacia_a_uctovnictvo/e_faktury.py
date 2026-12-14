"""AS-AutomatickaFakturacia: odoslanie e-faktúry a čítanie stavu odoslania (contract e-faktury 0.1.0).

Poradie kontrol: 403, 400, faktúra (404), už prijatá alebo prebiehajúce odoslanie (409), portál (503);
401 rieši rozhranie. Odoslanie nemení obsah faktúry (BR-062).
"""
from dataclasses import dataclass
from datetime import datetime, timezone

from .domena import ROLA_UCTOVNIK, NeopravnenyPristup, NeplatnyVstup
from .porty import EFaktura, OdpovedPortalu, PortalNedostupny

NEODOSLANA = "Neodoslana"
PRIJATA = "Prijata"
ODMIETNUTA = "Odmietnuta"

UZ_PRIJATA = "FakturaUzPrijata"
PREBIEHA = "OdoslaniePrebieha"


@dataclass(frozen=True)
class Odoslanie:
    """Evidencia odoslania pri DO-UctovnyDoklad (DEC-9)."""
    cislo_faktury: str
    stav: str = NEODOSLANA
    odoslal: str = None
    odoslane_kedy: datetime = None
    dovod_odmietnutia: str = None


def _citatelna(o):
    if not isinstance(o, OdpovedPortalu):
        return False
    if o.vysledok == PRIJATA:
        return o.dovod is None
    return o.vysledok == ODMIETNUTA and isinstance(o.dovod, str) and bool(o.dovod.strip())


class EFakturaSluzba:
    def __init__(self, faktury, portal, hodiny=lambda: datetime.now(timezone.utc)):
        self._faktury = faktury      # úložisko DO-UctovnyDoklad toho istého komponentu
        self._portal = portal        # INT-020
        self._hodiny = hodiny

    @staticmethod
    def _over_rolu(rola):
        if rola != ROLA_UCTOVNIK:
            raise NeopravnenyPristup("Na e-faktúry nemáte oprávnenie.")

    def odoslat(self, rola, cislo_faktury, telo=b""):
        self._over_rolu(rola)
        if telo:
            raise NeplatnyVstup("Operácia neprijíma telo požiadavky.")
        f = self._faktury.najst(cislo_faktury)
        self._faktury.zacat_odoslanie(cislo_faktury)                 # BR-063, BR-065
        try:
            odpoved = self._portal.odoslat(EFaktura(
                f.cislo_faktury, f.vystavene_kedy, f.meno_hosta, f.od, f.do,
                f.polozky_ubytovania, f.polozky_spotreby, f.suma_spolu))
            if not _citatelna(odpoved):
                raise PortalNedostupny("Odpoveď portálu sa nedá prečítať.")
            return self._faktury.zapisat_odoslanie(Odoslanie(
                cislo_faktury, odpoved.vysledok, rola, self._hodiny(), odpoved.dovod))
        finally:
            self._faktury.ukoncit_odoslanie(cislo_faktury)

    def stav(self, rola, cislo_faktury):
        self._over_rolu(rola)
        self._faktury.najst(cislo_faktury)
        return self._faktury.stav_odoslania(cislo_faktury)

"""AS-ParovaniePlatieb (INT-014, INT-015): DO-BankovaTransakcia, posúdenie platby, služba.

Poradie kontrol (BR-053): 403, 400, 404 (transakcia, potom faktúra), 409; 401 rieši rozhranie.
Čítanie transakcií sa nezaznamenáva (QR-019). Faktúry sa iba čítajú (BR-051).
"""
import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal

from .domena import ROLA_UCTOVNIK, NeopravnenyPristup, NeplatnyVstup, _cislo, _najviac_dve_miesta
from .porty import BankovySystemNedostupny, PlatbaZBanky

NESPAROVANA = "Nesparovana"
SPAROVANA = "Sparovana"
AUTOMATICKE = "Automaticke"
RUCNE = "Rucne"

MENA = "EUR"
MAX_SUMA = Decimal(1_000_000_000)     # BR-046
MAX_ID, MAX_PLATITEL, MAX_SYMBOL = 100, 200, 10

MIMO_ROZSAHU = "MimoRozsahu"
NEPLATNA = "Neplatna"


class TransakciaNenajdena(Exception):
    pass


@dataclass(frozen=True)
class BankovaTransakcia:
    id_transakcie: str
    datum: date
    suma: Decimal
    variabilny_symbol: str
    platitel: str
    zmenil: str
    zmenene_kedy: datetime
    stav: str = NESPAROVANA
    cislo_faktury: str = None
    sposob_parovania: str = None


def _datum(text):
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def _volitelny(text, limit):
    """Vráti (platny, hodnota); prázdny text sa berie ako chýbajúci (N4)."""
    if text is None or text == "":
        return True, None
    if not isinstance(text, str) or len(text) > limit:
        return False, None
    return True, text


def posud(platba, kto, kedy):
    """Vráti MIMO_ROZSAHU, NEPLATNA alebo BankovaTransakcia. Rozsah sa posudzuje pred platnosťou (N3)."""
    suma = _cislo(platba.suma)
    ina_mena = isinstance(platba.mena, str) and platba.mena.strip() != "" and platba.mena != MENA
    if (suma is not None and suma <= 0) or ina_mena:
        return MIMO_ROZSAHU
    id_transakcie, datum = platba.id_transakcie, _datum(platba.datum)
    symbol_ok, symbol = _volitelny(platba.variabilny_symbol, MAX_SYMBOL)
    platitel_ok, platitel = _volitelny(platba.platitel, MAX_PLATITEL)
    if (not isinstance(id_transakcie, str) or not id_transakcie.strip() or len(id_transakcie) > MAX_ID
            or datum is None or platba.mena != MENA
            or suma is None or suma > MAX_SUMA or not _najviac_dve_miesta(suma)
            or not symbol_ok or not platitel_ok):
        return NEPLATNA
    return BankovaTransakcia(id_transakcie, datum, suma, symbol, platitel, kto, kedy)


class ParovanieSluzba:
    def __init__(self, transakcie, faktury, banka, hodiny=lambda: datetime.now(timezone.utc)):
        self._transakcie = transakcie
        self._faktury = faktury      # úložisko DO-UctovnyDoklad toho istého komponentu, iba čítanie
        self._banka = banka          # INT-015
        self._hodiny = hodiny

    @staticmethod
    def _over_rolu(rola):
        if rola != ROLA_UCTOVNIK:
            raise NeopravnenyPristup("Na bankové transakcie nemáte oprávnenie.")

    @staticmethod
    def _over_bez_tela(telo):
        if telo:
            raise NeplatnyVstup("Operácia neprijíma telo požiadavky.")

    def nacitat(self, rola, telo=b""):
        """Vráti (pocet_novych, pocet_sparovanych, pocet_preskocenych)."""
        self._over_rolu(rola)
        self._over_bez_tela(telo)
        platby = self._banka.nacitat()
        # N9: neúplná alebo nečitateľná odpoveď ako celok sa neuloží ani sčasti.
        if not isinstance(platby, (list, tuple)) or not all(isinstance(p, PlatbaZBanky) for p in platby):
            raise BankovySystemNedostupny("Odpoveď bankového systému sa nedá prečítať.")
        kedy = self._hodiny()
        posudene = [posud(p, rola, kedy) for p in platby]
        kandidati = [p for p in posudene if isinstance(p, BankovaTransakcia)]
        novych, sparovanych = self._transakcie.pridat_a_sparovat(kandidati, self._faktury.zoznam())
        return novych, sparovanych, posudene.count(NEPLATNA) + len(kandidati) - novych

    def zoznam(self, rola):
        self._over_rolu(rola)
        return sorted(self._transakcie.zoznam(), key=lambda t: (t.datum, t.id_transakcie))   # BR-052

    def zobrazit(self, rola, id_transakcie):
        self._over_rolu(rola)
        return self._transakcie.najst(id_transakcie)

    def sparovat(self, rola, id_transakcie, data):
        self._over_rolu(rola)
        if (not isinstance(data, dict) or set(data) != {"cisloFaktury"}
                or not isinstance(data["cisloFaktury"], str) or not data["cisloFaktury"].strip()):
            raise NeplatnyVstup("Očakáva sa práve pole cisloFaktury.")
        self._transakcie.najst(id_transakcie)                       # 404 transakcie pred 404 faktúry
        faktura = self._faktury.najst(data["cisloFaktury"])
        return self._transakcie.sparovat(id_transakcie, faktura, rola, self._hodiny)

    def zrusit(self, rola, id_transakcie, telo=b""):
        self._over_rolu(rola)
        self._over_bez_tela(telo)
        return self._transakcie.zrusit(id_transakcie, rola, self._hodiny)

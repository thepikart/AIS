"""Doména DO-UctovnyDoklad: ocenenie nocí (BR-035, BR-042), spotreba (BR-041) a chýbajúce údaje (BR-036)."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal

ROLA_UCTOVNIK = "ROLE-UctovnikFinancnyPracovnik"
ODHLASENA = "Odhlasena"
AKTIVNY = "Aktivny"
VYSTAVENA = "Vystavena"

# Horné limity fakturácie (BR-035, BR-041, DEC-19); držia výpočet súm presný a bez pretečenia.
MAX_CENA = Decimal(100000)
MAX_MNOZSTVO = 10000

NIE_JE_ODHLASENA = "RezervaciaNieJeOdhlasena"
FAKTURA_EXISTUJE = "FakturaExistuje"
CHYBA_UDAJA = "ChybajuciAleboNeplatnyUdaj"


class NeopravnenyPristup(Exception):
    pass


class NeplatnyVstup(Exception):
    pass


class RezervaciaNenajdena(Exception):
    pass


class FakturaNenajdena(Exception):
    pass


class Konflikt(Exception):
    def __init__(self, dovod, detail, udaje=None):
        super().__init__(detail)
        self.dovod = dovod
        self.udaje = udaje


@dataclass(frozen=True)
class PolozkaUbytovania:
    typ_izby: str
    cena_za_noc: Decimal
    pocet_noci: int

    @property
    def suma(self):
        return self.cena_za_noc * self.pocet_noci


@dataclass(frozen=True)
class PolozkaSpotreby:
    nazov_polozky: str
    mnozstvo: int
    jednotkova_cena: Decimal

    @property
    def suma(self):
        return self.jednotkova_cena * self.mnozstvo


@dataclass(frozen=True)
class Faktura:
    cislo_faktury: str
    vystavene_kedy: datetime
    vystavil: str
    id_rezervacie: str
    meno_hosta: str
    izba: str
    od: date
    do: date
    polozky_ubytovania: tuple
    polozky_spotreby: tuple
    stav: str = VYSTAVENA

    @property
    def suma_spolu(self):
        return sum((p.suma for p in self.polozky_ubytovania + self.polozky_spotreby), Decimal(0))


def _prazdny(text):
    return text is None or not str(text).strip()


def _problem(udaj, problem, den=None):
    zaznam = {"udaj": udaj, "problem": problem}
    if den is not None:
        zaznam["den"] = den.isoformat()
    return zaznam


def ocen_pobyt(typ_izby, od, do, cenniky):
    """Noci od..do vrátane (BR-035); noci s rovnakou cenou tvoria jednu položku (BR-042)."""
    problemy, pocty = [], {}
    if _prazdny(typ_izby):
        return (), [_problem("typIzby", "Chyba")]
    typ = typ_izby.strip()
    aktivne = [c for c in cenniky if c.stav == AKTIVNY]
    for i in range((do - od).days + 1):
        noc = od + timedelta(days=i)
        cena = next((cena for c in aktivne if c.od <= noc <= c.do
                     for nazov, cena in c.tarify if nazov.strip().casefold() == typ.casefold()), None)
        if cena is None:
            problemy.append(_problem("cenaZaNoc", "Chyba", noc))
        elif cena > MAX_CENA:
            neplatna = _problem("cenaZaNoc", "Neplatny")   # bez den: contract ho má iba pre chýbajúcu cenu
            if neplatna not in problemy:
                problemy.append(neplatna)
        else:
            pocty[cena] = pocty.get(cena, 0) + 1
    return tuple(PolozkaUbytovania(typ, cena, pocet) for cena, pocet in pocty.items()), problemy


def _cislo(hodnota):
    if isinstance(hodnota, bool) or not isinstance(hodnota, (int, float, Decimal)):
        return None
    cislo = Decimal(str(hodnota)) if isinstance(hodnota, float) else Decimal(hodnota)
    return cislo if cislo.is_finite() else None


def _najviac_dve_miesta(cislo):
    # Z číslic, aby presnosť výpočtového kontextu hodnotu nezaokrúhlila.
    _, cislice, exponent = cislo.as_tuple()
    text = "".join(map(str, cislice))
    return exponent + len(text) - len(text.rstrip("0")) >= -2


def over_spotrebu(listky):
    """Jeden lístok = jedna položka (BR-042); vráti (polozky, problemy) podľa BR-041."""
    polozky, problemy = [], []
    for listok in listky:
        chyby = []
        nazov = listok.nazov_polozky
        if nazov is None:
            chyby.append(_problem("nazovPolozky", "Chyba"))
        elif not isinstance(nazov, str) or not nazov.strip():
            chyby.append(_problem("nazovPolozky", "Neplatny"))
        mnozstvo = _cislo(listok.mnozstvo)
        if listok.mnozstvo is None:
            chyby.append(_problem("mnozstvo", "Chyba"))
        elif mnozstvo is None or not 0 < mnozstvo <= MAX_MNOZSTVO or mnozstvo != mnozstvo.to_integral_value():
            chyby.append(_problem("mnozstvo", "Neplatny"))
        cena = _cislo(listok.jednotkova_cena)
        if listok.jednotkova_cena is None:
            chyby.append(_problem("jednotkovaCena", "Chyba"))
        elif cena is None or not 0 < cena <= MAX_CENA or not _najviac_dve_miesta(cena):
            chyby.append(_problem("jednotkovaCena", "Neplatny"))
        if chyby:
            problemy.extend(chyby)
        else:
            polozky.append(PolozkaSpotreby(nazov, int(mnozstvo), cena))
    return tuple(polozky), problemy

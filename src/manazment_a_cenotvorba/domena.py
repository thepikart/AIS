"""Doména DO-CennikATarify: platnosť údajov (BR-025, BR-026), stavy (LC-DO-CennikATarify) a prekrytie (BR-029)."""
import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

ROLA_MANAZER = "ROLE-HotelovyManazer"
ROLA_UCTOVNIK = "ROLE-UctovnikFinancnyPracovnik"

KONCEPT = "Koncept"
AKTIVNY = "Aktivny"

NEPOVOLENA_AKCIA = "NepovolenaAkciaVStave"
PREKRYTIE = "PrekrytieAktivnychCennikov"

MAX_CENA = Decimal(100000)   # horný limit ceny za noc (BR-026, DEC-22)


class NeopravnenyPristup(Exception):
    pass


class NeplatnyVstup(Exception):
    pass


class CennikNenajdeny(Exception):
    pass


class Konflikt(Exception):
    def __init__(self, dovod, detail):
        super().__init__(detail)
        self.dovod = dovod


@dataclass(frozen=True)
class Tarifa:
    typ_izby: str
    cena_za_noc: Decimal


@dataclass(frozen=True)
class UdajeCennika:
    nazov: str
    od: date
    do: date
    polozky: tuple


@dataclass(frozen=True)
class Cennik:
    id_cennika: str
    udaje: UdajeCennika
    stav: str
    zmenil: str
    zmenene_kedy: datetime


def _objekt(data, polia):
    if not isinstance(data, dict) or set(data) != set(polia):
        raise NeplatnyVstup("Očakávajú sa práve polia: " + ", ".join(polia) + ".")


def _text(hodnota, pole):
    if not isinstance(hodnota, str) or not hodnota.strip():
        raise NeplatnyVstup(f"Pole {pole} nesmie byť prázdne.")
    return hodnota.strip()


def _datum(hodnota, pole):
    if isinstance(hodnota, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", hodnota):
        try:
            return date.fromisoformat(hodnota)
        except ValueError:
            pass
    raise NeplatnyVstup(f"Pole {pole} musí byť dátum RRRR-MM-DD.")


def _cena(hodnota):
    if isinstance(hodnota, bool) or not isinstance(hodnota, (int, float, Decimal)):
        raise NeplatnyVstup("cenaZaNoc musí byť číslo.")
    cena = Decimal(str(hodnota)) if isinstance(hodnota, float) else Decimal(hodnota)
    if not cena.is_finite() or cena <= 0:
        raise NeplatnyVstup("cenaZaNoc musí byť väčšia ako 0.")
    if cena > MAX_CENA:
        raise NeplatnyVstup("cenaZaNoc môže byť najviac 100 000 EUR.")
    # Desatinné miesta sa určujú z číslic, aby ich presnosť výpočtového kontextu nezaokrúhlila.
    _, cislice, exponent = cena.as_tuple()
    text = "".join(map(str, cislice))
    if exponent + len(text) - len(text.rstrip("0")) < -2:
        raise NeplatnyVstup("cenaZaNoc môže mať najviac 2 desatinné miesta.")
    return cena


def over_udaje(data) -> UdajeCennika:
    _objekt(data, ("nazov", "od", "do", "polozky"))
    nazov = _text(data["nazov"], "nazov")
    od, do = _datum(data["od"], "od"), _datum(data["do"], "do")
    if od > do:
        raise NeplatnyVstup("od nesmie byť po do.")
    if not isinstance(data["polozky"], list) or not data["polozky"]:
        raise NeplatnyVstup("Cenník musí mať aspoň jednu tarifu.")
    polozky, typy = [], set()
    for polozka in data["polozky"]:
        _objekt(polozka, ("typIzby", "cenaZaNoc"))
        typ = _text(polozka["typIzby"], "typIzby")
        if typ.casefold() in typy:
            raise NeplatnyVstup("Typ izby sa v cenníku opakuje.")
        typy.add(typ.casefold())
        polozky.append(Tarifa(typ, _cena(polozka["cenaZaNoc"])))
    return UdajeCennika(nazov, od, do, tuple(polozky))


def vyzaduj_stav(cennik, stav):
    if cennik.stav != stav:
        raise Konflikt(NEPOVOLENA_AKCIA, f"Akcia nie je povolená v stave {cennik.stav}.")


def vyzaduj_bez_prekrytia(cennik, ostatne):
    for iny in ostatne:
        if (iny.id_cennika != cennik.id_cennika and iny.stav == AKTIVNY
                and cennik.udaje.od <= iny.udaje.do and iny.udaje.od <= cennik.udaje.do):
            raise Konflikt(PREKRYTIE, "Obdobie sa prekrýva s iným aktívnym cenníkom.")

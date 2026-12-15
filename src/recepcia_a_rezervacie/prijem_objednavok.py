"""vytvoritRezervaciuZObjednavky (ota-zdroje 0.1.0, INT-017): rezervácia z externej objednávky OTA.

Bez kontroly roly; volá ho iba AC-IntegracnaBrana po overení API kľúča (BR-054), ktorá dodá aj kanál.
Poradie kontrol (BR-058): vstup (400) -> opakované doručenie (BR-057) -> začiatok v minulosti (400)
-> prekrytie (409). Existencia izby, typ izby voči cenníkom ani stav izby sa neoverujú (DEC-5, 17, 18).
"""
import re
import uuid
from datetime import date, datetime, timezone
from typing import NamedTuple

from .domena import REZERVOVANA, UBYTOVANA, Rezervacia
from .porty import CitanieStavuIzieb, StavIzbNedostupny, V_UDRZBE
from .uloziste import UlozisteRezervaciiNedostupne

# Polia DO-ExternaObjednavka; pri textoch najväčšia dĺžka po orezaní (DEC-16).
LIMITY = {"cisloObjednavky": 100, "izba": 10, "typIzby": 100, "menoHosta": 200}
POLIA = tuple(LIMITY) + ("od", "do")
MAX_DNI_POBYTU = 90     # vrátane prvého aj posledného dňa (DEC-27)
_DATUM = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


class NeplatnaObjednavka(Exception):
    pass


class ZdrojNedostupny(Exception):
    """Úložisko rezervácií alebo profilov je nedostupné (ota-zdroje, 503)."""


class KonfliktObjednavky(Exception):
    dovod = ""


class RozdielnyObsahObjednavky(KonfliktObjednavky):
    dovod = "RozdielnyObsahObjednavky"


class PrekrytieRezervacie(KonfliktObjednavky):
    dovod = "PrekrytieRezervacie"


class IzbaVUdrzbeObjednavka(KonfliktObjednavky):
    """BR-078: izba zaznamenaná v údržbe, bez ohľadu na dátumy pobytu."""
    dovod = "IzbaVUdrzbe"


class PrijataObjednavka(NamedTuple):
    id_rezervacie: str
    stav: str
    vytvorena: bool     # False = opakované doručenie


class _Objednavka(NamedTuple):
    cislo: str
    izba: str
    typ_izby: str
    od: date
    do: date
    meno: str


def _text(data, pole):
    hodnota = data[pole]
    if not isinstance(hodnota, str) or not hodnota.strip():
        raise NeplatnaObjednavka(f"Údaj {pole} chýba alebo je prázdny.")
    hodnota = hodnota.strip()
    if len(hodnota) > LIMITY[pole]:
        raise NeplatnaObjednavka(f"Údaj {pole} je dlhší ako {LIMITY[pole]} znakov.")
    return hodnota


def _datum(data, pole):
    hodnota = data[pole]
    if isinstance(hodnota, str) and _DATUM.fullmatch(hodnota):
        try:
            return date.fromisoformat(hodnota)
        except ValueError:
            pass
    raise NeplatnaObjednavka(f"Údaj {pole} musí byť dátum RRRR-MM-DD.")


def _over(data) -> _Objednavka:
    if not isinstance(data, dict) or set(data) != set(POLIA):
        raise NeplatnaObjednavka("Očakávajú sa práve polia: " + ", ".join(POLIA) + ".")
    o = _Objednavka(_text(data, "cisloObjednavky"), _text(data, "izba"), _text(data, "typIzby"),
                    _datum(data, "od"), _datum(data, "do"), _text(data, "menoHosta"))
    if o.do < o.od:
        raise NeplatnaObjednavka("Dátum do nesmie byť skorší ako od.")
    if (o.do - o.od).days + 1 > MAX_DNI_POBYTU:
        raise NeplatnaObjednavka(f"Pobyt môže mať najviac {MAX_DNI_POBYTU} dní.")
    return o


class PrijemObjednavokSluzba:
    def __init__(self, uloziste, profily, stavy_izieb: CitanieStavuIzieb,
                 hodiny=lambda: datetime.now(timezone.utc)):
        self._uloziste = uloziste
        self._profily = profily
        self._stavy = stavy_izieb
        self._hodiny = hodiny

    def vytvorit(self, kanal: str, data) -> PrijataObjednavka:
        o = _over(data)
        nova = []

        def rozhodni(rezervacie):
            # Beží atomicky nad úložiskom: duplicita, prekrytie a zápis sa nedajú predbehnúť (BR-056, BR-057).
            for r in rezervacie:
                if r.kanal == kanal and r.cislo_objednavky == o.cislo:
                    if not self._rovnaky_obsah(r, o):
                        raise RozdielnyObsahObjednavky("Pod týmto číslom už existuje objednávka s iným obsahom.")
                    return r
            kedy = self._hodiny()
            if o.od < kedy.astimezone(timezone.utc).date():   # DEC-23
                raise NeplatnaObjednavka("Začiatok ubytovania je v minulosti.")
            try:
                stav_izby = self._stavy.stav(o.izba)     # INT-006; bez stavu sa rezervácia neprijme
            except StavIzbNedostupny as e:
                raise ZdrojNedostupny() from e
            if stav_izby == V_UDRZBE:
                raise IzbaVUdrzbeObjednavka("Izba je v údržbe, rezerváciu nemožno prijať.")
            if any(r.cislo_izby == o.izba and r.stav in (REZERVOVANA, UBYTOVANA) and r.od <= o.do and r.do >= o.od
                   for r in rezervacie):
                raise PrekrytieRezervacie("Izba je v požadovanom období už rezervovaná.")
            id_hosta = uuid.uuid4().hex
            r = Rezervacia(uuid.uuid4().hex, o.izba, o.od, o.do, id_hosta, typ_izby=o.typ_izby,
                           kanal=kanal, cislo_objednavky=o.cislo, prijata_kedy=kedy)
            try:
                self._profily.pridat(id_hosta, o.meno)   # nový profil pre každú rezerváciu (DEC-22)
            except Exception as e:                       # bez profilu nevznikne ani rezervácia
                raise ZdrojNedostupny() from e
            nova.append(r)
            return r

        try:
            r = self._uloziste.prijat(rozhodni)
        except UlozisteRezervaciiNedostupne as e:
            raise ZdrojNedostupny() from e
        return PrijataObjednavka(r.id_rezervacie, r.stav, bool(nova))

    def _rovnaky_obsah(self, r, o) -> bool:
        """DEC-21: typ izby bez ohľadu na veľkosť písmen, ostatné údaje presne."""
        try:
            meno = self._profily.meno(r.host)
        except Exception as e:
            raise ZdrojNedostupny() from e
        if meno is None:
            raise ZdrojNedostupny()
        return ((r.cislo_izby, r.od, r.do, meno) == (o.izba, o.od, o.do, o.meno)
                and r.typ_izby.casefold() == o.typ_izby.casefold())

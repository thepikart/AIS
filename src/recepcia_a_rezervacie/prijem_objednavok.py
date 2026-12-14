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
from .uloziste import UlozisteRezervaciiNedostupne

# Polia DO-ExternaObjednavka; pri textoch najväčšia dĺžka po orezaní (DEC-16).
LIMITY = {"cisloObjednavky": 100, "izba": 10, "typIzby": 100, "menoHosta": 200}
POLIA = tuple(LIMITY) + ("od", "do")
_DATUM = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


class NeplatnaObjednavka(Exception):
    pass


class KonfliktObjednavky(Exception):
    dovod = ""


class RozdielnyObsahObjednavky(KonfliktObjednavky):
    dovod = "RozdielnyObsahObjednavky"


class PrekrytieRezervacie(KonfliktObjednavky):
    dovod = "PrekrytieRezervacie"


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
    return o


class PrijemObjednavokSluzba:
    def __init__(self, uloziste, profily, hodiny=lambda: datetime.now(timezone.utc)):
        self._uloziste = uloziste
        self._profily = profily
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
            if any(r.cislo_izby == o.izba and r.stav in (REZERVOVANA, UBYTOVANA) and r.od <= o.do and r.do >= o.od
                   for r in rezervacie):
                raise PrekrytieRezervacie("Izba je v požadovanom období už rezervovaná.")
            id_hosta = uuid.uuid4().hex
            r = Rezervacia(uuid.uuid4().hex, o.izba, o.od, o.do, id_hosta, typ_izby=o.typ_izby,
                           kanal=kanal, cislo_objednavky=o.cislo, prijata_kedy=kedy)
            try:
                self._profily.pridat(id_hosta, o.meno)   # nový profil pre každú rezerváciu (DEC-22)
            except Exception as e:                       # bez profilu nevznikne ani rezervácia
                raise UlozisteRezervaciiNedostupne() from e
            nova.append(r)
            return r

        r = self._uloziste.prijat(rozhodni)
        return PrijataObjednavka(r.id_rezervacie, r.stav, bool(nova))

    def _rovnaky_obsah(self, r, o) -> bool:
        """DEC-21: typ izby bez ohľadu na veľkosť písmen, ostatné údaje presne."""
        try:
            meno = self._profily.meno(r.host)
        except Exception as e:
            raise UlozisteRezervaciiNedostupne() from e
        if meno is None:
            raise UlozisteRezervaciiNedostupne()
        return ((r.cislo_izby, r.od, r.do, meno) == (o.izba, o.od, o.do, o.meno)
                and r.typ_izby.casefold() == o.typ_izby.casefold())

"""AS-VyhladavanieRezervacii (INT-007, vyhladavanie-rezervacii 0.1.0): vyhľadanie rezervácií podľa kritérií.

Iba čítanie (BR-020): nemení DO-ZaznamRezervacie ani DO-ProfilHosta, nepoužíva stav izby a nezávisí od AC-UdrzbaAServis.
Vyhľadávanie ani jeho kritériá sa nezaznamenávajú (DEC-10, BR-023); modul nepoužíva logovanie.
Poradie kontrol: oprávnenie (403) -> vstup (400) -> vyhľadanie (503 pri nedostupnom úložisku).
"""
import unicodedata
from datetime import date
from typing import NamedTuple, Optional

from .domena import STAVY_REZERVACIE
from .sluzby import NeplatnyVstup, _datum, _over_rolu
from .uloziste import UlozisteProfilovHosta, UlozisteRezervacii


class ProfilHostaChyba(Exception):
    """Rezervácia odkazuje na neexistujúci profil hosťa: porušená integrita dát (BR-024), vyhľadávanie zlyhá (503)."""


class NajdenaRezervacia(NamedTuple):
    id_rezervacie: str
    cislo_izby: str
    od: date
    do: date
    stav: str
    meno_hosta: Optional[str]


def normalizuj(text: str) -> str:
    """Zhoda bez ohľadu na veľkosť písmen a diakritiku (BR-019)."""
    rozlozene = unicodedata.normalize("NFKD", text)
    return "".join(z for z in rozlozene if not unicodedata.combining(z)).casefold()


class VyhladavanieRezervaciiSluzba:
    def __init__(self, uloziste: UlozisteRezervacii, profily: UlozisteProfilovHosta):
        self._uloziste = uloziste
        self._profily = profily

    def vyhladat(self, rola, id_rezervacie: Optional[str] = None, cislo_izby: Optional[str] = None,
                 od_text: Optional[str] = None, do_text: Optional[str] = None, stav: Optional[str] = None,
                 meno_hosta: Optional[str] = None) -> list:
        _over_rolu(rola)
        for nazov, hodnota in (("idRezervacie", id_rezervacie), ("cisloIzby", cislo_izby),
                               ("menoHosta", meno_hosta)):
            if hodnota == "":
                raise NeplatnyVstup(f"Kritérium {nazov} nesmie byť prázdne.")
        if stav is not None and stav not in STAVY_REZERVACIE:
            raise NeplatnyVstup("Kritérium stav nie je platný stav rezervácie.")
        if (od_text is None) != (do_text is None):
            raise NeplatnyVstup("Obdobie sa zadáva dvojicou od a do.")
        od = do = None
        if od_text is not None:
            od, do = _datum(od_text, "od"), _datum(do_text, "do")
            if od > do:
                raise NeplatnyVstup("Začiatok obdobia nesmie byť po konci (BR-021).")
        if all(k is None for k in (id_rezervacie, cislo_izby, od, stav, meno_hosta)):
            raise NeplatnyVstup("Zadajte aspoň jedno kritérium (BR-021).")

        hladane_meno = normalizuj(meno_hosta) if meno_hosta is not None else None
        najdene = []
        for r in self._uloziste.zoznam():
            if id_rezervacie is not None and r.id_rezervacie != id_rezervacie:
                continue
            if cislo_izby is not None and r.cislo_izby != cislo_izby:
                continue
            if stav is not None and r.stav != stav:
                continue
            if od is not None and not (r.od <= do and r.do >= od):   # prekrytie obdobia (BR-021)
                continue
            meno = self._profily.meno(r.host)
            if meno is None:
                raise ProfilHostaChyba(f"Rezervácia {r.id_rezervacie} odkazuje na neexistujúci profil hosťa (BR-024).")
            if hladane_meno is not None and hladane_meno not in normalizuj(meno):
                continue
            najdene.append((r, meno))
        najdene.sort(key=lambda p: (p[0].od, p[0].id_rezervacie))   # BR-022
        return [NajdenaRezervacia(r.id_rezervacie, r.cislo_izby, r.od, r.do, r.stav, meno) for r, meno in najdene]

"""precitatRezervaciuPreFakturaciu (fakturacia-zdroje 0.1.0, INT-012): iba čítanie jednej rezervácie a mena hosťa.

Bez vlastnej kontroly roly; volá ho iba fakturácia po kontrole roly na INT-010 (approved N3).
"""
from datetime import date
from typing import NamedTuple, Optional


class RezervaciaPreFakturaciu(NamedTuple):
    id_rezervacie: str
    izba: str
    typ_izby: Optional[str]
    od: date
    do: date
    stav: str
    meno_hosta: Optional[str]


class RezervaciaPreFakturaciuSluzba:
    def __init__(self, uloziste, profily):
        self._uloziste = uloziste
        self._profily = profily

    def precitat(self, id_rezervacie) -> Optional[RezervaciaPreFakturaciu]:
        r = self._uloziste.najst(id_rezervacie)
        if r is None:
            return None
        return RezervaciaPreFakturaciu(r.id_rezervacie, r.cislo_izby, r.typ_izby, r.od, r.do, r.stav,
                                       self._profily.meno(r.host))

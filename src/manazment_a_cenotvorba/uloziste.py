"""Úložisko DO-CennikATarify: in-memory implementácia (ADR-004, DEC-4)."""
import threading

from .domena import CennikNenajdeny


class UlozisteCennikovNedostupne(Exception):
    pass


class PametoveUlozisteCennikov:
    def __init__(self):
        self._cenniky = {}
        self._zamok = threading.Lock()

    def pridat(self, cennik):
        with self._zamok:
            self._cenniky[cennik.id_cennika] = cennik

    def najst(self, id_cennika):
        with self._zamok:
            return self._najst(id_cennika)

    def zoznam(self):
        with self._zamok:
            return list(self._cenniky.values())

    def upravit(self, id_cennika, zmena):
        """Atomicky: zmena(cennik, vsetky) vráti nový cenník; výnimka nič nezmení (BR-029, BR-031)."""
        with self._zamok:
            novy = zmena(self._najst(id_cennika), list(self._cenniky.values()))
            self._cenniky[id_cennika] = novy
            return novy

    def zmazat(self, id_cennika, kontrola):
        with self._zamok:
            kontrola(self._najst(id_cennika))
            del self._cenniky[id_cennika]

    def _najst(self, id_cennika):
        if id_cennika not in self._cenniky:
            raise CennikNenajdeny("Cenník neexistuje.")
        return self._cenniky[id_cennika]

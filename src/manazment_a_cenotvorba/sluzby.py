"""AS-SpravaCennikovAOptimalizaciaCien (INT-008, INT-009): správa a čítanie cenníkov.

Poradie kontrol (BR-033): 403, 400, 404, 409; 401 rieši rozhranie. Optimalizácia cien je mimo rozsahu (DEC-10).
"""
import uuid
from dataclasses import replace
from datetime import datetime, timezone

from .uloziste import UlozisteCennikovNedostupne
from .domena import (AKTIVNY, KONCEPT, ROLA_MANAZER, ROLA_UCTOVNIK, Cennik, NeopravnenyPristup, over_udaje,
                     vyzaduj_bez_prekrytia, vyzaduj_stav)


class ZdrojNedostupny(Exception):
    """Cenníky sa nedajú prečítať (ota-zdroje, INT-018, 503)."""


class SpravaCennikovSluzba:
    def __init__(self, uloziste, hodiny=lambda: datetime.now(timezone.utc)):
        self._uloziste = uloziste
        self._hodiny = hodiny

    @staticmethod
    def _smie_citat(rola):
        if rola not in (ROLA_MANAZER, ROLA_UCTOVNIK):
            raise NeopravnenyPristup("Na čítanie cenníkov nemáte oprávnenie.")

    @staticmethod
    def _smie_menit(rola):
        if rola != ROLA_MANAZER:
            raise NeopravnenyPristup("Na zmenu cenníkov nemáte oprávnenie.")

    def zoznam(self, rola):
        self._smie_citat(rola)
        return sorted(self._uloziste.zoznam(), key=lambda c: (c.udaje.od, c.id_cennika))   # BR-032

    def aktivne_cenniky(self):
        """precitatAktivneCenniky (INT-018): iba čítanie bez roly; volá ho iba AC-IntegracnaBrana (BR-059).
        Vracia iba názov, obdobie a tarify; aktívne cenníky sa neprekrývajú, preto stačí poradie podľa od."""
        try:
            cenniky = self._uloziste.zoznam()
        except UlozisteCennikovNedostupne as e:
            raise ZdrojNedostupny() from e
        return sorted((c.udaje for c in cenniky if c.stav == AKTIVNY), key=lambda u: u.od)

    def zobrazit(self, rola, id_cennika):
        self._smie_citat(rola)
        return self._uloziste.najst(id_cennika)

    def vytvorit(self, rola, data):
        self._smie_menit(rola)
        cennik = Cennik(uuid.uuid4().hex, over_udaje(data), KONCEPT, rola, self._hodiny())
        self._uloziste.pridat(cennik)
        return cennik

    def upravit(self, rola, id_cennika, data):
        self._smie_menit(rola)
        udaje = over_udaje(data)

        def zmena(cennik, _):
            vyzaduj_stav(cennik, KONCEPT)
            return replace(cennik, udaje=udaje, zmenil=rola, zmenene_kedy=self._hodiny())

        return self._uloziste.upravit(id_cennika, zmena)

    def zmazat(self, rola, id_cennika):
        self._smie_menit(rola)
        self._uloziste.zmazat(id_cennika, lambda c: vyzaduj_stav(c, KONCEPT))

    def aktivovat(self, rola, id_cennika):
        self._smie_menit(rola)

        def zmena(cennik, vsetky):
            vyzaduj_stav(cennik, KONCEPT)
            vyzaduj_bez_prekrytia(cennik, vsetky)
            return replace(cennik, stav=AKTIVNY, zmenil=rola, zmenene_kedy=self._hodiny())

        return self._uloziste.upravit(id_cennika, zmena)

    def deaktivovat(self, rola, id_cennika):
        self._smie_menit(rola)

        def zmena(cennik, _):
            vyzaduj_stav(cennik, AKTIVNY)
            return replace(cennik, stav=KONCEPT, zmenil=rola, zmenene_kedy=self._hodiny())

        return self._uloziste.upravit(id_cennika, zmena)

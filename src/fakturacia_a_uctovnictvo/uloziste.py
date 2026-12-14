"""Úložiská DO-UctovnyDoklad a DO-BankovaTransakcia: in-memory implementácia (ADR-004).

Faktúry sa nemenia ani nemažú (BR-038); transakcie sa nemažú (LC-DO-BankovaTransakcia).
"""
import threading
from dataclasses import replace
from datetime import timezone

from .domena import FAKTURA_EXISTUJE, FakturaNenajdena, Konflikt
from .parovanie import AUTOMATICKE, NESPAROVANA, RUCNE, SPAROVANA, TransakciaNenajdena


class UlozisteFakturNedostupne(Exception):
    pass


def _existuje():
    return Konflikt(FAKTURA_EXISTUJE, "Pre rezerváciu už existuje faktúra.")


class PametoveUlozisteFaktur:
    def __init__(self):
        self._faktury = {}
        self._poradia = {}
        self._zamok = threading.Lock()

    def over_ze_neexistuje(self, id_rezervacie):
        with self._zamok:
            if any(f.id_rezervacie == id_rezervacie for f in self._faktury.values()):
                raise _existuje()

    def vystavit(self, id_rezervacie, hodiny, zostav):
        """Atomicky: jedna faktúra na rezerváciu (BR-034) a ročný rad bez medzier (BR-040).

        Číslo sa spotrebuje iba po úspešnom uložení; zostav(cislo, kedy) vráti faktúru.
        """
        with self._zamok:
            if any(f.id_rezervacie == id_rezervacie for f in self._faktury.values()):
                raise _existuje()
            kedy = hodiny()
            rok = kedy.astimezone(timezone.utc).year
            poradie = self._poradia.get(rok, 0) + 1
            faktura = zostav(f"{rok:04d}-{poradie:04d}", kedy)
            self._faktury[faktura.cislo_faktury] = faktura
            self._poradia[rok] = poradie
            return faktura

    def najst(self, cislo_faktury):
        with self._zamok:
            if cislo_faktury not in self._faktury:
                raise FakturaNenajdena("Faktúra neexistuje.")
            return self._faktury[cislo_faktury]

    def zoznam(self):
        with self._zamok:
            return list(self._faktury.values())


class UlozisteTransakciiNedostupne(Exception):
    pass


class PametoveUlozisteTransakcii:
    def __init__(self):
        self._transakcie = {}
        self._zamok = threading.Lock()

    def _sparovane_faktury(self):
        return {t.cislo_faktury for t in self._transakcie.values() if t.stav == SPAROVANA}

    def pridat_a_sparovat(self, kandidati, faktury):
        """Atomicky uloží nové transakcie (BR-045) a iba tie spáruje (BR-047, BR-048, BR-050).

        Vráti (pocet_novych, pocet_sparovanych).
        """
        with self._zamok:
            nove = {}
            for t in kandidati:
                if t.id_transakcie not in self._transakcie:
                    nove.setdefault(t.id_transakcie, t)
            podla_symbolu = {f.cislo_faktury.replace("-", ""): f for f in faktury}
            obsadene = self._sparovane_faktury()
            sparovanych = 0
            for t in sorted(nove.values(), key=lambda t: (t.datum, t.id_transakcie)):
                f = podla_symbolu.get(t.variabilny_symbol)
                if f is None or f.cislo_faktury in obsadene or f.suma_spolu != t.suma:
                    continue
                nove[t.id_transakcie] = replace(t, stav=SPAROVANA, cislo_faktury=f.cislo_faktury,
                                                sposob_parovania=AUTOMATICKE)
                obsadene.add(f.cislo_faktury)
                sparovanych += 1
            self._transakcie.update(nove)
            return len(nove), sparovanych

    def _najst(self, id_transakcie):
        if id_transakcie not in self._transakcie:
            raise TransakciaNenajdena("Transakcia neexistuje.")
        return self._transakcie[id_transakcie]

    def najst(self, id_transakcie):
        with self._zamok:
            return self._najst(id_transakcie)

    def zoznam(self):
        with self._zamok:
            return list(self._transakcie.values())

    def sparovat(self, id_transakcie, faktura, kto, hodiny):
        with self._zamok:
            t = self._najst(id_transakcie)
            if t.stav == SPAROVANA:
                raise Konflikt("TransakciaUzSparovana", "Transakcia je už spárovaná.")
            if faktura.cislo_faktury in self._sparovane_faktury():
                raise Konflikt("FakturaUzSparovana", "Faktúra už má spárovanú transakciu.")
            if t.suma != faktura.suma_spolu:
                raise Konflikt("SumaNesedi", "Suma transakcie sa nerovná sume faktúry.")
            novy = replace(t, stav=SPAROVANA, cislo_faktury=faktura.cislo_faktury, sposob_parovania=RUCNE,
                           zmenil=kto, zmenene_kedy=hodiny())
            self._transakcie[id_transakcie] = novy
            return novy

    def zrusit(self, id_transakcie, kto, hodiny):
        with self._zamok:
            t = self._najst(id_transakcie)
            if t.stav != SPAROVANA:
                raise Konflikt("TransakciaNesparovana", "Transakcia nie je spárovaná.")
            novy = replace(t, stav=NESPAROVANA, cislo_faktury=None, sposob_parovania=None,
                           zmenil=kto, zmenene_kedy=hodiny())
            self._transakcie[id_transakcie] = novy
            return novy

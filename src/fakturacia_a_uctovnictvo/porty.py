"""Porty čítania údajov iných komponentov (INT-011, INT-012, INT-013; ADR-007): iba čítanie.

Komponent nezávisí priamo od vlastníkov údajov; adaptéry poskytuje AC-HotelovaAplikacia (ako pri INT-006).
Každá metóda môže vyvolať ZdrojNedostupny.
"""
from abc import ABC, abstractmethod
from datetime import date
from typing import NamedTuple


class ZdrojNedostupny(Exception):
    """Zdroj údajov je dočasne nedostupný (QR-017)."""


class CennikNaOcenenie(NamedTuple):
    stav: str
    od: date
    do: date
    tarify: tuple          # dvojice (typIzby, cenaZaNoc: Decimal)


class CitanieRezervacie(ABC):
    @abstractmethod
    def precitat(self, id_rezervacie):
        """Vráti rezerváciu (id_rezervacie, izba, typ_izby, od, do, stav, meno_hosta) alebo None."""


class CitanieCennikov(ABC):
    @abstractmethod
    def cenniky(self):
        """Všetky cenníky ako CennikNaOcenenie."""


class CitanieSpotreby(ABC):
    @abstractmethod
    def listky(self, id_rezervacie):
        """Konzumné lístky (nazov_polozky, mnozstvo, jednotkova_cena); prázdny zoznam nie je chyba."""


class BankovySystemNedostupny(ZdrojNedostupny):
    """Bankový systém je dočasne nedostupný alebo jeho odpoveď sa nedá prečítať (QR-020, N9)."""


class PlatbaZBanky(NamedTuple):
    """Jedna platba tak, ako ju vrátila banka (bankovy-system 0.1.0); platnosť posudzuje komponent."""
    id_transakcie: str
    datum: str
    suma: object           # kladná = prichádzajúca, záporná = odchádzajúca
    mena: str
    variabilny_symbol: str
    platitel: str


class CitanieBankovychTransakcii(ABC):
    @abstractmethod
    def nacitat(self):
        """Všetky platby bankového výpisu ako zoznam PlatbaZBanky (INT-015, ADR-008)."""

"""Porty komponentu: čítanie údajov iných komponentov (INT-011..013; ADR-007), banka a štátny portál (ADR-011).

Komponent nezávisí priamo od vlastníkov údajov; adaptéry poskytuje AC-HotelovaAplikacia (ako pri INT-006).
Každá metóda môže vyvolať ZdrojNedostupny.
"""
from abc import ABC, abstractmethod
from datetime import date, datetime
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
        """Všetky platby bankového výpisu ako zoznam PlatbaZBanky (INT-015, ADR-009)."""


class PortalNedostupny(ZdrojNedostupny):
    """Portál je nedostupný, neodpovedal alebo sa jeho odpoveď nedá prečítať (QR-025, N7)."""


class EFaktura(NamedTuple):
    """DO-DanovyVykaz: iba tieto údaje z faktúry opúšťajú hotel (BR-064); neukladá sa (DEC-9)."""
    cislo_faktury: str
    vystavene_kedy: datetime
    meno_hosta: str
    od: date
    do: date
    polozky_ubytovania: tuple      # PolozkaUbytovania
    polozky_spotreby: tuple        # PolozkaSpotreby
    suma_spolu: object


class OdpovedPortalu(NamedTuple):
    vysledok: str                  # "Prijata" alebo "Odmietnuta"
    dovod: str                     # neprázdny iba pri "Odmietnuta", inak None


class OdoslanieEFaktury(ABC):
    @abstractmethod
    def odoslat(self, e_faktura):
        """Synchrónne odošle EFaktura na štátny portál a vráti OdpovedPortalu (INT-020, DEC-8)."""

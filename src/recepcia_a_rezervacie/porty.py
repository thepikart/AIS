"""Port stavu izby: čítanie (INT-006, ADR-006) a zápis po check-oute (INT-022, ADR-014).
DO-StavIzby zapisuje iba AC-UdrzbaAServis; recepcia ho o zápis iba žiada.

Komponent AC-RecepciaARezervacie nezávisí od AC-UdrzbaAServis priamo; adaptér poskytuje AC-HotelovaAplikacia.
"""
from abc import ABC, abstractmethod

V_UDRZBE = "VUdrzbe"   # hodnoty DO-StavIzby.stav z approved contractu stav-izby
NA_UPRATANIE = "NaUpratanie"


class StavIzbNedostupny(Exception):
    """Stav izieb je dočasne nedostupný (QR-006, DEC-15)."""


class CitanieStavuIzieb(ABC):
    @abstractmethod
    def stav(self, cislo_izby: str) -> str:
        """Aktuálny stav jednej izby (izba bez záznamu je Pripravena); môže vyvolať StavIzbNedostupny."""

    @abstractmethod
    def zapisat_na_upratanie(self, cislo_izby: str) -> None:
        """Po check-oute (BR-074); môže vyvolať StavIzbNedostupny."""

    @abstractmethod
    def stavy(self) -> dict:
        """Izby so zaznamenaným stavom: {cislo_izby: stav}; môže vyvolať StavIzbNedostupny."""

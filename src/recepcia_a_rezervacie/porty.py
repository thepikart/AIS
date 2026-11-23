"""Port čítania stavu izby (INT-006, ADR-006): iba čítanie, DO-StavIzby mení iba AC-UdrzbaAServis.

Komponent AC-RecepciaARezervacie nezávisí od AC-UdrzbaAServis priamo; adaptér poskytuje AC-HotelovaAplikacia.
"""
from abc import ABC, abstractmethod

V_UDRZBE = "VUdrzbe"   # hodnota DO-StavIzby.stav z approved contractu stav-izby


class StavIzbNedostupny(Exception):
    """Stav izieb je dočasne nedostupný (QR-006, DEC-15)."""


class CitanieStavuIzieb(ABC):
    @abstractmethod
    def stav(self, cislo_izby: str) -> str:
        """Aktuálny stav jednej izby (izba bez záznamu je Pripravena); môže vyvolať StavIzbNedostupny."""

    @abstractmethod
    def stavy(self) -> dict:
        """Izby so zaznamenaným stavom: {cislo_izby: stav}; môže vyvolať StavIzbNedostupny."""

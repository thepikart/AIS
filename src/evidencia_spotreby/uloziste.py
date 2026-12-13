"""Úložisko DO-KonzumnyListok: in-memory implementácia (ADR-004).

Lístky vznikajú mimo tohto Requirementu (DEC-9); `pridat` slúži iba na vloženie existujúcich údajov.
Hodnoty sa uchovávajú tak, ako prišli; ich platnosť posudzuje fakturácia (BR-041).
"""
import threading
from typing import NamedTuple


class UlozisteSpotrebyNedostupne(Exception):
    pass


class KonzumnyListok(NamedTuple):
    id_rezervacie: str
    nazov_polozky: object
    mnozstvo: object
    jednotkova_cena: object


class PametoveUlozisteSpotreby:
    def __init__(self):
        self._listky = []
        self._zamok = threading.Lock()

    def pridat(self, listok):
        with self._zamok:
            self._listky.append(listok)

    def pre_rezervaciu(self, id_rezervacie):
        with self._zamok:
            return [x for x in self._listky if x.id_rezervacie == id_rezervacie]

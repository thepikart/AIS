"""ACOL-AktualnyStavIzieb (ADR-014): stav izby od AC-UdrzbaAServis a obsadenosť od AC-RecepciaARezervacie.

Nič neukladá. Každá operácia vracia dvojice (StavIzby, obsadena); oprávnenie overuje služba údržby.
"""
from udrzba_a_servis.domena import stav_izby_bez_zaznamu


class AktualnyStavIzieb:
    def __init__(self, stav_izieb, obsadene):
        self._izby = stav_izieb     # AS-RealTimeStavIzieb
        self._obsadene = obsadene   # INT-023

    def zobrazit(self, rola, cislo_izby):
        stav = self._izby.zobrazit(rola, cislo_izby)
        return stav, cislo_izby in self._obsadene.obsadene_izby()

    def zoznam(self, rola) -> list:
        zaznamy = self._izby.zoznam(rola)
        obsadene = self._obsadene.obsadene_izby()
        bez_zaznamu = obsadene - {s.cislo for s in zaznamy}      # BR-076
        return ([(s, s.cislo in obsadene) for s in zaznamy]
                + [(stav_izby_bez_zaznamu(c), True) for c in sorted(bez_zaznamu)])

    def zaznamenat(self, rola, cislo_izby, data):
        self._izby.over_zapis(rola, cislo_izby, data)
        obsadene = self._obsadene.obsadene_izby()   # pred zápisom, aby 503 nič nezmenilo
        return self._izby.zaznamenat(rola, cislo_izby, data), cislo_izby in obsadene

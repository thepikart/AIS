"""AS-AutomatickaFakturacia (INT-010): vystavenie, zoznam a detail faktúr.

Poradie kontrol (BR-044, approved N2): 403, 400, rezervácia (404), stav a existujúca faktúra (409), čítanie
cenníkov a spotreby (503), údaje (409); 401 rieši rozhranie. Čítanie faktúr sa nezaznamenáva (QR-016).
"""
from datetime import datetime, timezone

from .domena import (CHYBA_UDAJA, NIE_JE_ODHLASENA, ODHLASENA, ROLA_UCTOVNIK, Faktura, Konflikt, NeopravnenyPristup,
                     NeplatnyVstup, RezervaciaNenajdena, ocen_pobyt, over_spotrebu)


class FakturaciaSluzba:
    def __init__(self, uloziste, rezervacie, cenniky, spotreba, hodiny=lambda: datetime.now(timezone.utc)):
        self._uloziste = uloziste
        self._rezervacie = rezervacie    # INT-012
        self._cenniky = cenniky          # INT-011
        self._spotreba = spotreba        # INT-013
        self._hodiny = hodiny

    @staticmethod
    def _over_rolu(rola):
        if rola != ROLA_UCTOVNIK:
            raise NeopravnenyPristup("Na faktúry nemáte oprávnenie.")

    def vystavit(self, rola, data):
        self._over_rolu(rola)
        if (not isinstance(data, dict) or set(data) != {"idRezervacie"}
                or not isinstance(data["idRezervacie"], str) or not data["idRezervacie"].strip()):
            raise NeplatnyVstup("Očakáva sa práve pole idRezervacie.")
        r = self._rezervacie.precitat(data["idRezervacie"])
        if r is None:
            raise RezervaciaNenajdena("Rezervácia neexistuje.")
        if r.stav != ODHLASENA:
            raise Konflikt(NIE_JE_ODHLASENA, f"Rezervácia je v stave {r.stav}, nie Odhlasena.")
        self._uloziste.over_ze_neexistuje(r.id_rezervacie)
        cenniky = self._cenniky.cenniky()
        listky = self._spotreba.listky(r.id_rezervacie)

        ubytovanie, problemy = ocen_pobyt(r.typ_izby, r.od, r.do, cenniky)
        spotreba, chyby_spotreby = over_spotrebu(listky)
        if r.meno_hosta is None or not r.meno_hosta.strip():
            problemy.insert(0, {"udaj": "menoHosta", "problem": "Chyba"})
        problemy += chyby_spotreby
        if problemy:
            nazvy = ", ".join(dict.fromkeys(p["udaj"] for p in problemy))
            if any(p["udaj"] == "cenaZaNoc" for p in problemy):
                nazvy += f" (cena za noc pre typ izby {r.typ_izby.strip()})"      # SC-135
            raise Konflikt(CHYBA_UDAJA, f"Chýbajúce alebo neplatné údaje: {nazvy}.", problemy)

        return self._uloziste.vystavit(r.id_rezervacie, self._hodiny, lambda cislo, kedy: Faktura(
            cislo, kedy, rola, r.id_rezervacie, r.meno_hosta, r.izba, r.od, r.do, ubytovanie, spotreba))

    def zoznam(self, rola):
        self._over_rolu(rola)
        return sorted(self._uloziste.zoznam(), key=lambda f: (f.vystavene_kedy, f.cislo_faktury))   # BR-043

    def zobrazit(self, rola, cislo_faktury):
        self._over_rolu(rola)
        return self._uloziste.najst(cislo_faktury)

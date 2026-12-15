"""DO-ZaznamRezervacie a jeho lifecycle (LC-DO-ZaznamRezervacie).

Rules: BR-012 (príznaky dňa), BR-014 (povolené prechody), BR-016 (iba posledná zmena: rola a čas).
Rezervácie z objednávok OTA vytvára prijem_objednavok.py (R-RESTAPIRozhranie); zadanie rezervácie recepčným
je samostatná zmena. Údaje hosťa sa len uchovávajú (BR-013).
"""
from datetime import date, datetime
from typing import Optional

ROLA_RECEPCNY = "ACT-Recepcny"

REZERVOVANA = "Rezervovana"
UBYTOVANA = "Ubytovana"
ODHLASENA = "Odhlasena"
STAVY_REZERVACIE = (REZERVOVANA, UBYTOVANA, ODHLASENA)

# Jediné povolené prechody (BR-014); Odhlasena je koncový stav.
PRECHODY = {REZERVOVANA: UBYTOVANA, UBYTOVANA: ODHLASENA}


class ZamietnutyZapis(Exception):
    """Zápis je zamietnutý a stav rezervácie sa nezmenil (409)."""
    dovod = ""


class NeplatnyPrechodRezervacie(ZamietnutyZapis):
    """Prechod nie je podľa lifecycle povolený, opakovaný zápis alebo prehraný súbeh (BR-014, BR-018)."""
    dovod = "NeplatnyPrechodRezervacie"


class IzbaVUdrzbe(ZamietnutyZapis):
    """Check-in do izby so stavom VUdrzbe (BR-015)."""
    dovod = "IzbaVUdrzbe"


class IzbaNaUpratanie(ZamietnutyZapis):
    """Check-in do izby so stavom NaUpratanie (BR-077)."""
    dovod = "IzbaNaUpratanie"


class Rezervacia:
    def __init__(self, id_rezervacie: str, cislo_izby: str, od: date, do: date, host: str,
                 stav: str = REZERVOVANA, zmenil: Optional[str] = None, zmenene_kedy: Optional[datetime] = None,
                 typ_izby: Optional[str] = None, kanal: Optional[str] = None,
                 cislo_objednavky: Optional[str] = None, prijata_kedy: Optional[datetime] = None):
        if stav not in STAVY_REZERVACIE or do < od:
            raise ValueError("Neplatná rezervácia.")
        self.id_rezervacie = id_rezervacie
        self.cislo_izby = cislo_izby
        self.od = od
        self.do = do
        self.host = host            # referencia na DO-ProfilHosta; nikdy sa nevracia (BR-013)
        self.stav = stav
        self.zmenil = zmenil
        self.zmenene_kedy = zmenene_kedy
        self.typ_izby = typ_izby    # chýbajúcu hodnotu posudzuje fakturácia (BR-036)
        self.kanal = kanal                          # iba pri rezervácii z OTA (R-RESTAPIRozhranie DEC-9)
        self.cislo_objednavky = cislo_objednavky    # jedinečné v rámci kanála (BR-057)
        self.prijata_kedy = prijata_kedy

    def zasahuje(self, den: date) -> bool:
        return self.od <= den <= self.do

    def _prechod(self, cielovy: str, kym: str, kedy: datetime) -> None:
        if PRECHODY.get(self.stav) != cielovy:
            raise NeplatnyPrechodRezervacie(f"Prechod zo stavu {self.stav} do stavu {cielovy} nie je povolený.")
        self.stav = cielovy
        self.zmenil = kym
        self.zmenene_kedy = kedy

    def check_in(self, kym: str, kedy: datetime) -> None:
        """Rezervovana -> Ubytovana; pri chybe sa nič nezmení."""
        self._prechod(UBYTOVANA, kym, kedy)

    def check_out(self, kym: str, kedy: datetime) -> None:
        """Ubytovana -> Odhlasena; pri chybe sa nič nezmení."""
        self._prechod(ODHLASENA, kym, kedy)


def priznaky_dna(rezervacie, den: date, blokovana: bool) -> tuple:
    """BR-012: (rezervovana, obsadena, blokovana); platiť môže viac príznakov naraz, Odhlasena nepočíta."""
    rezervovana = any(r.stav == REZERVOVANA and r.zasahuje(den) for r in rezervacie)
    obsadena = any(r.stav == UBYTOVANA and r.zasahuje(den) for r in rezervacie)
    return rezervovana, obsadena, blokovana

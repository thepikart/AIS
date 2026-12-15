"""Seeder ukážkových údajov (ADR-013). Všetky mená a údaje sú vymyslené; dátumy sa počítajú od dneška.

Rezervácie, profily hostí a konzumné lístky sa vkladajú do úložísk, lebo na ich vytvorenie používateľom
neexistuje operácia. Ostatné údaje vznikajú cez služby komponentov, takže platia ich pravidlá.
"""
import json
from datetime import datetime, timedelta, timezone

from evidencia_spotreby.uloziste import KonzumnyListok
from fakturacia_a_uctovnictvo.porty import PlatbaZBanky
from recepcia_a_rezervacie.domena import ODHLASENA, REZERVOVANA, UBYTOVANA, Rezervacia

RECEPCNY = "ACT-Recepcny"
UDRZBA = "ACT-PracovnikUdrzby"
MANAZER = "ROLE-HotelovyManazer"
UCTOVNIK = "ROLE-UctovnikFinancnyPracovnik"

JEDNA, DVOJ = "Jednolôžková", "Dvojlôžková"


def naplnit(a, dnes=None):
    dnes = dnes or datetime.now(timezone.utc).date()

    def den(posun):
        return dnes + timedelta(days=posun)

    def rezervacia(cislo, izba, od, do, meno, stav, typ=DVOJ):
        a.profily.pridat(f"UKAZKA-HOST-{cislo}", meno)
        a.rezervacie.pridat(Rezervacia(cislo, izba, den(od), den(do), f"UKAZKA-HOST-{cislo}", stav, typ_izby=typ))

    rezervacia("REZ-1001", "101", 0, 3, "Anna Vzorová", REZERVOVANA)             # na check-in
    rezervacia("REZ-1002", "102", -2, 1, "Boris Skúšobný", UBYTOVANA)            # na check-out
    rezervacia("REZ-1003", "103", 2, 5, "Cecília Ukážková", REZERVOVANA, JEDNA)  # izba v údržbe
    rezervacia("REZ-1004", "201", 7, 10, "Dávid Príklad", REZERVOVANA)
    for cislo, izba, meno in (("REZ-0901", "104", "Eva Testová"), ("REZ-0902", "105", "Filip Vzor"),
                              ("REZ-0903", "202", "Gabriela Modelová"), ("REZ-0904", "203", "Henrich Demo")):
        rezervacia(cislo, izba, -6, -3, meno, ODHLASENA)
        a.spotreba.pridat(KonzumnyListok(cislo, "Obed", 2, 12.5))
        a.spotreba.pridat(KonzumnyListok(cislo, "Minibar", 1, 6))

    def cennik(nazov, od, do, jedna, dvoj):
        return a.cenniky.vytvorit(MANAZER, {"nazov": nazov, "od": od.isoformat(), "do": do.isoformat(), "polozky": [
            {"typIzby": JEDNA, "cenaZaNoc": jedna}, {"typIzby": DVOJ, "cenaZaNoc": dvoj}]})

    aktivny = cennik("Základný cenník", den(-365), den(365), 55, 80)
    a.cenniky.aktivovat(MANAZER, aktivny.id_cennika)
    cennik("Budúca sezóna (koncept)", den(366), den(730), 60, 90)

    for izba, stav in (("103", "VUdrzbe"), ("101", "VUdrzbe"), ("101", "Pripravena")):
        a.stav_izieb.zaznamenat(UDRZBA, izba, {"cielovyStav": stav})

    a.stav_izieb.zapisat_na_upratanie(RECEPCNY, "104")     # po odchode hosťa

    for izba, popis, stavy in (("101", "Netesní kohútik v kúpeľni", ()),
                               ("102", "Nefunguje klimatizácia", ("Prijata",)),
                               ("103", "Poškodená zásuvka", ("Prijata", "Vykonavana")),
                               ("201", "Vypálená žiarovka", ("Prijata", "Vykonavana", "Vyriesena"))):
        ticket = a.servisne.vytvorit(RECEPCNY, {"cisloIzby": izba, "popis": popis})
        for stav in stavy:
            a.ulohy.zmenit_stav(UDRZBA, ticket.id_ticketu, {"cielovyStav": stav})

    # Tri vystavené, neodoslané faktúry; REZ-0904 ostáva na vystavenie v rozhraní.
    faktury = [a.fakturacia.vystavit(UCTOVNIK, {"idRezervacie": c}) for c in ("REZ-0901", "REZ-0902", "REZ-0903")]

    def platba(id_transakcie, faktura, variabilny_symbol=None):
        a.banka.platby.append(PlatbaZBanky(
            id_transakcie, dnes.isoformat(), faktura.suma_spolu, "EUR",
            variabilny_symbol or faktura.cislo_faktury.replace("-", ""), faktura.meno_hosta))

    platba("TX-UKAZKA-1", faktura=faktury[0])                                   # spáruje sa automaticky
    platba("TX-UKAZKA-2", faktura=faktury[1], variabilny_symbol="99999999")     # na ručné spárovanie
    a.parovanie.nacitat(UCTOVNIK, b"")
    platba("TX-UKAZKA-3", faktura=faktury[2])                                   # príde pri ďalšom načítaní


def ukazkovy_it_ticket(sluzba):
    sluzba.vytvorit("ROLE-DevOpsCloudInzinier", json.dumps(
        {"ciel": "IntegracnaBrana", "popis": "Ukážka: pomalá odozva integračnej brány."}).encode("utf-8"))

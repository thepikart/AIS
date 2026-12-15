"""Podpora testov: HTTP server nad in-memory úložiskom a klient posielajúci hlavičku X-Role (profil)."""
import http.client
import json
import os
import sys
import threading
import unittest
from datetime import date, datetime, timezone
from typing import NamedTuple

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from evidencia_spotreby.sluzby import SpotrebaSluzba  # noqa: E402
from evidencia_spotreby.uloziste import (KonzumnyListok, PametoveUlozisteSpotreby,  # noqa: E402
                                         UlozisteSpotrebyNedostupne)
from fakturacia_a_uctovnictvo.e_faktury import EFakturaSluzba  # noqa: E402
from fakturacia_a_uctovnictvo.parovanie import ParovanieSluzba  # noqa: E402
from fakturacia_a_uctovnictvo.porty import PlatbaZBanky  # noqa: E402
from fakturacia_a_uctovnictvo.rozhranie_terminalu import RozhranieTerminalu  # noqa: E402
from fakturacia_a_uctovnictvo.sluzby import FakturaciaSluzba  # noqa: E402
from fakturacia_a_uctovnictvo.uloziste import (PametoveUlozisteFaktur,  # noqa: E402
                                               PametoveUlozisteTransakcii, UlozisteFakturNedostupne)
from hotelova_aplikacia.aktualny_stav_izieb import AktualnyStavIzieb  # noqa: E402
from hotelova_aplikacia.recepcne_rozhranie import RecepcneRozhranie, vytvor_server  # noqa: E402
from hotelova_aplikacia.vnutorne_volania import (CennikyPreFakturaciu, RezervaciaPreFakturaciu,  # noqa: E402
                                                 SpotrebaPreFakturaciu, StavIzbyOdUdrzby)
from integracna_brana.bankove_vypisy import BankoveVypisyCezBranu  # noqa: E402
from integracna_brana.e_faktury import EFakturyCezBranu  # noqa: E402
from integracna_brana.rest_api import OtaRozhranie, vytvor_server as vytvor_ota_server  # noqa: E402
from manazment_a_cenotvorba.sluzby import SpravaCennikovSluzba  # noqa: E402
from manazment_a_cenotvorba.uloziste import (PametoveUlozisteCennikov,  # noqa: E402
                                             UlozisteCennikovNedostupne)
from recepcia_a_rezervacie.domena import Rezervacia  # noqa: E402
from recepcia_a_rezervacie.prijem_objednavok import PrijemObjednavokSluzba  # noqa: E402
from recepcia_a_rezervacie.pre_fakturaciu import RezervaciaPreFakturaciuSluzba  # noqa: E402
from recepcia_a_rezervacie.sluzby import KalendarObsadenostiSluzba, ObsadeneIzbySluzba  # noqa: E402
from recepcia_a_rezervacie.uloziste import (PametoveUlozisteProfilovHosta,  # noqa: E402
                                            PametoveUlozisteRezervacii,
                                            UlozisteRezervaciiNedostupne)
from recepcia_a_rezervacie.vyhladavanie import VyhladavanieRezervaciiSluzba  # noqa: E402
from udrzba_a_servis.sluzby import (RealTimeStavIzbiebSluzba, ServisneTicketySluzba,  # noqa: E402
                                    SpravaUlohAPoziadaviekUdrzbySluzba)
from udrzba_a_servis.uloziste import (PametoveUloziste, PametoveUlozisteStavovIzieb,  # noqa: E402
                                      UlozisteNedostupne)

RECEPCNY = "ACT-Recepcny"
UDRZBA = "ACT-PracovnikUdrzby"
ZAKLAD = "/servisne-tickety"
ZAKLAD_IZIEB = "/stavy-izieb"
ZAKLAD_OBSADENOSTI = "/obsadenosti-izieb"
ZAKLAD_REZERVACII = "/rezervacie"
ZAKLAD_CENNIKOV = "/cenniky"
ZAKLAD_FAKTUR = "/faktury"
MANAZER = "ROLE-HotelovyManazer"
UCTOVNIK = "ROLE-UctovnikFinancnyPracovnik"
KLUC = "testovaci-kluc-1"
KLUC_2 = "testovaci-kluc-2"


class NespolahliveUloziste(PametoveUloziste):
    """Simuluje dočasnú nedostupnosť úložiska (QR-001)."""
    nedostupne = False

    def _kontrola(self):
        if self.nedostupne:
            raise UlozisteNedostupne()

    def pridat(self, ticket):
        self._kontrola()
        super().pridat(ticket)

    def najst(self, id_ticketu):
        self._kontrola()
        return super().najst(id_ticketu)

    def zoznam(self):
        self._kontrola()
        return super().zoznam()

    def upravit(self, id_ticketu, zmena):
        self._kontrola()
        return super().upravit(id_ticketu, zmena)


class NespolahliveUlozisteIzieb(PametoveUlozisteStavovIzieb):
    """Simuluje dočasnú nedostupnosť úložiska stavov izieb (QR-003)."""
    nedostupne = False

    def _kontrola(self):
        if self.nedostupne:
            raise UlozisteNedostupne()

    def najst(self, cislo):
        self._kontrola()
        return super().najst(cislo)

    def zoznam(self):
        self._kontrola()
        return super().zoznam()

    def zaznamenat(self, cislo, zmena):
        self._kontrola()
        return super().zaznamenat(cislo, zmena)


class NespolahliveUlozisteRezervacii(PametoveUlozisteRezervacii):
    """Simuluje dočasnú nedostupnosť úložiska rezervácií (QR-006)."""
    nedostupne = False

    def _kontrola(self):
        if self.nedostupne:
            raise UlozisteRezervaciiNedostupne()

    def pridat(self, rezervacia):
        super().pridat(rezervacia)   # vloženie testovacích dát

    def prijat(self, rozhodni):
        self._kontrola()
        return super().prijat(rozhodni)

    def najst(self, id_rezervacie):
        self._kontrola()
        return super().najst(id_rezervacie)

    def zoznam(self):
        self._kontrola()
        return super().zoznam()

    def upravit(self, id_rezervacie, zmena):
        self._kontrola()
        return super().upravit(id_rezervacie, zmena)


class NespolahliveUlozisteCennikov(PametoveUlozisteCennikov):
    """Simuluje dočasnú nedostupnosť úložiska cenníkov (QR-013)."""
    nedostupne = False

    def _kontrola(self):
        if self.nedostupne:
            raise UlozisteCennikovNedostupne()

    def pridat(self, cennik):
        self._kontrola()
        super().pridat(cennik)

    def najst(self, id_cennika):
        self._kontrola()
        return super().najst(id_cennika)

    def zoznam(self):
        self._kontrola()
        return super().zoznam()

    def upravit(self, id_cennika, zmena):
        self._kontrola()
        return super().upravit(id_cennika, zmena)

    def zmazat(self, id_cennika, kontrola):
        self._kontrola()
        super().zmazat(id_cennika, kontrola)


class NespolahliveUlozisteSpotreby(PametoveUlozisteSpotreby):
    """Simuluje dočasnú nedostupnosť zdroja spotreby (QR-017)."""
    nedostupne = False

    def pre_rezervaciu(self, id_rezervacie):
        if self.nedostupne:
            raise UlozisteSpotrebyNedostupne()
        return super().pre_rezervaciu(id_rezervacie)


class NespolahliveUlozisteFaktur(PametoveUlozisteFaktur):
    """Simuluje dočasnú nedostupnosť fakturácie (QR-017)."""
    nedostupne = False

    def _kontrola(self):
        if self.nedostupne:
            raise UlozisteFakturNedostupne()

    def over_ze_neexistuje(self, id_rezervacie):
        self._kontrola()
        super().over_ze_neexistuje(id_rezervacie)

    def vystavit(self, id_rezervacie, hodiny, zostav):
        self._kontrola()
        return super().vystavit(id_rezervacie, hodiny, zostav)

    def najst(self, cislo_faktury):
        self._kontrola()
        return super().najst(cislo_faktury)

    def zoznam(self):
        self._kontrola()
        return super().zoznam()


class NahradaBanky:
    """Náhrada bankového systému, z ktorého číta Integračná brána (ADR-009)."""
    nedostupne = False

    def __init__(self):
        self.platby = []

    def nacitat(self):
        if self.nedostupne:
            raise ConnectionError("banka neodpovedá")
        return list(self.platby)


class NahradaPortalu:
    """Náhrada štátneho portálu e-faktúr, na ktorý odosiela Integračná brána (ADR-011)."""
    nedostupne = False
    neodpovie = False      # správu dostane, ale odpoveď nepríde
    odmietne = None        # dôvod odmietnutia

    def __init__(self):
        self.dorucene = []     # všetko, čo portál dostal
        self.prijate = set()

    def odoslat(self, sprava):
        if self.nedostupne:
            raise ConnectionError("portál neodpovedá")
        self.dorucene.append(sprava)
        cislo = sprava["cisloFaktury"]
        if cislo not in self.prijate and self.odmietne is not None:
            return {"vysledok": "Odmietnuta", "dovod": self.odmietne}
        self.prijate.add(cislo)                                  # N4: prijatú rozpozná
        if self.neodpovie:
            raise TimeoutError("bez odpovede")
        return {"vysledok": "Prijata", "dovod": None}


class Vysledok(NamedTuple):
    status: int
    typ: str
    telo: object


class ProstredieTestCase(unittest.TestCase):
    def setUp(self):
        self.uloziste = NespolahliveUloziste()
        self.uloziste_izieb = NespolahliveUlozisteIzieb()
        self.uloziste_rezervacii = NespolahliveUlozisteRezervacii()
        self.uloziste_profilov = PametoveUlozisteProfilovHosta()
        self.uloziste_cennikov = NespolahliveUlozisteCennikov()
        self.uloziste_spotreby = NespolahliveUlozisteSpotreby()
        self.uloziste_faktur = NespolahliveUlozisteFaktur()
        self.teraz = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
        self.sprava_cennikov = sprava_cennikov = SpravaCennikovSluzba(self.uloziste_cennikov)
        fakturacia = FakturaciaSluzba(
            self.uloziste_faktur,
            RezervaciaPreFakturaciu(RezervaciaPreFakturaciuSluzba(self.uloziste_rezervacii, self.uloziste_profilov)),
            CennikyPreFakturaciu(sprava_cennikov),
            SpotrebaPreFakturaciu(SpotrebaSluzba(self.uloziste_spotreby)),
            hodiny=lambda: self.teraz)
        stav_izieb = self.stav_izieb = RealTimeStavIzbiebSluzba(self.uloziste_izieb)
        self.banka = NahradaBanky()
        self.uloziste_transakcii = PametoveUlozisteTransakcii()
        parovanie = ParovanieSluzba(self.uloziste_transakcii, self.uloziste_faktur,
                                    BankoveVypisyCezBranu(self.banka), hodiny=lambda: self.teraz)
        rozhranie = RecepcneRozhranie(ServisneTicketySluzba(self.uloziste),
                                      SpravaUlohAPoziadaviekUdrzbySluzba(self.uloziste),
                                      AktualnyStavIzieb(stav_izieb, ObsadeneIzbySluzba(self.uloziste_rezervacii)),
                                      KalendarObsadenostiSluzba(self.uloziste_rezervacii,
                                                                StavIzbyOdUdrzby(stav_izieb)),
                                      VyhladavanieRezervaciiSluzba(self.uloziste_rezervacii,
                                                                   self.uloziste_profilov),
                                      sprava_cennikov, fakturacia)
        self.port = self._spusti(rozhranie)                             # AI-RecepcneRozhranie
        self.portal = NahradaPortalu()
        e_faktury = EFakturaSluzba(self.uloziste_faktur, EFakturyCezBranu(self.portal), hodiny=lambda: self.teraz)
        self.port_terminalu = self._spusti(RozhranieTerminalu(parovanie, e_faktury))   # AI-RozhranieTerminalu

    def _spusti(self, rozhranie, tovaren=vytvor_server):
        server = tovaren(rozhranie)
        vlakno = threading.Thread(target=server.serve_forever, daemon=True)
        vlakno.start()

        def zastav():
            server.shutdown()
            server.server_close()
            vlakno.join(5)

        self.addCleanup(zastav)
        return server.server_address[1]

    def volaj(self, metoda, cesta, rola=None, telo=None, surove=None, port=None, hlavicky=None):
        hlavicky = dict(hlavicky or {})
        if rola is not None:
            hlavicky["X-Role"] = rola
        obsah = surove
        if telo is not None:
            obsah = json.dumps(telo).encode("utf-8")
            hlavicky["Content-Type"] = "application/json"
        if port is None:
            terminal = (cesta.startswith(("/bankove-transakcie", "/nacitania-transakcii"))
                        or cesta.endswith("/odoslania"))
            port = self.port_terminalu if terminal else self.port
        spojenie = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            spojenie.request(metoda, cesta, body=obsah, headers=hlavicky)
            odpoved = spojenie.getresponse()
            surovy = odpoved.read()
            return Vysledok(odpoved.status, odpoved.getheader("Content-Type"),
                            json.loads(surovy) if surovy else None)
        finally:
            spojenie.close()

    # pomocníci
    def vytvor(self, izba="101", popis="Netesní kohútik"):
        v = self.volaj("POST", ZAKLAD, RECEPCNY, {"cisloIzby": izba, "popis": popis})
        self.assertEqual(v.status, 201, v.telo)
        return v.telo

    def zmen(self, id_ticketu, stav, rola=UDRZBA):
        return self.volaj("POST", f"{ZAKLAD}/{id_ticketu}/zmeny-stavu", rola, {"cielovyStav": stav})

    def dostan(self, id_ticketu, stav):
        """Privedie ticket do stavu (Nahlasena -> Prijata -> Vykonavana -> Vyriesena)."""
        for krok in ("Prijata", "Vykonavana", "Vyriesena"):
            if self.nacitaj(id_ticketu)["stav"] == stav:
                break
            self.assertEqual(self.zmen(id_ticketu, krok).status, 201)

    def nacitaj(self, id_ticketu, rola=RECEPCNY):
        v = self.volaj("GET", f"{ZAKLAD}/{id_ticketu}", rola)
        self.assertEqual(v.status, 200, v.telo)
        return v.telo

    # pomocníci pre stav izby
    def zaznamenaj(self, izba, stav, rola=UDRZBA):
        return self.volaj("POST", f"{ZAKLAD_IZIEB}/{izba}/zmeny-stavu", rola, {"cielovyStav": stav})

    def stav_izby(self, izba, rola=RECEPCNY):
        v = self.volaj("GET", f"{ZAKLAD_IZIEB}/{izba}", rola)
        self.assertEqual(v.status, 200, v.telo)
        return v.telo

    # pomocníci pre kalendár obsadenosti (R-InteraktivnyKalendarObsadenosti)
    def rezervuj(self, id_rezervacie, izba, od, do, stav="Rezervovana", host="HOST-TAJNY-123"):
        """Vloží rezerváciu priamo do úložiska; dni sú čísla dní decembra 2026."""
        self.uloziste_rezervacii.pridat(Rezervacia(id_rezervacie, izba, den(od), den(do), host, stav))

    def kalendar(self, od, do, rola=RECEPCNY):
        return self.volaj("GET", f"{ZAKLAD_OBSADENOSTI}?od={od}&do={do}", rola)

    def detail(self, izba, datum, rola=RECEPCNY):
        return self.volaj("GET", f"{ZAKLAD_OBSADENOSTI}/{izba}/dni/{datum}", rola)

    def check_in(self, id_rezervacie, rola=RECEPCNY):
        return self.volaj("POST", f"{ZAKLAD_REZERVACII}/{id_rezervacie}/zapisy-check-inu", rola)

    def check_out(self, id_rezervacie, rola=RECEPCNY):
        return self.volaj("POST", f"{ZAKLAD_REZERVACII}/{id_rezervacie}/zapisy-check-outu", rola)

    def rezervacia(self, id_rezervacie):
        return self.uloziste_rezervacii.najst(id_rezervacie)

    # pomocníci pre vyhľadávanie rezervácií (R-KomplexneVyhladavacieMoznosti)
    def rezervuj_hosta(self, id_rezervacie, izba, od, do, meno, stav="Rezervovana"):
        """Vloží rezerváciu a profil hosťa; referencia na profil je iná ako meno (neprezradí sa)."""
        id_hosta = f"PROFIL-{id_rezervacie}"
        self.uloziste_profilov.pridat(id_hosta, meno)
        self.rezervuj(id_rezervacie, izba, od, do, stav, host=id_hosta)

    def vyhladaj(self, query="", rola=RECEPCNY):
        return self.volaj("GET", f"{ZAKLAD_REZERVACII}{'?' + query if query else ''}", rola)


class CennikTestCase(ProstredieTestCase):
    """Pomocníci pre cenníky (R-NastrojNaFlexibilnuSpravuCennikov)."""

    @staticmethod
    def udaje(nazov="Leto", od="2026-06-01", do="2026-08-31", polozky=None):
        return {"nazov": nazov, "od": od, "do": do,
                "polozky": [{"typIzby": "dvojlôžková", "cenaZaNoc": 80}] if polozky is None else polozky}

    def cenniky(self, rola=MANAZER):
        return self.volaj("GET", ZAKLAD_CENNIKOV, rola)

    def cennik(self, id_cennika, rola=MANAZER):
        return self.volaj("GET", f"{ZAKLAD_CENNIKOV}/{id_cennika}", rola)

    def vytvor_cennik(self, telo=None, rola=MANAZER):
        return self.volaj("POST", ZAKLAD_CENNIKOV, rola, self.udaje() if telo is None else telo)

    def novy_cennik(self, aktivny=False, **udaje):
        v = self.vytvor_cennik(self.udaje(**udaje))
        self.assertEqual(v.status, 201, v.telo)
        if aktivny:
            self.assertEqual(self.aktivuj(v.telo["idCennika"]).status, 201)
        return v.telo["idCennika"]

    def uprav_cennik(self, id_cennika, telo, rola=MANAZER):
        return self.volaj("PUT", f"{ZAKLAD_CENNIKOV}/{id_cennika}", rola, telo)

    def zmaz_cennik(self, id_cennika, rola=MANAZER):
        return self.volaj("DELETE", f"{ZAKLAD_CENNIKOV}/{id_cennika}", rola)

    def aktivuj(self, id_cennika, rola=MANAZER):
        return self.volaj("POST", f"{ZAKLAD_CENNIKOV}/{id_cennika}/aktivacie", rola)

    def deaktivuj(self, id_cennika, rola=MANAZER):
        return self.volaj("POST", f"{ZAKLAD_CENNIKOV}/{id_cennika}/deaktivacie", rola)


class FakturaTestCase(CennikTestCase):
    """Pomocníci pre fakturáciu (R-AutomatickeVystavovanieFaktur). Čas vystavenia určuje self.teraz."""

    def odhlasena(self, id_rezervacie="R1", od=date(2026, 6, 10), do=date(2026, 6, 12), typ="dvojlôžková",
                  stav="Odhlasena", meno="Jana Nováková"):
        id_hosta = f"PROFIL-{id_rezervacie}"
        if meno is not None:
            self.uloziste_profilov.pridat(id_hosta, meno)
        self.uloziste_rezervacii.pridat(Rezervacia(id_rezervacie, "101", od, do, id_hosta, stav, typ_izby=typ))
        return id_rezervacie

    def aktivny_cennik(self, od="2026-01-01", do="2026-12-31", cena=80, typ="dvojlôžková"):
        return self.novy_cennik(aktivny=True, od=od, do=do, polozky=[{"typIzby": typ, "cenaZaNoc": cena}])

    def spotreba(self, id_rezervacie="R1", nazov="Obed", mnozstvo=2, cena=12.5):
        self.uloziste_spotreby.pridat(KonzumnyListok(id_rezervacie, nazov, mnozstvo, cena))

    def vystav(self, id_rezervacie="R1", rola=UCTOVNIK, telo=None):
        return self.volaj("POST", ZAKLAD_FAKTUR, rola,
                          {"idRezervacie": id_rezervacie} if telo is None else telo)

    def vystavena(self, id_rezervacie="R1"):
        v = self.vystav(id_rezervacie)
        self.assertEqual(v.status, 201, v.telo)
        return v.telo

    def faktury(self, rola=UCTOVNIK):
        return self.volaj("GET", ZAKLAD_FAKTUR, rola)

    def faktura(self, cislo, rola=UCTOVNIK):
        return self.volaj("GET", f"{ZAKLAD_FAKTUR}/{cislo}", rola)


class ParovanieTestCase(FakturaTestCase):
    """Pomocníci pre párovanie platieb (R-IntegraciaBankovychVypisov)."""

    def faktura_265(self, id_rezervacie="R1"):
        """Vystaví faktúru so sumou 265 EUR (3 noci po 80 a obed 25) a vráti jej číslo."""
        if not self.faktury().telo["faktury"]:
            self.aktivny_cennik()
        self.odhlasena(id_rezervacie)
        self.spotreba(id_rezervacie)
        return self.vystavena(id_rezervacie)["cisloFaktury"]

    def platba(self, id_transakcie="TX-1", suma=265, vs="20260001", datum="2026-12-01", mena="EUR",
               platitel="Jana Nováková"):
        self.banka.platby.append(PlatbaZBanky(id_transakcie, datum, suma, mena, vs, platitel))

    def nacitaj_banku(self, rola=UCTOVNIK, surove=None):
        return self.volaj("POST", "/nacitania-transakcii", rola, surove=surove)

    def nacitane(self):
        v = self.nacitaj_banku()
        self.assertEqual(v.status, 200, v.telo)
        return v.telo["pocetNovych"], v.telo["pocetSparovanych"], v.telo["pocetPreskocenych"]

    def transakcie(self, rola=UCTOVNIK):
        return self.volaj("GET", "/bankove-transakcie", rola)

    def transakcia(self, id_transakcie="TX-1", rola=UCTOVNIK):
        return self.volaj("GET", f"/bankove-transakcie/{id_transakcie}", rola)

    def sparuj(self, id_transakcie="TX-1", cislo="2026-0001", rola=UCTOVNIK, telo=None, surove=None):
        if telo is None and surove is None:
            telo = {"cisloFaktury": cislo}
        return self.volaj("POST", f"/bankove-transakcie/{id_transakcie}/parovania", rola, telo, surove)

    def zrus(self, id_transakcie="TX-1", rola=UCTOVNIK, surove=None):
        return self.volaj("POST", f"/bankove-transakcie/{id_transakcie}/zrusenia-parovania", rola, surove=surove)


class EFakturaTestCase(ParovanieTestCase):
    """Pomocníci pre e-faktúry (R-PrepojenieSoStatnymPortalomEFaktur). Faktúra 2026-0001 má sumu 265 EUR."""

    def odosli_fakturu(self, cislo="2026-0001", rola=UCTOVNIK, surove=None):
        return self.volaj("POST", f"{ZAKLAD_FAKTUR}/{cislo}/odoslania", rola, surove=surove)

    def stav_odoslania(self, cislo="2026-0001", rola=UCTOVNIK):
        return self.volaj("GET", f"{ZAKLAD_FAKTUR}/{cislo}/odoslania", rola)


class OtaTestCase(FakturaTestCase):
    """Pomocníci pre REST API OTA kanálov (R-RESTAPIRozhranie). Teraz je 13. 12. 2026 12:00 UTC."""

    def setUp(self):
        super().setUp()
        ota = OtaRozhranie({KLUC: "kanal-1", KLUC_2: "kanal-2"},
                           PrijemObjednavokSluzba(self.uloziste_rezervacii, self.uloziste_profilov,
                                                  StavIzbyOdUdrzby(self.stav_izieb),
                                                  hodiny=lambda: self.teraz), self.sprava_cennikov)
        self.port_ota = self._spusti(ota, vytvor_ota_server)            # AS-RESTAPISluzba

    @staticmethod
    def objednavka(cislo="A-1", izba="101", od="2027-06-10", do="2027-06-12", typ="Dvojlôžková",
                   meno="Ján Novák"):
        return {"cisloObjednavky": cislo, "izba": izba, "typIzby": typ, "od": od, "do": do, "menoHosta": meno}

    def _ota(self, metoda, cesta, kluc, telo=None, surove=None, rola=None):
        hlavicky = {} if kluc is None else {"X-API-Key": kluc}
        return self.volaj(metoda, cesta, rola, telo, surove, port=self.port_ota, hlavicky=hlavicky)

    def odosli(self, telo=None, kluc=KLUC, surove=None, rola=None):
        if telo is None and surove is None:
            telo = self.objednavka()
        return self._ota("POST", "/externe-objednavky", kluc, telo, surove, rola)

    def ceny(self, kluc=KLUC):
        return self._ota("GET", "/aktivne-cenniky", kluc)

    def rezervacie(self):
        return self.uloziste_rezervacii._rezervacie


def den(cislo):
    return date(2026, 12, cislo)


def datum(cislo):
    return f"2026-12-{cislo:02d}"

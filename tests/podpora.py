"""Podpora testov: HTTP server nad in-memory úložiskom a klient posielajúci hlavičku X-Role (profil)."""
import http.client
import json
import os
import sys
import threading
import unittest
from typing import NamedTuple

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from hotelova_aplikacia.recepcne_rozhranie import RecepcneRozhranie, vytvor_server  # noqa: E402
from hotelova_aplikacia.vnutorne_volania import StavIzbyOdUdrzby  # noqa: E402
from manazment_a_cenotvorba.sluzby import SpravaCennikovSluzba  # noqa: E402
from manazment_a_cenotvorba.uloziste import (PametoveUlozisteCennikov,  # noqa: E402
                                             UlozisteCennikovNedostupne)
from recepcia_a_rezervacie.domena import Rezervacia  # noqa: E402
from recepcia_a_rezervacie.sluzby import KalendarObsadenostiSluzba  # noqa: E402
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
MANAZER = "ROLE-HotelovyManazer"
UCTOVNIK = "ROLE-UctovnikFinancnyPracovnik"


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
        super().pridat(rezervacia)   # vloženie testovacích dát (vznik rezervácie je mimo rozsahu, DEC-9)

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
        stav_izieb = RealTimeStavIzbiebSluzba(self.uloziste_izieb)
        rozhranie = RecepcneRozhranie(ServisneTicketySluzba(self.uloziste),
                                      SpravaUlohAPoziadaviekUdrzbySluzba(self.uloziste),
                                      stav_izieb,
                                      KalendarObsadenostiSluzba(self.uloziste_rezervacii,
                                                                StavIzbyOdUdrzby(stav_izieb)),
                                      VyhladavanieRezervaciiSluzba(self.uloziste_rezervacii,
                                                                   self.uloziste_profilov),
                                      SpravaCennikovSluzba(self.uloziste_cennikov))
        self.server = vytvor_server(rozhranie)
        self.port = self.server.server_address[1]
        self.vlakno = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.vlakno.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.vlakno.join(5)

    def volaj(self, metoda, cesta, rola=None, telo=None, surove=None):
        hlavicky = {}
        if rola is not None:
            hlavicky["X-Role"] = rola
        obsah = surove
        if telo is not None:
            obsah = json.dumps(telo).encode("utf-8")
            hlavicky["Content-Type"] = "application/json"
        spojenie = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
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


def den(cislo):
    from datetime import date
    return date(2026, 12, cislo)


def datum(cislo):
    return f"2026-12-{cislo:02d}"

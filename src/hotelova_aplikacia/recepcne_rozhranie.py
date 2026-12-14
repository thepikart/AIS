"""AI-RecepcneRozhranie: HTTP REST podľa approved contractov servisne-tickety (INT-001, INT-002),
stav-izby 0.1.0 (INT-003, INT-004), kalendar-obsadenosti 0.1.0 (INT-005) a
vyhladavanie-rezervacii 0.1.0 (INT-007), sprava-cennikov 0.2.0 (INT-008, INT-009) fakturacia 0.1.0 (INT-010)
a parovanie-platieb 0.1.0 (INT-014).

Autentifikácia: AC-HotelovaAplikacia po prihlásení pošle rolu v hlavičke X-Role (profil).
Chýbajúca rola -> 401; rola bez oprávnenia (aj neznáma hodnota) -> 403 (ADR-004).
Chyby: application/problem+json. Bez retry a bez idempotency key (QR-001, QR-003).
"""
import json
import uuid
from datetime import timezone
from decimal import Decimal
from urllib.parse import parse_qs, unquote
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import NamedTuple

from fakturacia_a_uctovnictvo import domena as faktura
from fakturacia_a_uctovnictvo.parovanie import TransakciaNenajdena
from fakturacia_a_uctovnictvo.porty import ZdrojNedostupny
from fakturacia_a_uctovnictvo.uloziste import UlozisteFakturNedostupne, UlozisteTransakciiNedostupne
from manazment_a_cenotvorba import domena as cennik
from manazment_a_cenotvorba.uloziste import UlozisteCennikovNedostupne
from recepcia_a_rezervacie import sluzby as rezervacie
from recepcia_a_rezervacie.domena import ZamietnutyZapis
from recepcia_a_rezervacie.porty import StavIzbNedostupny
from recepcia_a_rezervacie.uloziste import UlozisteRezervaciiNedostupne
from recepcia_a_rezervacie.vyhladavanie import ProfilHostaChyba
from udrzba_a_servis.domena import NeplatnyPrechod, ROLA_PRACOVNIK_UDRZBY
from udrzba_a_servis.sluzby import (NeopravnenyPristup, NeplatnyVstup, TicketNenajdeny)
from udrzba_a_servis.uloziste import UlozisteNedostupne

ZAKLAD = "servisne-tickety"
ZAKLAD_IZIEB = "stavy-izieb"
ZAKLAD_OBSADENOSTI = "obsadenosti-izieb"
ZAKLAD_REZERVACII = "rezervacie"
ZAKLAD_CENNIKOV = "cenniky"
ZAKLAD_FAKTUR = "faktury"
ZAKLAD_TRANSAKCII = "bankove-transakcie"
ZAKLAD_NACITANI = "nacitania-transakcii"
PRECHODY_CENNIKA = {"aktivacie": "aktivovat", "deaktivacie": "deaktivovat"}
ZAPISY = {"zapisy-check-inu": "check_in", "zapisy-check-outu": "check_out"}


class Odpoved(NamedTuple):
    status: int
    telo: object
    typ: str


def _cas(dt):
    return dt.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def ticket_na_json(t):
    return {
        "idTicketu": t.id_ticketu,
        "cisloIzby": t.cislo_izby,
        "popis": t.popis,
        "nahlasil": t.nahlasil,
        "vytvoreneKedy": _cas(t.vytvorene_kedy),
        "stav": t.stav,
        "historiaStavov": [
            {"doStavu": z.do_stavu, "kym": z.kym, "kedy": _cas(z.kedy)} for z in t.historia_stavov
        ],
    }


def stav_izby_na_json(s):
    return {
        "cisloIzby": s.cislo,
        "stav": s.stav,
        "zmenil": s.zmenil,
        "zmeneneKedy": _cas(s.zmenene_kedy) if s.zmenene_kedy is not None else None,
    }


def _datum(d):
    return d.isoformat()


def rezervacia_na_json(r):
    """DO-ZaznamRezervacie bez údajov hosťa (BR-013)."""
    return {
        "idRezervacie": r.id_rezervacie,
        "cisloIzby": r.cislo_izby,
        "od": _datum(r.od),
        "do": _datum(r.do),
        "stav": r.stav,
        "zmenil": r.zmenil,
        "zmeneneKedy": _cas(r.zmenene_kedy) if r.zmenene_kedy is not None else None,
    }


def kalendar_na_json(k):
    return {
        "od": _datum(k.od),
        "do": _datum(k.do),
        "izby": [
            {"cisloIzby": i.cislo_izby,
             "dni": [{"datum": _datum(d.datum), "rezervovana": d.rezervovana, "obsadena": d.obsadena,
                      "blokovana": d.blokovana} for d in i.dni]}
            for i in k.izby
        ],
    }


def detail_na_json(d):
    return {
        "cisloIzby": d.cislo_izby,
        "datum": _datum(d.datum),
        "rezervovana": d.rezervovana,
        "obsadena": d.obsadena,
        "blokovana": d.blokovana,
        "rezervacie": [{"idRezervacie": r.id_rezervacie, "od": _datum(r.od), "do": _datum(r.do), "stav": r.stav}
                       for r in d.rezervacie],
    }


def najdena_rezervacia_na_json(r):
    """Výsledok vyhľadávania: DO-ZaznamRezervacie a iba meno z DO-ProfilHosta (BR-022, BR-023)."""
    return {"idRezervacie": r.id_rezervacie, "cisloIzby": r.cislo_izby, "od": _datum(r.od), "do": _datum(r.do),
            "stav": r.stav, "menoHosta": r.meno_hosta}


def cennik_na_json(c):
    u = c.udaje
    return {"idCennika": c.id_cennika, "nazov": u.nazov, "od": _datum(u.od), "do": _datum(u.do),
            "polozky": [{"typIzby": t.typ_izby, "cenaZaNoc": t.cena_za_noc} for t in u.polozky],
            "stav": c.stav, "zmenil": c.zmenil, "zmeneneKedy": _cas(c.zmenene_kedy)}


def faktura_na_json(f):
    return {"cisloFaktury": f.cislo_faktury, "vystaveneKedy": _cas(f.vystavene_kedy), "vystavil": f.vystavil,
            "idRezervacie": f.id_rezervacie, "menoHosta": f.meno_hosta, "izba": f.izba,
            "od": _datum(f.od), "do": _datum(f.do),
            "polozkyUbytovania": [{"typIzby": p.typ_izby, "cenaZaNoc": p.cena_za_noc, "pocetNoci": p.pocet_noci,
                                   "suma": p.suma} for p in f.polozky_ubytovania],
            "polozkySpotreby": [{"nazovPolozky": p.nazov_polozky, "mnozstvo": p.mnozstvo,
                                 "jednotkovaCena": p.jednotkova_cena, "suma": p.suma} for p in f.polozky_spotreby],
            "sumaSpolu": f.suma_spolu, "stav": f.stav}


def transakcia_na_json(t):
    return {"idTransakcie": t.id_transakcie, "datum": _datum(t.datum), "suma": t.suma,
            "variabilnySymbol": t.variabilny_symbol, "platitel": t.platitel, "stav": t.stav,
            "cisloFaktury": t.cislo_faktury, "sposobParovania": t.sposob_parovania, "zmenil": t.zmenil,
            "zmeneneKedy": _cas(t.zmenene_kedy)}


def _do_json(telo):
    """json.dumps, ktorý ceny (Decimal) zapíše presne ako JSON čísla."""
    znacka = uuid.uuid4().hex
    cisla = []

    def decimal(hodnota):
        if not isinstance(hodnota, Decimal):
            raise TypeError(type(hodnota).__name__)
        cisla.append(str(hodnota))
        return f"{znacka}:{len(cisla) - 1}"

    text = json.dumps(telo, default=decimal)
    for i, cislo in enumerate(cisla):
        text = text.replace(f'"{znacka}:{i}"', cislo)
    return text


def _nepripustna_konstanta(nazov):
    raise ValueError(nazov)


def _chyba(status, nazov, detail, **rozsirenie):
    return Odpoved(status, {"type": "about:blank", "title": nazov, "status": status, "detail": detail,
                            **rozsirenie}, "application/problem+json")


_CHYBY = (
    (NeopravnenyPristup, 403, "Chýbajúce oprávnenie"),
    (NeplatnyVstup, 400, "Neplatný vstup"),
    (TicketNenajdeny, 404, "Ticket neexistuje"),
    (NeplatnyPrechod, 409, "Konflikt stavu"),
    (UlozisteNedostupne, 503, "Služba je dočasne nedostupná"),
)


def _jeden(parametre, nazov):
    hodnoty = parametre.get(nazov)
    return hodnoty[0] if hodnoty and len(hodnoty) == 1 else None


def _jeden_alebo_none(parametre, nazov):
    return parametre[nazov][0] if nazov in parametre else None


class RecepcneRozhranie:
    def __init__(self, servisne_tickety, sprava_uloh, stav_izieb, kalendar=None, vyhladavanie=None, cenniky=None,
                 faktury=None, parovanie=None):
        self._servisne = servisne_tickety   # AS-ServisneTickety (INT-001)
        self._sprava = sprava_uloh          # AS-SpravaUlohAPoziadaviekUdrzby (INT-002)
        self._izby = stav_izieb             # AS-RealTimeStavIzieb (INT-003, INT-004)
        self._kalendar = kalendar           # AS-SpravaRezervaciiACheckIn (INT-005)
        self._vyhladavanie = vyhladavanie   # AS-VyhladavanieRezervacii (INT-007)
        self._cenniky = cenniky             # AS-SpravaCennikovAOptimalizaciaCien (INT-008, INT-009)
        self._faktury = faktury             # AS-AutomatickaFakturacia (INT-010)
        self._parovanie = parovanie         # AS-ParovaniePlatieb (INT-014)

    def _sluzba_pre_citanie(self, rola):
        # Čítanie obsluhuje služba podľa actora; neznáma rola skončí v AS-ServisneTickety ako 403.
        return self._sprava if rola == ROLA_PRACOVNIK_UDRZBY else self._servisne

    def spracuj(self, metoda, cesta, rola, telo_bajty) -> Odpoved:
        casti = [c for c in cesta.split("?")[0].split("/") if c]
        if casti and casti[0] in (ZAKLAD_TRANSAKCII, ZAKLAD_NACITANI) and self._parovanie is not None:
            return self._spracuj_parovanie(metoda, casti, rola, telo_bajty)
        if casti and casti[0] == ZAKLAD_FAKTUR and self._faktury is not None:
            return self._spracuj_faktury(metoda, casti, rola, telo_bajty)
        if casti and casti[0] == ZAKLAD_CENNIKOV and self._cenniky is not None:
            return self._spracuj_cenniky(metoda, casti, rola, telo_bajty)
        if casti == [ZAKLAD_REZERVACII] and self._vyhladavanie is not None:
            return self._spracuj_vyhladavanie(metoda, cesta, rola)
        if casti and casti[0] in (ZAKLAD_OBSADENOSTI, ZAKLAD_REZERVACII):
            return self._spracuj_kalendar(metoda, cesta, casti, rola)
        if not casti or casti[0] not in (ZAKLAD, ZAKLAD_IZIEB) or len(casti) > 3                 or (len(casti) == 3 and casti[2] != "zmeny-stavu"):
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if casti[0] == ZAKLAD:
            operacie = {
                (1, "POST"): self._vytvorit, (1, "GET"): self._zoznam,
                (2, "GET"): self._zobrazit, (3, "POST"): self._zmenit_stav,
            }
        else:
            operacie = {
                (1, "GET"): self._zoznam_izieb, (2, "GET"): self._zobrazit_izbu,
                (3, "POST"): self._zaznamenat_stav_izby,
            }
        operacia = operacie.get((len(casti), metoda))
        if operacia is None:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola; používateľ sa musí prihlásiť.")
        rola = rola.strip()
        try:
            return operacia(rola, casti, self._json(telo_bajty))
        except tuple(t for t, _, _ in _CHYBY) as e:
            for typ, status, nazov in _CHYBY:
                if isinstance(e, typ):
                    return _chyba(status, nazov, str(e) or nazov)
            raise

    def _spracuj_kalendar(self, metoda, cesta, casti, rola) -> Odpoved:
        """INT-005 (kalendar-obsadenosti 0.1.0): poradie kontrol 401, 403, 400, 404, 409, 503."""
        parametre = parse_qs(cesta.split("?", 1)[1]) if "?" in cesta else {}
        if self._kalendar is None:
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        k = self._kalendar
        if casti[0] == ZAKLAD_OBSADENOSTI and len(casti) == 1:
            operacia = {"GET": lambda r: Odpoved(
                200, kalendar_na_json(k.kalendar(r, _jeden(parametre, "od"), _jeden(parametre, "do"))),
                "application/json")}
        elif casti[0] == ZAKLAD_OBSADENOSTI and len(casti) == 4 and casti[2] == "dni":
            operacia = {"GET": lambda r: Odpoved(
                200, detail_na_json(k.detail(r, unquote(casti[1]), unquote(casti[3]))), "application/json")}
        elif casti[0] == ZAKLAD_REZERVACII and len(casti) == 3 and casti[2] in ZAPISY:
            zapis = getattr(k, ZAPISY[casti[2]])
            operacia = {"POST": lambda r: Odpoved(
                201, rezervacia_na_json(zapis(r, unquote(casti[1]))), "application/json")}
        else:
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if metoda not in operacia:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola; používateľ sa musí prihlásiť.")
        try:
            return operacia[metoda](rola.strip())
        except rezervacie.NeopravnenyPristup as e:
            return _chyba(403, "Chýbajúce oprávnenie", str(e))
        except rezervacie.NeplatnyVstup as e:
            return _chyba(400, "Neplatný vstup", str(e))
        except rezervacie.RezervaciaNenajdena as e:
            return _chyba(404, "Rezervácia neexistuje", str(e))
        except ZamietnutyZapis as e:
            return _chyba(409, "Konflikt stavu", str(e), dovod=e.dovod)
        except (StavIzbNedostupny, UlozisteRezervaciiNedostupne):
            return _chyba(503, "Služba je dočasne nedostupná", "Služba je dočasne nedostupná; zopakujte akciu.")

    def _spracuj_vyhladavanie(self, metoda, cesta, rola) -> Odpoved:
        """INT-007 (vyhladavanie-rezervacii 0.1.0): poradie kontrol 401, 403, 400, 503."""
        if metoda != "GET":
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola; používateľ sa musí prihlásiť.")
        parametre = parse_qs(cesta.split("?", 1)[1], keep_blank_values=True) if "?" in cesta else {}
        try:
            if any(len(h) > 1 for h in parametre.values()):
                self._vyhladavanie.vyhladat(rola.strip())   # 403 má prednosť pred 400
                raise rezervacie.NeplatnyVstup("Kritérium vyhľadávania je zadané viackrát.")
            najdene = self._vyhladavanie.vyhladat(
                rola.strip(), *(_jeden_alebo_none(parametre, n) for n in
                                ("idRezervacie", "cisloIzby", "od", "do", "stav", "menoHosta")))
            return Odpoved(200, {"rezervacie": [najdena_rezervacia_na_json(r) for r in najdene]}, "application/json")
        except rezervacie.NeopravnenyPristup as e:
            return _chyba(403, "Chýbajúce oprávnenie", str(e))
        except rezervacie.NeplatnyVstup as e:
            return _chyba(400, "Neplatný vstup", str(e))
        except (UlozisteRezervaciiNedostupne, ProfilHostaChyba):   # chýbajúci profil hosťa: BR-024
            return _chyba(503, "Služba je dočasne nedostupná", "Služba je dočasne nedostupná; zopakujte akciu.")

    def _spracuj_cenniky(self, metoda, casti, rola, telo_bajty) -> Odpoved:
        """sprava-cennikov 0.2.0: poradie kontrol 401, 403, 400, 404, 409; nedostupné úložisko 503."""
        c = self._cenniky

        def ok(status, najdeny):
            return Odpoved(status, cennik_na_json(najdeny), "application/json")

        def telo():
            # Neplatný JSON (aj NaN a Infinity) vráti None; služba ho po kontrole roly zamietne s 400.
            try:
                return json.loads(telo_bajty.decode("utf-8"), parse_float=Decimal,
                                  parse_constant=_nepripustna_konstanta)
            except (ValueError, ArithmeticError, RecursionError):
                return None

        def zmazat(r):
            c.zmazat(r, unquote(casti[1]))
            return Odpoved(204, None, "application/json")

        if len(casti) == 1:
            operacie = {
                "GET": lambda r: Odpoved(200, {"cenniky": [cennik_na_json(x) for x in c.zoznam(r)]},
                                         "application/json"),
                "POST": lambda r: ok(201, c.vytvorit(r, telo())),
            }
        elif len(casti) == 2:
            operacie = {
                "GET": lambda r: ok(200, c.zobrazit(r, unquote(casti[1]))),
                "PUT": lambda r: ok(200, c.upravit(r, unquote(casti[1]), telo())),
                "DELETE": zmazat,
            }
        elif len(casti) == 3 and casti[2] in PRECHODY_CENNIKA:
            prechod = getattr(c, PRECHODY_CENNIKA[casti[2]])
            operacie = {"POST": lambda r: ok(201, prechod(r, unquote(casti[1])))}
        else:
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if metoda not in operacie:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola; používateľ sa musí prihlásiť.")
        try:
            return operacie[metoda](rola.strip())
        except cennik.NeopravnenyPristup as e:
            return _chyba(403, "Chýbajúce oprávnenie", str(e))
        except cennik.NeplatnyVstup as e:
            return _chyba(400, "Neplatný vstup", str(e))
        except cennik.CennikNenajdeny as e:
            return _chyba(404, "Cenník neexistuje", str(e))
        except cennik.Konflikt as e:
            return _chyba(409, "Konflikt stavu", str(e), dovod=e.dovod)
        except UlozisteCennikovNedostupne:
            return _chyba(503, "Služba je dočasne nedostupná", "Služba je dočasne nedostupná; zopakujte akciu.")

    def _spracuj_faktury(self, metoda, casti, rola, telo_bajty) -> Odpoved:
        """fakturacia 0.1.0: poradie kontrol 401, 403, 400, 404, 409; nedostupná služba alebo zdroj 503."""
        f = self._faktury

        def ok(status, najdena):
            return Odpoved(status, faktura_na_json(najdena), "application/json")

        if len(casti) == 1:
            operacie = {
                "GET": lambda r: Odpoved(200, {"faktury": [faktura_na_json(x) for x in f.zoznam(r)]},
                                         "application/json"),
                "POST": lambda r: ok(201, f.vystavit(r, self._json(telo_bajty))),
            }
        elif len(casti) == 2:
            operacie = {"GET": lambda r: ok(200, f.zobrazit(r, unquote(casti[1])))}
        else:
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if metoda not in operacie:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola; používateľ sa musí prihlásiť.")
        try:
            return operacie[metoda](rola.strip())
        except faktura.NeopravnenyPristup as e:
            return _chyba(403, "Chýbajúce oprávnenie", str(e))
        except faktura.NeplatnyVstup as e:
            return _chyba(400, "Neplatný vstup", str(e))
        except faktura.RezervaciaNenajdena as e:
            return _chyba(404, "Rezervácia neexistuje", str(e))
        except faktura.FakturaNenajdena as e:
            return _chyba(404, "Faktúra neexistuje", str(e))
        except faktura.Konflikt as e:
            udaje = {} if e.udaje is None else {"udaje": e.udaje}
            return _chyba(409, "Faktúra nevznikla", str(e), dovod=e.dovod, **udaje)
        except (ZdrojNedostupny, UlozisteFakturNedostupne):
            return _chyba(503, "Služba je dočasne nedostupná", "Služba je dočasne nedostupná; zopakujte akciu.")

    def _spracuj_parovanie(self, metoda, casti, rola, telo_bajty) -> Odpoved:
        """parovanie-platieb 0.1.0: poradie kontrol 401, 403, 400, 404, 409; nedostupnosť 503."""
        p = self._parovanie

        def ok(telo):
            return Odpoved(200, telo, "application/json")

        def nacitat(r):
            novych, sparovanych, preskocenych = p.nacitat(r, telo_bajty)
            return ok({"pocetNovych": novych, "pocetSparovanych": sparovanych, "pocetPreskocenych": preskocenych})

        operacie = None
        if casti == [ZAKLAD_NACITANI]:
            operacie = {"POST": nacitat}
        elif casti == [ZAKLAD_TRANSAKCII]:
            operacie = {"GET": lambda r: ok({"transakcie": [transakcia_na_json(t) for t in p.zoznam(r)]})}
        elif casti[0] == ZAKLAD_TRANSAKCII and len(casti) == 2:
            operacie = {"GET": lambda r: ok(transakcia_na_json(p.zobrazit(r, unquote(casti[1]))))}
        elif casti[0] == ZAKLAD_TRANSAKCII and len(casti) == 3 and casti[2] == "parovania":
            operacie = {"POST": lambda r: ok(transakcia_na_json(
                p.sparovat(r, unquote(casti[1]), self._json(telo_bajty))))}
        elif casti[0] == ZAKLAD_TRANSAKCII and len(casti) == 3 and casti[2] == "zrusenia-parovania":
            operacie = {"POST": lambda r: ok(transakcia_na_json(p.zrusit(r, unquote(casti[1]), telo_bajty)))}
        if operacie is None:
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if metoda not in operacie:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola; používateľ sa musí prihlásiť.")
        try:
            return operacie[metoda](rola.strip())
        except faktura.NeopravnenyPristup as e:
            return _chyba(403, "Chýbajúce oprávnenie", str(e))
        except faktura.NeplatnyVstup as e:
            return _chyba(400, "Neplatný vstup", str(e))
        except TransakciaNenajdena as e:
            return _chyba(404, "Transakcia neexistuje", str(e))
        except faktura.FakturaNenajdena as e:
            return _chyba(404, "Faktúra neexistuje", str(e))
        except faktura.Konflikt as e:
            return _chyba(409, "Konflikt stavu", str(e), dovod=e.dovod)
        except (ZdrojNedostupny, UlozisteFakturNedostupne, UlozisteTransakciiNedostupne):
            return _chyba(503, "Služba je dočasne nedostupná", "Služba je dočasne nedostupná; zopakujte akciu.")

    @staticmethod
    def _json(telo_bajty):
        # Neplatný JSON sa vyhodnotí až po kontrole oprávnenia (poradie 401, 403, 400).
        try:
            return json.loads(telo_bajty.decode("utf-8")) if telo_bajty else None
        except (ValueError, RecursionError):
            return None

    def _vytvorit(self, rola, casti, data):
        return Odpoved(201, ticket_na_json(self._servisne.vytvorit(rola, data)), "application/json")

    def _zoznam(self, rola, casti, data):
        tickety = self._sluzba_pre_citanie(rola).zoznam(rola)
        return Odpoved(200, [ticket_na_json(t) for t in tickety], "application/json")

    def _zobrazit(self, rola, casti, data):
        return Odpoved(200, ticket_na_json(self._sluzba_pre_citanie(rola).zobrazit(rola, casti[1])),
                       "application/json")

    def _zmenit_stav(self, rola, casti, data):
        return Odpoved(201, ticket_na_json(self._sprava.zmenit_stav(rola, casti[1], data)), "application/json")

    def _zoznam_izieb(self, rola, casti, data):
        return Odpoved(200, [stav_izby_na_json(s) for s in self._izby.zoznam(rola)], "application/json")

    def _zobrazit_izbu(self, rola, casti, data):
        return Odpoved(200, stav_izby_na_json(self._izby.zobrazit(rola, unquote(casti[1]))), "application/json")

    def _zaznamenat_stav_izby(self, rola, casti, data):
        return Odpoved(201, stav_izby_na_json(self._izby.zaznamenat(rola, unquote(casti[1]), data)),
                       "application/json")


def vytvor_server(rozhranie: RecepcneRozhranie, host="127.0.0.1", port=0) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def _obsluz(self):
            try:
                dlzka = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                dlzka = 0
            telo = self.rfile.read(dlzka) if dlzka > 0 else b""
            odpoved = rozhranie.spracuj(self.command, self.path, self.headers.get("X-Role"), telo)
            obsah = b"" if odpoved.status == 204 else _do_json(odpoved.telo).encode("utf-8")
            self.send_response(odpoved.status)
            if odpoved.status != 204:
                self.send_header("Content-Type", odpoved.typ)
                self.send_header("Content-Length", str(len(obsah)))
            self.end_headers()
            self.wfile.write(obsah)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _obsluz

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer((host, port), Handler)

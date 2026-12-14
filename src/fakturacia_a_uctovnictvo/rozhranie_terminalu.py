"""AI-RozhranieTerminalu (realizuje AC-PlatobnyTerminal, zložka AC-FakturaciaAUctovnictvo):
HTTP REST podľa approved contractov parovanie-platieb 0.2.0 (INT-014, ADR-009) a e-faktury 0.1.0 (INT-019).

Rola prichádza v hlavičke X-Role. Poradie kontrol 401, 403, 400, 404, 409; nedostupnosť 503.
Chyby: application/problem+json. Bez retry a bez idempotency key (QR-020, QR-025).
HTTP server poskytuje hostiteľská aplikácia; rozhranie iba spracuje požiadavku.
"""
import json
from datetime import timezone
from typing import NamedTuple
from urllib.parse import unquote

from .domena import FakturaNenajdena, Konflikt, NeopravnenyPristup, NeplatnyVstup
from .parovanie import TransakciaNenajdena
from .porty import ZdrojNedostupny
from .uloziste import UlozisteFakturNedostupne, UlozisteTransakciiNedostupne

ZAKLAD_TRANSAKCII = "bankove-transakcie"
ZAKLAD_NACITANI = "nacitania-transakcii"
ZAKLAD_FAKTUR = "faktury"


class Odpoved(NamedTuple):
    status: int
    telo: object
    typ: str


def _cas(dt):
    return dt.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def transakcia_na_json(t):
    return {"idTransakcie": t.id_transakcie, "datum": t.datum.isoformat(), "suma": t.suma,
            "variabilnySymbol": t.variabilny_symbol, "platitel": t.platitel, "stav": t.stav,
            "cisloFaktury": t.cislo_faktury, "sposobParovania": t.sposob_parovania, "zmenil": t.zmenil,
            "zmeneneKedy": _cas(t.zmenene_kedy)}


def odoslanie_na_json(o):
    return {"cisloFaktury": o.cislo_faktury, "stavOdoslania": o.stav, "odoslal": o.odoslal,
            "odoslaneKedy": _cas(o.odoslane_kedy) if o.odoslane_kedy is not None else None,
            "dovodOdmietnutia": o.dovod_odmietnutia}


def _ok(telo):
    return Odpoved(200, telo, "application/json")


def _chyba(status, nazov, detail, **rozsirenie):
    return Odpoved(status, {"type": "about:blank", "title": nazov, "status": status, "detail": detail,
                            **rozsirenie}, "application/problem+json")


def _json(telo_bajty):
    # Neplatný JSON sa vyhodnotí až po kontrole oprávnenia (poradie 401, 403, 400).
    try:
        return json.loads(telo_bajty.decode("utf-8")) if telo_bajty else None
    except (ValueError, RecursionError):
        return None


class RozhranieTerminalu:
    def __init__(self, parovanie, e_faktury):
        self._parovanie = parovanie   # AS-ParovaniePlatieb (INT-014)
        self._e_faktury = e_faktury   # AS-AutomatickaFakturacia (INT-019)

    def spracuj(self, metoda, cesta, rola, telo_bajty) -> Odpoved:
        casti = [c for c in cesta.split("?")[0].split("/") if c]
        operacie = self._operacie(casti, telo_bajty)
        if operacie is None:
            return _chyba(404, "Cesta neexistuje", "Neznáma cesta.")
        if metoda not in operacie:
            return _chyba(405, "Metóda nie je povolená", "Metóda nie je pre túto cestu podporovaná.")
        if rola is None or not rola.strip():
            return _chyba(401, "Neprihlásený používateľ", "Chýba rola; používateľ sa musí prihlásiť.")
        try:
            return operacie[metoda](rola.strip())
        except NeopravnenyPristup as e:
            return _chyba(403, "Chýbajúce oprávnenie", str(e))
        except NeplatnyVstup as e:
            return _chyba(400, "Neplatný vstup", str(e))
        except TransakciaNenajdena as e:
            return _chyba(404, "Transakcia neexistuje", str(e))
        except FakturaNenajdena as e:
            return _chyba(404, "Faktúra neexistuje", str(e))
        except Konflikt as e:
            return _chyba(409, "Konflikt stavu", str(e), dovod=e.dovod)
        except (ZdrojNedostupny, UlozisteFakturNedostupne, UlozisteTransakciiNedostupne):
            return _chyba(503, "Služba je dočasne nedostupná", "Služba je dočasne nedostupná; zopakujte akciu.")

    def _operacie(self, casti, telo_bajty):
        """Operácie pre cestu podľa metódy, alebo None pre neznámu cestu."""
        p = self._parovanie

        def nacitat(rola):
            novych, sparovanych, preskocenych = p.nacitat(rola, telo_bajty)
            return _ok({"pocetNovych": novych, "pocetSparovanych": sparovanych,
                        "pocetPreskocenych": preskocenych})

        if casti == [ZAKLAD_NACITANI]:
            return {"POST": nacitat}
        if len(casti) == 3 and casti[0] == ZAKLAD_FAKTUR and casti[2] == "odoslania":
            e, cislo = self._e_faktury, unquote(casti[1])
            return {"GET": lambda r: _ok(odoslanie_na_json(e.stav(r, cislo))),
                    "POST": lambda r: _ok(odoslanie_na_json(e.odoslat(r, cislo, telo_bajty)))}
        if not casti or casti[0] != ZAKLAD_TRANSAKCII:
            return None
        if len(casti) == 1:
            return {"GET": lambda r: _ok({"transakcie": [transakcia_na_json(t) for t in p.zoznam(r)]})}
        if len(casti) == 2:
            return {"GET": lambda r: _ok(transakcia_na_json(p.zobrazit(r, unquote(casti[1]))))}
        if len(casti) == 3 and casti[2] == "parovania":
            return {"POST": lambda r: _ok(transakcia_na_json(p.sparovat(r, unquote(casti[1]), _json(telo_bajty))))}
        if len(casti) == 3 and casti[2] == "zrusenia-parovania":
            return {"POST": lambda r: _ok(transakcia_na_json(p.zrusit(r, unquote(casti[1]), telo_bajty)))}
        return None

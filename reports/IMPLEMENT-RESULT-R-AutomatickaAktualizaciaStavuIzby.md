# IMPLEMENT_CHANGE výsledok – R-AutomatickaAktualizaciaStavuIzby

Mode: IMPLEMENT_CHANGE, specification baseline 0.2.0, B-01. Approved contract: `stav-izby` 0.1.0 (approval: Flóra, 2026-11-22). Plán: `IMPLEMENT-PLAN-R-AutomatickaAktualizaciaStavuIzby.md`.
Stav: **candidate code a tests – čaká na ľudskú kontrolu a potvrdenie business významu.**

## Čo sa zmenilo
| Súbor | Zmena |
|---|---|
| `src/udrzba_a_servis/domena.py` | `StavIzby`, `zaznamenaj_stav_izby`, `stav_izby_bez_zaznamu` (BR-008, BR-009, BR-010) |
| `src/udrzba_a_servis/uloziste.py` | port `UlozisteStavovIzieb`, `PametoveUlozisteStavovIzieb` (atomický zápis pod zámkom, BR-011) |
| `src/udrzba_a_servis/sluzby.py` | `RealTimeStavIzbiebSluzba` (AS-RealTimeStavIzieb): `zobrazit`, `zoznam`, `zaznamenat` (BR-006) |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | tri cesty `/stavy-izieb…`, JSON tvar `StavIzby`; konštruktor dostal tretiu službu |
| `tests/podpora.py` | úložisko izieb s simuláciou nedostupnosti, pomocníci, nový konštruktor |
| `tests/test_stav_izby_akceptacia.py` | 1 test na scenár SC-018..SC-032 (15 testov) |
| `tests/test_stav_izby_contract.py` | cesty, operationId a všetkých 14 dokumentovaných kódov z approved contractu |
| `tests/test_stav_izby_domena_uloziste.py` | BR-008/009/010 unit, BR-006 služba, BR-011 súbeh (8 paralelných zápisov, uspeje jeden) |

Nezmenené: approved contract, mapping, approval, spec, ADR, `test_hranice.py`, `test_contract.py`, ticketová časť kódu (okrem rozšírenia smerovania a konštruktora rozhrania).

## Quality gates
- `python -m unittest discover -s tests`: **65 testov OK** (pred zmenou 34).
- Hranice (`test_hranice.py`): PASS – `udrzba_a_servis` nezávisí od `hotelova_aplikacia`, iba štandardná knižnica, žiadna nová dependency.
- Contract: cesty `{/stavy-izieb, /stavy-izieb/{cisloIzby}, /stavy-izieb/{cisloIzby}/zmeny-stavu}`, 3 operationId a 14 dvojíc (operácia, kód) zodpovedajú approved contractu; každý kód je vyvolaný so správnym typom obsahu (`application/problem+json` pre chyby).
- Neoverené: formálna validácia YAML/OpenAPI nástrojom (parser nie je k dispozícii), test cez reálnu sieť mimo lokálneho servera, výkon.

## Traceability summary
| Scenario / rule | Test |
|---|---|
| SC-018, 019, 021, 023, 024, 025, 026, 028 (US-003) | `test_stav_izby_akceptacia.US003.test_SC_0xx_*` |
| SC-020, 022, 027, 029, 030, 031, 032 (US-004) | `test_stav_izby_akceptacia.US004.test_SC_0xx_*` |
| BR-006 | SC-020..022, 031; `SluzbaStavuIzbyTest.test_recepcny_iba_cita` |
| BR-007 | SC-024 (ticket sa uzavrie, stav izby zostane VUdrzbe) |
| BR-008 | SC-025, SC-026; `DomenaStavuIzbyTest`, `SluzbaStavuIzbyTest.test_neplatny_vstup_nemeni_stav` |
| BR-009 | SC-027, SC-030 (zoznam iba zaznamenaných); `test_izba_sa_neoveruje_a_nema_404` |
| BR-010 | SC-028; `test_tvar_stavu_izby` |
| BR-011 | `SubehStavuIzbyTest` (scenár nemá; schválené ako prijatá poznámka O2) |
| QR-003 | SC-020, 021, 023, 032 (503, bez retry) |
| QR-004 | SC-022, 029, 031; `test_poradie_kontrol` (401 → 403 → 400 → 409, ADR-004) |
| Contract `stav-izby` | `test_stav_izby_contract.py` |

Návrh riadkov do `traceability.yaml` (zapíše človek): `stav-izby` → tests/test_stav_izby_contract.py; SC-018..SC-032 → tests/test_stav_izby_akceptacia.py; BR-008..BR-010 → tests/test_stav_izby_domena_uloziste.py; BR-011 → tests/test_stav_izby_domena_uloziste.py; AC-UdrzbaAServis → tests/test_hranice.py (už existuje).

## Poznámky na ľudskú pozornosť (nie sú DECISION REQUIRED)
- Číslo izby sa v ceste URL-dekóduje a inak neobmedzuje (contract: `minLength 1`, existencia sa neoveruje).
- Zoznam izieb je v poradí prvého zápisu; contract poradie neurčuje.
- Úložisko je in-memory, dáta sa po reštarte stratia (ADR-004/005); PostgreSQL adaptér je mimo rozsahu.
- Business význam potvrdzuje owner Requirementu (ACT-PracovnikUdrzby / Flóra).

## Decision required / ADR
DECISION REQUIRED: žiadne. Nový ADR draft nepripravujem: žiadna nová technológia, komponent ani integračný štýl (ADR-005, ADR-004).

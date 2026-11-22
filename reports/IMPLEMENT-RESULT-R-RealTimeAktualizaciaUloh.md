# IMPLEMENT_CHANGE výsledok – R-RealTimeAktualizaciaUloh

Mode: IMPLEMENT_CHANGE, specification baseline 0.3.0, B-01. Approved contract: `servisne-tickety` 0.1.1 (bez zmeny). Plán: `IMPLEMENT-PLAN-R-RealTimeAktualizaciaUloh.md`.
Stav: **candidate tests – čaká na ľudskú kontrolu a potvrdenie business významu.**

## Čo sa zmenilo
| Súbor | Zmena |
|---|---|
| `tests/test_real_time_uloh_akceptacia.py` | nový: 3 acceptance testy (SC-033, SC-034, SC-035) |
| `src/**` | **bez zmeny** – existujúca implementácia (ADR-002/003/004, synchronné čítanie aktuálneho stavu z úložiska) už vyhovuje; testy prešli na prvý beh |

Nezmenené: approved contract, mapping, approval, spec, ADR, `tests/podpora.py`, ostatné testy, component boundaries.

## Quality gates
- `python -m unittest discover -s tests`: **68 testov OK** (pred zmenou 65).
- Hranice: `test_hranice.py` PASS (žiadna zmena importov ani kódu).
- Contract testy `test_contract.py` (servisne-tickety) PASS, nezmenené.
- Neoverené: test nad reálnou sieťou a pri súbehu mimo lokálneho servera, formálna validácia OpenAPI (nástroj nie je k dispozícii).

## Traceability summary
| Scenario / QR | Test | Operácie approved contractu |
|---|---|---|
| SC-033 (US-005) | `US005.test_SC_033_recepcny_vidi_zmenu_stavu_pri_najblizsom_zobrazeni` | `zmenitStavServisnehoTicketu`, `zobrazitServisnyTicket` (INT-001, BR-001) |
| SC-034 (US-006) | `US006.test_SC_034_pracovnik_udrzby_vidi_novy_ticket_pri_najblizsom_zobrazeni` | `vytvoritServisnyTicket`, `zobrazitServisneTickety` (INT-002, BR-002) |
| SC-035 (US-006) | `US006.test_SC_035_pracovnik_udrzby_vidi_zmenu_stavu_pri_najblizsom_zobrazeni` | `zmenitStavServisnehoTicketu`, `zobrazitServisnyTicket` (INT-002, BR-002) |
| QR-005 | SC-033, SC-034, SC-035 | – |
| QR-001 (nedostupnosť), QR-002 (autentifikácia) | už pokryté SC-011, SC-016, SC-017 | – |

Návrh riadkov do `traceability.yaml` (zapíše človek): `SC-033`, `SC-034`, `SC-035` → `tests/test_real_time_uloh_akceptacia.py`; `QR-005` → `tests/test_real_time_uloh_akceptacia.py`. Vo `traceability.yaml` k tomu doteraz nie sú riadky na test (kontrolované pred zápisom).

## Poznámky na ľudskú pozornosť (nie DECISION REQUIRED)
- Kód sa nemenil, lebo správanie vyplýva z už implementovaného čítania; testy sú nový dôkaz, nie nová funkcia. Pri budúcej zmene úložiska (napr. cache alebo PostgreSQL adaptér, mimo rozsahu) by tieto testy ochránili požiadavku QR-005.
- Test SC-033 a SC-035 používajú rovnaký predpoklad (prevzatie ticketu) a líšia sa čítajúcou rolou, tak ako sú scenáre formulované.
- `approval.yaml` k `servisne-tickety` má `specification_version: 0.1.0` (baseline je 0.3.0); contract sa nezmenil.
- Business význam potvrdzuje owner Requirementu (ACT-PracovnikUdrzby / Flóra).

## Decision required / ADR
DECISION REQUIRED: žiadne. ADR draft nie je potrebný (žiadna nová technológia, hranica ani integračný štýl).

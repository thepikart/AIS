# IMPLEMENT_CHANGE výsledok – R-CentralizovanyMonitorovaciATicketSystem

Baseline 0.12.0 / B-02, contracts `it-tickety` a `monitorovanie` 0.1.0. Candidate code; business význam potvrdzuje človek.

## Zmeny code a testov
| Súbor | Zmena |
|---|---|
| `src/monitorovaci_system/` (nový) | IT ticket, in-memory úložisko, práca s ticketmi, kontrola dostupnosti, HTTP rozhranie a server |
| `tests/podpora_monitoring.py`, `tests/test_it_tickety_*.py` (nové) | náhrada cieľov, akceptačné, contract a hraničné testy |
| `tests/test_hranice.py` | monitoring neimportuje komponenty a komponenty neimportujú monitoring |
| `spec/traceability/traceability.yaml` | 39 nových väzieb |

Approved contracts, `components.yaml` a code ostatných komponentov sa nemenili.

## Quality gates
- Celá sada: 419 testov, 0 zlyhaní (`py -B -m unittest discover -s tests`).
- Po celej sade pribudlo čítanie tela po častiach (chunked) a jeho test; znova prešli testy `test_it_tickety*` a `test_hranice*`.
- Scenáre SC-232..246 majú akceptačný test.
- Contract testy: cesty, operationId, stavové kódy, polia ticketu, ciele.

## Čo nie je súčasťou
- **Skutočná kontrola cieľov:** protokol ani interval sa neurčujú (ADR-012). `MonitorovanieSluzba` dostáva funkciu `zistit_dostupnost`; v testoch je to náhrada. HTTP klient ani plánovač nevznikol.
- Spúšťací bod aplikácie: rozhranie a službu skladajú iba testy, ako doteraz.
- Prihlásenie: rozhranie iba číta X-Role (contract-design-profile, security.it_tickets).
- In-memory úložisko: po reštarte sa tickety stratia (DEC-8).
- Monitorovací systém je podľa Technology view na tom istom Aplikačnom serveri ako hosting aplikácie.

## Traceability summary
R-CentralizovanyMonitorovaciATicketSystem → US-026, US-027 → BR-066..073, QR-026, QR-027 → SC-232..246 → operácie `it-tickety` a `monitorovanie` → `tests/test_it_tickety_akceptacia.py`.

## ADR
Nový ADR nevznikol.

## Doplnenie po VERIFY_CHANGE (2026-12-14)
- F-1: popis s osamoteným surrogate znakom sa zamietne (400) ešte pred uložením (`src/monitorovaci_system/sluzby.py`); platný pár surrogate sa prijíma. Pribudli dva testy, prvý pred opravou zlyhal.
- Celá sada po oprave: 422 testov, 0 zlyhaní.
- F-2 sa neopravoval (contract dialekt regexu neurčuje).
- Approved contracts ani specification sa nemenili.

# IMPLEMENT_CHANGE výsledok – R-NastrojNaFlexibilnuSpravuCennikov

Mode: IMPLEMENT_CHANGE, specification baseline 0.7.0, architektonický baseline B-02.
Approved contract: `sprava-cennikov` 0.1.0 (nemenený v tejto úlohe). Candidate code a tests; business význam ešte nepotvrdil človek.

## Zmenené súbory
| Súbor | Obsah |
|---|---|
| `src/manazment_a_cenotvorba/` | nový balík AC-ManazmentACenotvorba: doména, in-memory úložisko, služba |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | cesty `/cenniky…`; presný zápis cien do JSON; odpoveď 204 bez tela |
| `tests/podpora.py`, `tests/test_hranice.py` | prostredie pre cenníky, hranice nového komponentu |
| `tests/test_cennik_akceptacia.py` | test na každý scenár SC-100..127 |
| `tests/test_cennik_contract.py` | cesty, metódy, operationId, dokumentované kódy a polia odpovede |
| `tests/test_cennik_domena_uloziste.py` | ceny, tvar vstupu, poradie kontrol, súbežná aktivácia |
| `spec/traceability/traceability.yaml` | väzby operácií na scenáre a testy |

## Quality gates
| Kontrola | Výsledok |
|---|---|
| `python -m unittest discover -s tests` | PASS, 213 testov (pred zmenou 175) |
| Component boundaries (nový komponent bez závislostí, iné ho nepoužívajú) | PASS |
| Iba štandardná knižnica (ADR-004) | PASS |
| Úplná validácia odpovedí voči OpenAPI schéme | UNKNOWN (testy overujú kódy, typ obsahu a názvy polí) |
| Deployable Artifact | not applicable (DEC-21) |

## Obmedzenia
- Úložisko je in-memory, dáta sa po reštarte stratia (ADR-004, DEC-4).
- Prihlásenie sa neimplementuje; rola sa preberá z hlavičky X-Role (profil).
- Horný limit ceny ani dĺžky textov spec neurčuje, preto nie sú.
- Typ izby sa porovnáva cez `casefold`; Unicode normalizácia sa nerobí.
- Pri neznámej ceste alebo metóde vracia rozhranie 404 alebo 405 ako pri existujúcich cestách.

## Traceability summary
G-OptimalizaciaCienAVynosov → R-NastrojNaFlexibilnuSpravuCennikov → US-013..015 → BR-025..033, QR-012..014 → SC-100..127 → `sprava-cennikov` (INT-008, INT-009) → AC-ManazmentACenotvorba → tests.

## ADR
Nový ADR nevznikol.

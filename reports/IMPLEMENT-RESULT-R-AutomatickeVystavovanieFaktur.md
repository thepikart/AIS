# IMPLEMENT_CHANGE výsledok – R-AutomatickeVystavovanieFaktur

Mode: IMPLEMENT_CHANGE, specification baseline 0.8.0, architektonický baseline B-02.
Approved contract: `fakturacia` 0.1.0 (nemenený). Candidate code a tests; business význam ešte nepotvrdil človek.

## Zmenené súbory
| Súbor | Obsah |
|---|---|
| `src/fakturacia_a_uctovnictvo/` | nový balík AC-FakturaciaAUctovnictvo: doména, porty, in-memory úložisko, služba |
| `src/evidencia_spotreby/` | nový balík AC-EvidenciaSpotreby: čítanie konzumných lístkov |
| `src/recepcia_a_rezervacie/pre_fakturaciu.py` | čítanie rezervácie a mena hosťa (INT-012) |
| `src/recepcia_a_rezervacie/domena.py` | `typ_izby` rezervácie (nepovinný parameter) |
| `src/hotelova_aplikacia/vnutorne_volania.py` | adaptéry INT-011, INT-012, INT-013 |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | cesty `/faktury…`; príliš hlboko vnorený JSON je teraz 400 aj pri starších cestách s týmto pomocníkom |
| `tests/podpora.py`, `tests/test_hranice.py` | prostredie pre fakturáciu, hranice nových komponentov |
| `tests/test_fakturacia_*.py` | acceptance (SC-128..155), contract, doména a úložisko |
| `spec/traceability/traceability.yaml` | väzby operácií na scenáre a testy |

## Quality gates
| Kontrola | Výsledok |
|---|---|
| `py -m unittest discover -s tests` | PASS, 257 testov (pred zmenou 213) |
| Component boundaries (fakturácia číta iba cez porty, nové balíky používa iba AC-HotelovaAplikacia) | PASS |
| Iba štandardná knižnica (ADR-004) | PASS |
| Úplná validácia odpovedí voči OpenAPI schéme | UNKNOWN (testy overujú kódy, typ obsahu a názvy polí) |
| Deployable Artifact | not applicable |

## Obmedzenia
- Úložiská sú in-memory: po reštarte sa faktúry stratia a číselný rad začne od 0001 (ADR-004).
- Po 9999. faktúre v roku by číslo malo päť číslic a nezodpovedalo by schéme (prijaté ako známy limit, N6).
- Konzumné lístky a typ izby rezervácie sa do systému vkladajú iba priamo do úložiska; ich evidovanie je mimo rozsahu.
- Prihlásenie sa neimplementuje; rola sa preberá z hlavičky X-Role (profil).

## Traceability summary
G-AutomatizaciaVyplnaniaUdajov → R-AutomatickeVystavovanieFaktur → US-016, US-017 → BR-034..044, QR-015..017 → SC-128..155 → `fakturacia`, `fakturacia-zdroje` (INT-010..013) → AC-FakturaciaAUctovnictvo, AC-EvidenciaSpotreby → tests.

## ADR
Nový ADR nevznikol.

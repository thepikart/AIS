# IMPLEMENT_CHANGE výsledok – R-PrepojenieSoStatnymPortalomEFaktur

Baseline 0.11.0 / B-02, contract `e-faktury` 0.1.0. Candidate code; business význam potvrdzuje človek.

## Zmeny code a testov
| Súbor | Zmena |
|---|---|
| `src/fakturacia_a_uctovnictvo/e_faktury.py` (nový) | stav odoslania, služba odoslania a čítania stavu |
| `src/fakturacia_a_uctovnictvo/porty.py` | port na štátny portál |
| `src/fakturacia_a_uctovnictvo/uloziste.py` | evidencia odoslania pri faktúre, jediné prebiehajúce odoslanie |
| `src/fakturacia_a_uctovnictvo/rozhranie_terminalu.py` | POST a GET /faktury/{cisloFaktury}/odoslania |
| `src/integracna_brana/e_faktury.py` (nový) | implementácia portu |
| `tests/` | náhrada portálu, tri nové testovacie súbory, rozšírený test hraníc brány |
| `spec/traceability/traceability.yaml` | 40 nových väzieb |

Approved contracts, `components.yaml` a operácie fakturácie a párovania sa nemenili.

## Quality gates
- 392 testov, 0 zlyhaní (`py -B -m unittest discover -s tests`); pred zmenou 370.
- Scenáre SC-219..231 majú akceptačný test.
- Contract testy: cesty, operationId, stavové kódy, polia odpovede a portu.
- Test hraníc: brána závisí iba od portu fakturácie, fakturácia od brány nezávisí.
- traceability.yaml sa dá načítať.

## Čo nie je súčasťou
- **Skutočné volanie portálu cez REST/HTTPS (DEC-8):** protokol skutočného portálu sa neurčuje (ADR-011), preto brána volá objekt s metódou `odoslat` a v testoch je to náhrada. Prístupové údaje a ich konfigurácia preto nevznikli.
- Časový limit čakania na portál sa neurčuje (N8). Kým volanie neskončí, ďalšie odoslanie tej istej faktúry dostane 409.
- In-memory úložisko: po reštarte sa stratí stav odoslania a číslovanie faktúr (DEC-13).
- Spúšťací bod aplikácie: rozhranie skladajú iba testy, ako doteraz.

## Traceability summary
R-PrepojenieSoStatnymPortalomEFaktur → US-024, US-025 → BR-060..065, QR-024, QR-025 → SC-219..231 → e-faktury.odoslatEFakturu, e-faktury.zobrazitStavOdoslania, statny-portal → `tests/test_efaktury_akceptacia.py`.

## ADR
Nový ADR nevznikol.

## Doplnenie po VERIFY_CHANGE (2026-12-14)
- F-1: do Requirementu pribudlo DEC-14. REST/HTTPS ostáva zamýšľaný spôsob, candidate code končí na rozhraní brány s náhradou.
- F-2: `test_sc230_obsah_e_faktury` porovnáva hodnoty s faktúrou a pribudol test opakovaného odmietnutia.
- Code v `src/` a approved contract sa nemenili.

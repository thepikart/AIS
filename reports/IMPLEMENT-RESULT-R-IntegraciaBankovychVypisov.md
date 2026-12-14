# IMPLEMENT_CHANGE výsledok – R-IntegraciaBankovychVypisov

Mode: IMPLEMENT_CHANGE, specification baseline 0.9.0, B-02, contract `parovanie-platieb` 0.1.0.
Plán: [IMPLEMENT-PLAN](IMPLEMENT-PLAN-R-IntegraciaBankovychVypisov.md). Candidate code čaká na VERIFY_CHANGE a na potvrdenie business významu človekom.

## Zmeny
| Súbor | Obsah |
|---|---|
| `src/fakturacia_a_uctovnictvo/parovanie.py` | DO-BankovaTransakcia, posúdenie platby (BR-046, N3, N4), služba AS-ParovaniePlatieb |
| `src/fakturacia_a_uctovnictvo/porty.py` | port na bankový systém (INT-015) |
| `src/fakturacia_a_uctovnictvo/uloziste.py` | in-memory transakcie; atomické načítanie, párovanie a zrušenie |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | päť operácií contractu |
| `tests/podpora.py`, `tests/test_parovanie_*.py` | náhrada banky, 40 nových testov |
| `spec/traceability/traceability.yaml` | 59 väzieb: operácie → scenáre → testy, rules → testy |

Approved contracty, `components.yaml` a ostatné komponenty sa nemenili. Nová závislosť medzi komponentmi nevznikla.

## Quality gates
| Kontrola | Výsledok |
|---|---|
| `py -m unittest discover -s tests` | PASS, 304 testov (264 pôvodných + 40 nových) |
| Acceptance test pre každý scenár SC-158..179 | PASS |
| Cesty, operationId, stavové kódy a polia voči approved contractu | PASS (kontrola textu YAML) |
| Hranice komponentu (`tests/test_hranice.py`) | PASS |
| Validácia odpovedí voči OpenAPI 3.1 schéme | UNKNOWN (validátor nie je nainštalovaný) |
| Skutočné napojenie na banku | not applicable (ADR-008, mimo rozsahu) |

## Implementačné voľby (v rámci contractu)
- Ak banka vráti v jednom načítaní ten istý identifikátor dvakrát, uloží sa prvá platná platba v poradí od banky a ďalšie sa rátajú ako preskočené (BR-045).
- Automaticky spárovaná transakcia má rolu a čas z načítania.

## Obmedzenia
- Reálny adaptér banky nevzniká; port implementuje iba náhrada v testoch.
- Úložisko je in-memory (ADR-004): po reštarte sa stratia transakcie aj faktúry a číselný rad začne od 0001, takže staré platby by sa mohli spárovať s novými faktúrami s rovnakým číslom. Pre prevádzku treba trvalé úložisko a nové rozhodnutie.

## ADR
Nový ADR nevznikol.

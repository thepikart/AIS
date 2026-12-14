# IMPLEMENT_CHANGE výsledok 2 – R-IntegraciaBankovychVypisov

Baseline 0.9.0 / B-02, contract `parovanie-platieb` 0.2.0. Candidate code; business význam potvrdzuje človek.

## Schválený vstup
Adriana 2026-12-14: „approve ADR-009, the draft changes and contract 0.2.0“. Stav ADR-009 (Accepted) a ADR-008 (Superseded) zapísala AI na základe tohto pokynu.

## Zmeny specification a contractu
| Súbor | Zmena |
|---|---|
| ADR-009, ADR-008 | Accepted, Superseded |
| requirements.yaml | DEC-6 (Rozhranie terminálu), DEC-19 (port implementuje brána) |
| interactions.yaml | INT-014, INT-015 |
| components.yaml | doplnená AC-IntegracnaBrana, upravené model_notes fakturácie |
| service-realization, technology-context | poznámky podľa ADR-009 |
| parovanie-platieb (4 súbory) | 0.2.0: vystavuje AI-RozhranieTerminalu, port poskytuje AC-IntegracnaBrana; operácie bez zmeny |
| traceability.yaml | 7 nových väzieb (F-2 a brána) |
| draft v2 | označený ako zapracovaný |

## Zmeny code a testov
| Súbor | Zmena |
|---|---|
| `src/integracna_brana/` (nový) | implementuje port; každé zlyhanie banky je `BankovySystemNedostupny` |
| `src/fakturacia_a_uctovnictvo/rozhranie_terminalu.py` (nový) | AI-RozhranieTerminalu, päť operácií |
| `recepcne_rozhranie.py` | operácie párovania odstránené (stav spred fa08378); server číta aj telo posielané po častiach (F-3) |
| `porty.py` | odkaz na ADR-009 |
| `tests/` | druhý server pre terminál, testy hraníc brány, atomickosti, DEC-14, DEC-15, chunked |

Oprava F-3 je v spoločnom serveri, preto platí pre všetky HTTP contracty: telo posielané po častiach sa už neignoruje.

## Výsledok
314 testov, 0 zlyhaní (`py -B -m unittest discover -s tests`). Overenie: `VERIFY-R-IntegraciaBankovychVypisov-2.md`.

## Čo nie je súčasťou
- Skutočný adaptér banky; bankový systém je náhrada.
- E-faktúry z väzby fakturácia – brána (R-PrepojenieSoStatnymPortalomEFaktur).
- Spúšťací bod aplikácie: obe rozhrania skladajú iba testy, ako doteraz.

# VERIFY_CHANGE report 2 – R-RESTAPIRozhranie

Mode: VERIFY_CHANGE, specification baseline 0.10.0, B-02, contract `ota-rozhranie` 0.2.0. Overený je pracovný strom nad commitom `dcc89e9` (zmeny ešte nie sú commitnuté).
Nadväzuje na [prvý report](VERIFY-R-RESTAPIRozhranie.md). Zmeny aj verifikáciu robil ten istý autor (AI).

**Súhrn:** 0 FAIL, 3 UNKNOWN.

## Čo sa zmenilo od prvého reportu
Človek (Adriana, 2026-12-14) schválil D-1 až D-6 a postup specification → contract → code → verifikácia.

| Rozhodnutie | Zmena |
|---|---|
| D-1 (F-1) | komponenty vyvolávajú `ZdrojNedostupny`, ako uvádza contract |
| D-2 (DEC-26, O-1) | kľúč sa overí pred čítaním tela; telo najviac 16 384 bajtov; požiadavka najviac 10 sekúnd |
| D-3 (DEC-27, O-2) | pobyt najviac 90 dní vrátane prvého aj posledného |
| D-4 | business význam potvrdený |
| D-5 (O-5) | opravené neaktuálne poznámky v `actors-processes.yaml`, `data-objects.yaml`, `components.yaml` |
| D-6 (O-3, O-4) | bez zmeny |

Contract 0.2.0 pridáva limity do popisu a mapovanie nových scenárov; operácie, polia a stavové kódy sa nemenia. Sprísnenie vstupu je breaking change schválená človekom; nasadený konzument neexistuje.

## Kontroly

| Kontrola | Výsledok | Dôkaz |
|---|---|---|
| Syntax YAML, Python | PASS | 44 YAML, 61 Python súborov |
| IDs, jedinečnosť | PASS | žiadne duplicitné ani chýbajúce ID |
| Traceability Requirement → story → SC → test | PASS | 39 scenárov SC-180..218; 207 súvisiacich väzieb bez nerozloženého konca |
| Mapping = `x-*` v OpenAPI | PASS | bez rozdielu |
| Hranice komponentov | PASS | `tests/test_hranice*.py`; nové závislosti nevznikli |
| Názvy chýb vnútorných volaní (F-1) | PASS | `ZdrojNedostupny` v `prijem_objednavok.py` a `manazment_a_cenotvorba/sluzby.py` |
| Odpovede voči schémam a Content-Type | PASS | sonda: všetky stavové kódy oboch operácií |
| Request voči contractu | PASS | 120 variant; dva rozdiely (`od`, `do` = 9999-12-31) zodpovedajú pravidlám `od ≤ do` a 90 dní, ktoré schéma nevyjadruje |
| Test pre každý scenár | PASS | `test_sc_180` až `test_sc_218` |
| Celá sada | PASS | 370 testov |
| Súbeh (BR-056, BR-057) | PASS | 200 kôl po 8 vlákien bez chyby |
| Neoverená požiadavka s deklarovaným telom 1 GB | PASS | 401 okamžite |
| Limit tela | PASS | 16 384 bajtov prijatých, 16 385 je 400; chunked nad limit je 400 |
| Časový limit | PASS | nedokončené telo ukončené po 10,0 s, pomaly posielané hlavičky po 10,5 s |
| Pobyt 90 / 91 dní | PASS | 201 / 400 |
| Potvrdenie business významu (DoD) | PASS | D-4 |
| OpenAPI dokument voči meta-schéme 3.1 | UNKNOWN | validátor nie je nainštalovaný |
| Application Usage: služba → Zverejnenie cien | UNKNOWN | views väzbu nezobrazujú (N-1, doplní vlastník modelu) |
| Dependency brána → Manažment a cenotvorba vo views | UNKNOWN | views väzbu nezobrazujú (N-1) |

## Pozorovania

| Č. | Pozorovanie |
|---|---|
| O-7 | Po odmietnutí brána zvyšok tela zahodí (najviac 1 MiB, v rámci 10 s) a nespracuje ho, aby klient dostal odpoveď a nie reset spojenia. Pri väčšom tele môže klient namiesto odpovede vidieť prerušené spojenie. |
| O-8 | Počet súbežných spojení sa neobmedzuje; specification ho neurčuje (DEC-10). |
| O-3, O-4 | Ostávajú podľa D-6. |

## Stav otvorených otázok a ADR
Contract nemá nerozhodnuté otázky. ADR-010 je Accepted; nový ADR nevznikol. Mimo tejto zmeny ostáva zadanie rezervácie recepčným (DEC-24) a doplnenie dvoch väzieb do modelu (N-1).

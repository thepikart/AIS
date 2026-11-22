# IMPLEMENT_CHANGE – výsledok (R-EvidenciaServisnychTicketov)

Stav: **CANDIDATE – čaká na ľudskú kontrolu a potvrdenie business významu.** Mode: IMPLEMENT_CHANGE, spec 0.1.0, B-01, approved contract servisne-tickety 0.1.0, ADR-004 (Accepted).
Approved contract, spec ani component boundaries som nemenil.

## Vytvorené súbory

| Súbor | Zodpovednosť | Trasovanie |
|---|---|---|
| `src/udrzba_a_servis/domena.py` | DO-UdrzbovaPoziadavka, stavy, lifecycle, append-only história | LC-DO-UdrzbovaPoziadavka, BR-003, BR-004 |
| `src/udrzba_a_servis/uloziste.py` | port úložiska + in-memory implementácia (atomická zmena pod zámkom) | ADR-004, BR-005, QR-001 |
| `src/udrzba_a_servis/sluzby.py` | AS-ServisneTickety (INT-001, ACT-Recepcny), AS-SpravaUlohAPoziadaviekUdrzby (INT-002, ACT-PracovnikUdrzby); autorizácia, validácia | BR-001, BR-002, BR-005, QR-002 |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | AI-RecepcneRozhranie: 4 operácie contractu, `X-Role`, problem-details | ADR-002, ADR-003, profil |
| `tests/podpora.py`, `test_domena.py`, `test_akceptacia.py`, `test_contract.py`, `test_hranice.py` | unit, acceptance (SC-001..017), contract, hranice komponentov | contract, SC, ADR-004 |

Spustenie: `python -m unittest discover -s tests` (iba štandardná knižnica).

## Quality gates

- PASS: 33 testov, všetky prešli (Python 3.14.7 na tomto stroji).
- PASS: pokrytie scenárov – 17/17 SC z `.feature` súborov má vlastný test (kontrolované skriptom).
- PASS: contract testy – cesty, operationId a dokumentované kódy v approved contracte sa presne zhodujú s vyvolanými prípadmi (každý z 20 kódov vyvolaný, typ obsahu `application/json` / `application/problem+json`).
- PASS: component boundaries – AC-UdrzbaAServis neimportuje z AC-HotelovaAplikacia; žiadne tretie strany.
- PASS: ADR-004 – neznáma rola 403, chýbajúca rola 401, poradie kontrol 401 → 403 → 400 → 404 → 409.
- UNKNOWN: beh na Python 3.12 (ADR-004 uvádza 3.12+; testované iba na 3.14).
- UNKNOWN: formálna validácia odpovedí voči OpenAPI schéme (bez tretích strán nie je k dispozícii; tvar odpovede overujú ručné asercie).

## Pozorovania pre človeka (nič z toho som nerozhodoval)

1. **Mimo contractu:** neznáma cesta → 404 a nepodporovaná metóda → 405 (problem-details) sú nevyhnutné HTTP správanie, v contracte nie sú. Neočakávaná výnimka (500) nie je ošetrená.
2. **Bez spustiteľného servera:** `vytvor_server()` existuje, no neexistuje entry point, port ani konfigurácia (spec ich neurčuje; deployable Artifact sa podľa ADR-004 nevytvára). `config/` je prázdny.
3. **In-memory úložisko:** dáta sa po reštarte stratia; PostgreSQL adaptér a schéma sú mimo rozsahu (ADR-004).
4. **Application Usage O4:** vzťah AS-ServisneTickety ↔ AI-RecepcneRozhranie v AU view stále nie je; implementácia vychádza z ADR-003.
5. **Approved contract** v popisoch ešte odkazuje na „otvorený bod O1" (uzavretý pridaním `idTicketu` do DO); úprava by bola nová verzia contractu.
6. **Čítanie podľa role:** ACT-Recepcny číta cez AS-ServisneTickety, ACT-PracovnikUdrzby cez AS-SpravaUlohAPoziadaviekUdrzby (mapovanie z contractu); `historiaStavov.kym` je rola (ADR-003).

## Traceability summary

R-EvidenciaServisnychTicketov → AS-ServisneTickety / AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis (`src/udrzba_a_servis`) a AC-HotelovaAplikacia / AI-RecepcneRozhranie (`src/hotelova_aplikacia`) → servisne-tickety 0.1.0 (4 operácie) → BR-001..005, QR-001/002 → SC-001..017 → `tests/test_akceptacia.py`, `test_contract.py`, `test_domena.py`, `test_hranice.py`.

## ADR

Nový draft ADR nie je potrebný: technologické voľby a úložisko pokrýva Accepted ADR-004. Trvalé úložisko v PostgreSQL a nasadenie vyžadujú samostatné rozhodnutie (a prípadný ADR).

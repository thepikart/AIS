# IMPLEMENT_CHANGE výsledok – R-InteraktivnyKalendarObsadenosti

Candidate code a tests; nič nie je schválené. Človek potvrdzuje business význam zmeny.

## Pochopenie úlohy
Implementovať najmenší candidate code a tests pre approved contract `kalendar-obsadenosti` 0.1.0 (INT-005; INT-006 podľa ADR-006), bez zmeny approved contractov a component boundaries.

## Režim a specification baseline
IMPLEMENT_CHANGE, spec 0.5.0, B-01. Prompt uvádza „Approved contract: servisne-tickety 0.1.1 (nový contract nevznikol)“. To nesedí so stavom repozitára: `kalendar-obsadenosti` 0.1.0 je approved (Adriana, 2026-11-23, commit 8f8a2a6). Implementovala som podľa neho; `servisne-tickety` a `stav-izby` ostali nezmenené. Prompt `spec/prompts/implement-change.md` treba opraviť človekom.

## Použité autoritatívne vstupy
Approved contract, mapping a approval `kalendar-obsadenosti`; approved `stav-izby` (iba čítanie); requirements.yaml (DEC-1..19), business-rules (BR-012..018), quality-requirements (QR-006..008), lifecycles (LC-DO-ZaznamRezervacie), components, data-objects, interactions, ADR-003..006; features US-007..010 (SC-036..078). Obrázky B-01 podľa PREPARE_SPEC (nezmenené).

## Chýbajúce informácie alebo rozpory
- Žiadne rozhodnutie nechýba; DECISION REQUIRED nevzniká.
- Rozpor v prompte (vyššie).
- Väzba AC-RecepciaARezervacie → AC-UdrzbaAServis nie je v ACO/AST; vychádza z DEC-5, DEC-12, ADR-006 (Accepted).
- `tests/test_hranice.py`: do `LOKALNE` som pridala `recepcia_a_rezervacie`, aby stdlib kontrola pokrývala aj nový balík (bez povolenia novej závislosti). Existujúci test spadol, kým nový balík nebol medzi lokálnymi.

## Impact analysis
Podľa `IMPLEMENT-PLAN-R-InteraktivnyKalendarObsadenosti.md`; skutočné zmeny zodpovedajú plánu.

## Navrhovaný výstup
| Súbor | Zmena |
|---|---|
| `src/recepcia_a_rezervacie/` (`domena`, `porty`, `uloziste`, `sluzby`) | nový komponent AC-RecepciaARezervacie: LC-DO-ZaznamRezervacie, príznaky BR-012, kalendár, detail, check-in, check-out; nezávisí od AC-UdrzbaAServis ani AC-HotelovaAplikacia |
| `src/hotelova_aplikacia/vnutorne_volania.py` | nový adaptér INT-006: iba čítanie `RealTimeStavIzbiebSluzba` pod rolou ACT-Recepcny |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | doplnené 4 operácie podľa contractu, 4. voliteľný parameter konštruktora, `dovod` v 409; existujúce správanie nezmenené |
| `tests/podpora.py`, `tests/test_hranice.py` | doplnenie úložiska rezervácií a pomocníkov; `LOKALNE` rozšírené o nový balík |
| `tests/test_kalendar_akceptacia.py` | 43 testov, jeden na každý scenár SC-036..078 |
| `tests/test_kalendar_contract.py` | cesty, operationId, všetkých 22 dvojíc (operácia, kód) z contractu, tvar odpovedí, poradie kontrol (DEC-19), dovod |
| `tests/test_kalendar_domena_uloziste.py`, `tests/test_hranice_kalendar.py` | lifecycle, príznaky dňa, súbeh BR-018, hranice komponentov |

Nemenené: approved contracty, mapping, approval, spec súbory, `src/udrzba_a_servis/*`.
Nevytvára sa: vytváranie rezervácií cez API (DEC-9), Hlásenie pobytu (DEC-16), deployable Artifact, nový ADR, databázový návrh, nová dependency.
Úložisko je in-memory (ADR-004), dáta sa po reštarte stratia; rezervácie sa do testov vkladajú priamo do úložiska.

## Validation results
- PASS: `python -m py_compile src/*/*.py tests/*.py` bez chyby.
- PASS: `python -m unittest discover -s tests`: Ran 137, OK (68 pôvodných + 69 nových); výsledok pred zmenou: 68 OK.
- PASS: všetkých 43 scenárov SC-036..078 z requirements.yaml má presne jeden acceptance test (43 testov, žiadny navyše, bez duplicít).
- PASS: contract test porovnáva cesty, operationId a kódy priamo z approved YAML s tabuľkou prípadov a každý kód vyvolá so správnym typom obsahu.
- PASS: hranice komponentov: AC-RecepciaARezervacie nezávisí od AC-UdrzbaAServis ani AC-HotelovaAplikacia, AC-UdrzbaAServis nezávisí od AC-RecepciaARezervacie, adaptér INT-006 nevolá zápis stavu izby, iba štandardná knižnica.
- PASS: kontrolný zásah do kódu (vypnutie kontroly VUdrzbe a vynútenie `blokovana = False`) zhodil príslušné testy (SC-054, SC-060, SC-040, SC-048); zmeny som vrátila.
- UNKNOWN: formálna validácia OpenAPI 3.1 (nástroj nie je k dispozícii); schválenie DEC-1..19 človekom; neotvorené views.
- Poznámka: BR-018 súbeh overuje test s 8 vláknami a atomické úložisko; test nie je deterministickým dôkazom absencie race.

## Traceability summary
Requirement → INT-005, INT-006 → AS-SpravaRezervaciiACheckIn (AC-RecepciaARezervacie, `sluzby.py`), AS-RealTimeStavIzieb (čítanie cez `vnutorne_volania.py`) → DO-ZaznamRezervacie (`domena.py`, `uloziste.py`) → BR-012..018 → SC-036..078 → `tests/test_kalendar_*.py`.
Návrh riadkov pre `traceability.yaml` (nezapísala som ich; patria človeku): `kalendar-obsadenosti` → `tests/test_kalendar_contract.py`; SC-036 → `tests/test_kalendar_akceptacia.py` (SC-036..078); BR-014, BR-016, BR-018 → `tests/test_kalendar_domena_uloziste.py`; AC-RecepciaARezervacie → `tests/test_hranice_kalendar.py`.

## Decision required / ADR
Žiadne. Nový ADR nevznikol (technológia ADR-004, závislosť ADR-006). Na potvrdenie človekom: business význam zmeny, oprava promptu (approved contract), zapísanie traceability riadkov, formálna validácia contractu.

# VERIFY_CHANGE report – R-KomplexneVyhladavacieMoznosti

Mode: VERIFY_CHANGE, specification baseline 0.6.0, architektonický baseline B-01. Approved contract: vyhladavanie-rezervacii 0.1.0 (`vyhladavanie-rezervacii.approval.yaml`: approved, Adriana, 2026-11-23).
Tento report je jediný zápis; špecifikáciu, contract, code, testy ani rozhodnutia som nemenila. Testy som iba spustila.

## Zhrnutie
PASS 16, FAIL 1, UNKNOWN 2, not applicable 1. Jediný konkrétny rozpor: `menoHosta` môže byť `null`, hoci approved contract žiada reťazec (V-10).

## Pochopenie úlohy a použité vstupy
Skontrolovať syntax, ID, traceability, hranice komponentov, zhodu code s contractom a pokrytie scenárov a invariantov pre INT-007.
Vstupy: manifest.yaml, requirements.yaml (DEC-1..16), business-rules.yaml, quality-requirements.yaml, components.yaml, data-objects.yaml, service-realization.yaml, interactions.yaml, traceability.yaml, US-011/012 a features, ADR-002..006, approved contract a mapping, `src/` a `tests/`.
Obrázky B-01 (Application Usage, Application Structure, Information Structure, Service Realization) som neotvárala znova; väzby beriem z textového záznamu `architecture-context.yaml` a z predchádzajúcich behov.

## Výsledky kontrol

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-01 | Syntax YAML | PASS | všetky `spec/**/*.yaml` sa načítali (`yaml.safe_load`) bez chyby; OpenAPI 3.1.0, `x-status: approved`, mapping `status: approved` |
| V-02 | Syntax Python | PASS | všetky `src/**/*.py` a `tests/*.py` sa skompilovali |
| V-03 | Formálna schema OpenAPI 3.1 nástrojom | UNKNOWN | nástroj nebol použitý; approval sám uvádza „formálna validácia nebola vykonaná“; ručne sa rozložilo 14 `$ref` v návrhu a testy overujú tvar odpovedí |
| V-04 | Existencia použitých ID (contract, mapping) | PASS | skript: všetky BR, QR, INT, AC, AS, DO, BP, BS, AI, US, G, R z contractu a mappingu sa nachádzajú v spec; žiadne chýbajúce |
| V-05 | Scenáre: spec ↔ testy ↔ mapping | PASS | 20 scenárov SC-079..098 v `.feature`; rovnakých 20 v `acceptance_scenarios`, v `scenario_coverage` mappingu a v testoch (`test_SC_079`..`test_SC_098`); žiadny chýbajúci ani nadbytočný |
| V-06 | Rules a QR → scenáre | PASS | BR-019..023 a QR-009..011 odkazujú iba na existujúce scenáre; všetky majú `status: approved`; tagy `@BR-` vo features sú zapísané v zoznamoch BR |
| V-07 | Traceability Requirement → Goal, proces, AS, komponent, INT, DO, rules, QR, ADR | PASS | traceability.yaml: G→R, R→BP-PrijatieRezervacie, R→AS-VyhladavanieRezervacii, AS→AC-RecepciaARezervacie, R→INT-007, R→DO-ZaznamRezervacie, R→DO-ProfilHosta, R→BR-019..023, R→QR-009..011, INT-007→ADR-002, ADR-004 |
| V-08 | Traceability operácia → scenáre, contract → test, rule → test | PASS | `vyhladavanie-rezervacii.vyhladatRezervacie`→R a →SC-079..098; contract→`tests/test_vyhladavanie_contract.py`; SC-079→akceptačné testy; BR-019..023 a AC-RecepciaARezervacie→`tests/test_vyhladavanie_domena_uloziste.py`; všetky cieľové súbory existujú |
| V-09 | Traceability: neúplné väzby (poznámka) | UNKNOWN | chýba R→BS-SpravaRezervacii a BP→BS (SR to zobrazuje a service-realization to uvádza); chýba R→SC a R→US (je iba US→R), a väzba na zdrojový kód; pri R-InteraktivnyKalendarObsadenosti sú R→SC prítomné. Spec nepredpisuje povinné množstvo väzieb, preto neviem posúdiť ako FAIL; potvrdí človek |
| V-10 | Zhoda code s contractom: schéma odpovede | **FAIL** | contract `NajdenaRezervacia.menoHosta` je `type: string`, required. Overené spustením: rezervácia s profilom, ktorý v úložisku neexistuje, vráti `meno_hosta=None` → JSON `menoHosta: null`. Dotknuté: `src/recepcia_a_rezervacie/vyhladavanie.py` (`self._profily.meno(...)`), `recepcne_rozhranie.py` (`najdena_rezervacia_na_json`). Report implementácie to uvádzal ako rozhodnutie na kontrolu; spec správanie neurčuje, preto je potrebné rozhodnutie človeka (Rule alebo Contract) |
| V-11 | Zhoda code s contractom: cesta, operácia, parametre, kódy | PASS | `test_vyhladavanie_contract`: cesta iba `/rezervacie`, operationId `vyhladatRezervacie`, parametre idRezervacie, cisloIzby, od, do, stav, menoHosta; množina kódov {200, 400, 401, 403, 503} sa zhoduje s vyvolanými kódmi, chyby majú `application/problem+json` |
| V-12 | Zhoda code s contractom: pravidlá správania | PASS | testy SC-079..098: AND kritériá, čiastočná zhoda mena bez diakritiky, prekrytie obdobia vrátane hraníc, 400 bez kritéria / pri `od > do` / pri samostatnom od alebo do, prázdny výsledok 200, všetky stavy vrátane Odhlasena, zoradenie podľa od a idRezervacie, poradie kontrol 401, 403, 400, 503 |
| V-13 | Invarianty BR-020, BR-023, DEC-10 | PASS | SC-090 a unit test: rezervácia a profil sa nezmenia; SC-092: výsledok obsahuje iba šesť polí, referencia na profil sa nevracia; `HraniceVyhladavaniaTest`: `vyhladavanie.py` neobsahuje `porty`, `udrzba_a_servis`, `logging` ani `print(` |
| V-14 | Hranice komponentov | PASS | `vyhladavanie.py` importuje iba `unicodedata`, `datetime`, `typing` a `.domena`, `.sluzby`, `.uloziste` (test); `AC-RecepciaARezervacie` nezávisí od `udrzba_a_servis` ani `hotelova_aplikacia` (`test_hranice_kalendar`); `components.yaml`: `allowed_dependencies: [AC-UdrzbaAServis]` sa pre vyhľadávanie nepoužíva (SC-098: stav izieb nedostupný, vyhľadávanie prejde) |
| V-15 | Vlastníctvo DO-ProfilHosta | PASS | data-objects.yaml: `owner_component: AC-RecepciaARezervacie` (DEC-11); port profilov je v `recepcia_a_rezervacie/uloziste.py`. Poznámka: AST obrázok zobrazuje iba Access, vlastníctvo je textové rozhodnutie (zdokumentované v DEC-11) |
| V-16 | Service Realization a Application Usage | PASS | service-realization.yaml: BS-SpravaRezervacii ← BP-PrijatieRezervacie ← AS-VyhladavanieRezervacii, poskytovateľ AC-RecepciaARezervacie, `status: approved`; AU: AS pripojená na AI-RecepcneRozhranie, ktoré cestu `/rezervacie` vystavuje |
| V-17 | Stav ADR a otvorených otázok | PASS | ADR-002..006 majú stav Accepted; pre INT-007 nevznikol nový ADR (DEC-7); `open_questions` Requirementu už nie sú; Requirement, INT-007, BP-PrijatieRezervacie, DO-ProfilHosta majú `approved` |
| V-18 | Spustenie testov | PASS | `python -m unittest discover -s tests`: 174 testov OK |
| V-19 | Deployable Artifact a technológia | not applicable | deployment.yaml: `not applicable`; DEC-8 a ADR-004: Python, štandardná knižnica, in-memory úložisko; zadanie nevyžaduje Artifact |
| V-20 | Zhoda contractu a mappingu s predchádzajúcim návrhom | PASS | v `spec/contracts/proposed/` je prázdny adresár; approved verzia 0.1.0 je v `approved/` s approval záznamom a prijatými poznámkami N1..N6 |

## Poznámky
- V-10 je jediný FAIL. Ide o okrajový stav (chýbajúca referencovaná entita), ktorý spec nepopisuje; DO-ZaznamRezervacie.host je povinná referencia, takže `null` by nemal nastať pri konzistentných dátach. Nie je to zmena contractu ani návrh opravy; riešenie je na človeku.
- Poradie kontrol pri opakovanom parametri (400) a neznáme parametre (ignorované) spec neurčuje; contract ich nevylučuje (N5). Neposudzujem ich ako FAIL.
- Hodnota „bez ohľadu na veľkosť písmen a diakritiku“ je overená na slovenských znakoch (NFKD); iné znaky bez rozkladu (napr. „ł“) nie sú pokryté ani spec ich nespomína (UNKNOWN, mimo hodnotených scenárov).

## Decision required / ADR
DECISION REQUIRED (návrh, nie je blokujúce pre ostatné kontroly):

Kontext: R-KomplexneVyhladavacieMoznosti, 0.6.0, DO-ProfilHosta, vyhladavanie-rezervacii 0.1.0, V-10.
Čo specification neurčuje: čo má vyhľadávanie vrátiť, ak profil hosťa referencovaný rezerváciou neexistuje.
Možnosti:
A. Zamietnuť takú rezerváciu ako chybu integrity dát (napr. 503), aby contract ostal splnený. Dôsledok: nová error behavior, ktorú treba zapísať.
B. Povoliť `menoHosta: null` a zmeniť contract (nová verzia). Dôsledok: zmena approved contractu a compatibility rozhodnutie.
Odporúčanie AI: bez odporúčania; ide o rozhodnutie o chybovom správaní a integrite dát.
Otázka pre človeka: Ktorá možnosť platí, prípadne sa stav považuje za mimo rozsahu?
Kam zapísať rozhodnutie: Rule a Contract.

ADR: žiadny nevznikol ani nebol zmenený.

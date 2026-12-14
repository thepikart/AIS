> ZAPRACOVANÉ do autoritatívnych súborov na pokyn používateľa (2026-12-14): DEC-21..23, US-018..020, SC-158..179, BR-045..053, QR-018..020, LC-DO-BankovaTransakcia; všetko schválené používateľom. Nepoužíva sa ako vstup.

# DRAFT – R-IntegraciaBankovychVypisov

Stav: **DRAFT / Proposed**. Mode: PREPARE_SPEC, specification baseline 0.9.0, architektonický baseline B-02.
**Aktualizácia 2026-12-14:** používateľ odpovedal „všetko podľa návrhu“ na D-1 až D-4 (kap. 9). Stav v autoritatívnych súboroch sa tým nezmenil.
Autor: AI. Zapracovanie do autoritatívnych súborov vykoná človek. ID s `DRAFT` nie sú ID existujúcich elementov.

## 1. Pochopenie úlohy
Skontrolovať kontext Requirementu (status `draft`) a pripraviť iba chýbajúce textové specifications. Contract ani code sa negenerujú.

## 2. Režim a baseline
PREPARE_SPEC, spec 0.9.0, B-02. Views s prefixom B-01 sú v manifeste registrované ako approved a použité tak, ako sú.

## 3. Použité vstupy
Text: manifest.yaml, requirements.yaml (DEC-1..20), actors-processes.yaml, components.yaml, service-realization.yaml, interactions.yaml (INT-014, INT-015), data-objects.yaml, lifecycles.yaml, business-rules.yaml, quality-requirements.yaml, glossary.md, contract-design-profile.yaml, technology-context.yaml, deployment.yaml, reuse-catalog.yaml, implementation-context.yaml, gap-analysis.md (G6), architecture-context.yaml (výrez), ADR-008. Realization na posúdenie: src/fakturacia_a_uctovnictvo, tests/test_hranice.py.

| Obrázok (approved, reviewed_by Adriana) | Čo je zobrazené k Requirementu |
|---|---|
| B-01-requirements-realization | Párovanie platieb realizuje Integráciu bankových výpisov |
| B-02-service-realization | Párovanie platieb obsluhuje Vyúčtovanie a fakturáciu v riadku pobytu; Účtovník je k procesu priradený |
| B-02-application-usage | Párovanie platieb obsluhuje Vyúčtovanie a fakturáciu a je spojené s Rozhraním terminálu; proces číta a zapisuje Faktúru |
| B-02-business-process-cooperation-01 | proces číta Rezerváciu, číta a zapisuje Faktúru, realizuje Fakturáciu a zúčtovanie |
| B-01-application-structure | Fakturácia a účtovníctvo → Účtovný doklad; Data Object pre platbu nie je zobrazený |
| B-01-application-cooperation | Flow z Hotelovej aplikácie do Fakturácie; Platobný terminál je jej súčasťou; bankový systém nie je zobrazený |
| B-01-technology | Bankový systém je uzol spojený s Internetom; protokol ani rozhranie nie sú zobrazené |

Model .qea (kópia, iba väzby elementov bankového systému a služby Párovanie platieb): celý model nie je overený.

## 4. Chýbajúce informácie alebo rozpory

### 4.1 Povinný kontext (AGENTS kap. 4)
| Položka | Výsledok |
|---|---|
| Goal, Requirement | G-AutomatickeParovaniePlatieb, R-IntegraciaBankovychVypisov (`draft`) |
| Role | ROLE-UctovnikFinancnyPracovnik |
| Process, Business Service | BP-VyuctovanieAFakturacia, BS-FakturaciaAZuctovanie |
| Application Usage | SR a AU; rozhranie AI-RecepcneRozhranie iba textovo (DEC-6), AU ukazuje Rozhranie terminálu |
| Service Realization | AS-ParovaniePlatieb ← AC-FakturaciaAUctovnictvo (SC, podľa architecture-context); záznam `draft` |
| Structure, dependencies | služba aj faktúry sú v jednom komponente; bankový systém cez port (ADR-008) |
| Cooperation | INT-014, INT-015 (`draft`) |
| Data Objects | DO-BankovaTransakcia (`draft`, v modeli nie je), DO-UctovnyDoklad (iba čítanie) |
| Lifecycle | **LC pre DO-BankovaTransakcia chýba** – 6.4 |
| Rules, scenarios, stories | **chýbajú** – 6.1 až 6.3 |
| Quality / security / privacy / audit | **QR chýbajú** – 6.4; obsah určujú DEC-12, 15, 17, 18 |
| ADR | ADR-008 v súbore `Accepted` |
| Technológia | textovo ako ADR-004 |
| Deployable Artifact, reuse | not applicable / nepreberá sa (DEC-20, čaká so schválením Requirementu) |
| Traceability | **chýba** – kap. 8 |

### 4.2 Zistenia
- **P1**: Requirement, DEC-1..20, AS service realization, DO-BankovaTransakcia, INT-014, INT-015 a NODE-BankovySystem sú `draft`. manifest.yaml uvádza 0.9.0 `approved`; ten stav drafty neschvaľuje.
- **P2**: Prípravný commit ca49ddf doplnil nové údaje aj do záznamov vedených ako schválené alebo potvrdené: BP-VyuctovanieAFakturacia (`approved`), responsibility ROLE-UctovnikFinancnyPracovnik, AC-FakturaciaAUctovnictvo, technology-context.yaml a glossary.md. Schválenie doplnení nie je zaznamenané.
- **P3**: ADR-05 v modeli (integrácia OTA, e-faktúr a banky) má stav Navrhnuté. ADR-008 rozhoduje iba bankovú časť a odchyľuje sa od TO-BE možnosti (bez Integračnej brány).
- **P4**: Model má väzbu Dependency medzi Párovaním platieb a Bankovým systémom (oboma smermi) a BS-FakturaciaAZuctovanie → Requirement. Ani jedna nie je v obrázkoch REQ, SR, AU ani v architecture-context.yaml. Smer závislosti na banku sa z nej neurčuje; vychádza sa z ADR-008.
- **P5**: deployment.yaml tento Requirement neuvádza; DEC-20 hovorí not applicable. Návrh: doplniť vetu po schválení.
- **P6**: implementation-context.yaml: WP-IntegraciaFakturacie má prázdne realizes_requirements. Návrh: zvážiť doplnenie Requirementu; rozhoduje človek.
- **P7** (dôsledok DEC-2): automaticky sa párujú iba novonačítané transakcie. Platba načítaná pred vystavením faktúry, ani transakcia po zrušení párovania, sa už automaticky nespáruje; ostáva iba ručné párovanie. Potvrdiť zámer.
- **P8** (dôsledok DEC-8): na faktúre nie je vidieť, či je uhradená; zistí sa to iba zo zoznamu transakcií.

## 5. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-IntegraciaBankovychVypisov"
  specification_baseline: "0.9.0"
  reason: "Doplniť stories, scenarios, rules, lifecycle, QR a traceability pred DESIGN_CONTRACT"
  affected:
    goals: ["G-AutomatickeParovaniePlatieb"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-ParovaniePlatieb"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["INT-014", "INT-015", "AI-RecepcneRozhranie"]
    data_objects: ["DO-BankovaTransakcia", "DO-UctovnyDoklad"]
    technology_elements: ["NODE-BankovySystem", "NET-Internet"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-008"]
    scenarios: []
    tests: []
  open_questions: []
```

## 6. Navrhovaný výstup (všetko proposed)

### 6.1 User stories
```
US-DRAFT-018 – Načítanie a automatické párovanie
Ako účtovník / finančný pracovník chcem načítať platby z bankového systému a nechať ich spárovať s faktúrami,
aby som ich nepároval po jednej.
Väzby: INT-014, INT-015; DO-BankovaTransakcia, DO-UctovnyDoklad; BR-DRAFT-045..049; QR-DRAFT-018..020

US-DRAFT-019 – Ručné párovanie a zrušenie
Ako účtovník / finančný pracovník chcem nespárovanú platbu priradiť k faktúre alebo chybné priradenie zrušiť,
aby evidencia úhrad bola správna.
Väzby: INT-014; DO-BankovaTransakcia; BR-DRAFT-050, 051; QR-DRAFT-018

US-DRAFT-020 – Čítanie transakcií
Ako účtovník / finančný pracovník chcem zobraziť transakcie a ich spárovanie,
aby som vedel, ktoré faktúry sú uhradené.
Väzby: INT-014; DO-BankovaTransakcia; BR-DRAFT-052, 053; QR-DRAFT-018, 019
```

### 6.2 Gherkin scenarios (owner potvrdzuje význam)
```gherkin
Feature: Načítanie a automatické párovanie (US-DRAFT-018)

  Background:
    Given účtovník je prihlásený
    And existuje faktúra "2026-0001" so sumou 265 EUR bez spárovanej transakcie

  @SC-DRAFT-B-01 @BR-DRAFT-047
  Scenario: Platba sa spáruje automaticky
    Given bankový systém eviduje prichádzajúcu platbu 265 EUR s variabilným symbolom "20260001"
    When účtovník načíta transakcie
    Then platba je spárovaná s faktúrou "2026-0001" automaticky
    And faktúra sa nezmení

  @SC-DRAFT-B-02 @BR-DRAFT-047
  Scenario Outline: Nezhoda ponechá platbu nespárovanú
    Given bankový systém eviduje platbu so sumou <suma> EUR a variabilným symbolom "<vs>"
    When účtovník načíta transakcie
    Then platba je evidovaná ako nespárovaná

    Examples:
      | suma   | vs       |
      | 264,99 | 20260001 |
      | 265    | 20269999 |
      | 265    |          |

  @SC-DRAFT-B-03 @BR-DRAFT-047
  Scenario: Dve platby pre jednu faktúru
    Given bankový systém eviduje dve platby po 265 EUR s variabilným symbolom "20260001" z 1.12. a 2.12.
    When účtovník načíta transakcie
    Then spárovaná je platba z 1.12.
    And platba z 2.12. je nespárovaná

  @SC-DRAFT-B-04 @BR-DRAFT-045
  Scenario: Už uložená platba sa neuloží znova
    Given platba s identifikátorom "TX-1" je už uložená
    When účtovník načíta transakcie a banka vráti "TX-1" znova
    Then "TX-1" je evidovaná iba raz a jej spárovanie sa nezmení

  @SC-DRAFT-B-05 @BR-DRAFT-046
  Scenario Outline: Platba mimo rozsahu sa neuloží
    Given bankový systém eviduje <platba>
    When účtovník načíta transakcie
    Then platba sa neuloží

    Examples:
      | platba             |
      | odchádzajúcu platbu |
      | platbu v CZK        |

  @SC-DRAFT-B-06 @BR-DRAFT-046
  Scenario Outline: Neplatná platba nezablokuje ostatné
    Given bankový systém eviduje jednu platnú platbu a jednu platbu, ktorá má <chyba>
    When účtovník načíta transakcie
    Then platná platba sa uloží a neplatná sa preskočí

    Examples:
      | chyba                          |
      | chýbajúci identifikátor        |
      | chýbajúci dátum                |
      | sumu nad 1 000 000 000 EUR     |
      | sumu s 3 desatinnými miestami  |
      | variabilný symbol nad 10 znakov |
      | meno platiteľa nad 200 znakov  |

  @SC-DRAFT-B-07 @BR-DRAFT-048
  Scenario: Platba pred vystavením faktúry ostane nespárovaná
    Given nespárovaná platba bola načítaná skôr, než vznikla faktúra, ktorej zodpovedá
    When účtovník znova načíta transakcie
    Then platba ostane nespárovaná

  @SC-DRAFT-B-08 @BR-DRAFT-049 @QR-DRAFT-020
  Scenario: Nedostupný bankový systém
    Given bankový systém je dočasne nedostupný
    When účtovník načíta transakcie
    Then nič sa neuloží
    And účtovník vidí chybu a môže akciu zopakovať ručne
```
```gherkin
Feature: Ručné párovanie a zrušenie (US-DRAFT-019)

  Background:
    Given účtovník je prihlásený
    And existuje faktúra "2026-0001" so sumou 265 EUR

  @SC-DRAFT-B-09 @BR-DRAFT-050
  Scenario: Ručné spárovanie platby bez variabilného symbolu
    Given nespárovaná platba 265 EUR nemá variabilný symbol a faktúra nie je uhradená
    When účtovník ju spáruje s faktúrou "2026-0001"
    Then platba je spárovaná s faktúrou "2026-0001" ručne

  @SC-DRAFT-B-10 @BR-DRAFT-050
  Scenario Outline: Ručné párovanie sa zamietne
    Given <stav>
    When účtovník skúsi platbu spárovať s faktúrou "2026-0001"
    Then párovanie sa nezmení
    And účtovník je informovaný o dôvode

    Examples:
      | stav                                      |
      | nespárovaná platba má sumu 200 EUR        |
      | faktúra už má spárovanú inú platbu        |
      | platba už je spárovaná                    |

  @SC-DRAFT-B-11 @BR-DRAFT-050
  Scenario Outline: Neznámy záznam
    Given <co> neexistuje
    When účtovník skúsi párovanie
    Then je informovaný, že <co> neexistuje

    Examples:
      | co         |
      | transakcia |
      | faktúra    |

  @SC-DRAFT-B-12 @BR-DRAFT-050
  Scenario: Súbežné ručné párovanie jednej faktúry
    Given dve nespárované platby po 265 EUR a neuhradená faktúra "2026-0001"
    When obe sa s ňou párujú súčasne
    Then uspeje práve jeden pokus a druhý sa zamietne

  @SC-DRAFT-B-13 @BR-DRAFT-051
  Scenario Outline: Zrušenie párovania
    Given platba je spárovaná <sposob> s faktúrou "2026-0001"
    When účtovník párovanie zruší
    Then platba je evidovaná ako nespárovaná
    And faktúra "2026-0001" sa nezmení

    Examples:
      | sposob      |
      | automaticky |
      | ručne       |
```
```gherkin
Feature: Čítanie transakcií a oprávnenia (US-DRAFT-020)

  @SC-DRAFT-B-14 @BR-DRAFT-052
  Scenario: Zoznam podľa dátumu a identifikátora
    Given existujú spárované aj nespárované transakcie
    When účtovník zobrazí zoznam
    Then vidí všetky, zoradené podľa dátumu a potom identifikátora

  @SC-DRAFT-B-15 @BR-DRAFT-052
  Scenario: Detail spárovanej transakcie
    Given platba je spárovaná s faktúrou "2026-0001"
    When účtovník ju zobrazí
    Then vidí jej údaje, číslo faktúry, spôsob párovania a rolu a čas poslednej zmeny

  @SC-DRAFT-B-16 @BR-DRAFT-052
  Scenario: Prázdny zoznam
    Given neexistuje žiadna transakcia
    When účtovník zobrazí zoznam
    Then vidí prázdny zoznam

  @SC-DRAFT-B-17 @QR-DRAFT-018
  Scenario Outline: Iná rola nemá prístup
    Given používateľ je prihlásený ako <rola>
    When sa pokúsi načítať, zobraziť, spárovať transakciu alebo zrušiť párovanie
    Then akcia sa nevykoná
    And je informovaný o chýbajúcom oprávnení

    Examples:
      | rola             |
      | recepčný         |
      | pracovník údržby |
      | hotelový manažér |

  @SC-DRAFT-B-18 @QR-DRAFT-018
  Scenario: Neprihlásený používateľ
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť transakcie
    Then nezobrazia sa a je informovaný, že sa musí prihlásiť

  @SC-DRAFT-B-19 @BR-DRAFT-053
  Scenario: Oprávnenie sa kontroluje pred existenciou
    Given používateľ je prihlásený ako recepčný
    When sa pokúsi zobraziť neexistujúcu transakciu
    Then je informovaný o chýbajúcom oprávnení
```
Scenáre doplnené po rozhodnutiach D-2 až D-4:
```gherkin
Feature: Doplnenia po rozhodnutiach

  Background:
    Given účtovník je prihlásený

  @SC-DRAFT-B-20 @BR-DRAFT-049
  Scenario: Do preskočených sa rátajú iba už uložené a neplatné platby
    Given banka vráti jednu novú platnú, jednu už uloženú, jednu neplatnú, jednu odchádzajúcu platbu, jednu v CZK a jednu so sumou 0
    When účtovník načíta transakcie
    Then výsledok uvádza 1 novú a 2 preskočené

  @SC-DRAFT-B-21 @BR-DRAFT-051
  Scenario: Zrušenie na nespárovanej transakcii
    Given transakcia je nespárovaná
    When účtovník zruší jej párovanie
    Then pokus sa zamietne a je informovaný, že transakcia nie je spárovaná

  @SC-DRAFT-B-22 @BR-DRAFT-047
  Scenario Outline: Variabilný symbol sa musí zhodovať presne
    Given existuje neuhradená faktúra "2026-0001" so sumou 265 EUR
    And platba 265 EUR má variabilný symbol "<vs>"
    When účtovník načíta transakcie
    Then platba je nespárovaná

    Examples:
      | vs         |
      | 0020260001 |
      | 20260001␠  |
      | 2026-0001  |
```
V poslednom príklade znak ␠ označuje medzeru.

### 6.3 Rules a invarianty
```yaml
business_rules_proposed:
  - { id: "BR-DRAFT-045", type: "invariant", source: "DEC-10",
      statement: "Transakcia má jedinečný identifikátor z bankového systému. Transakcia s už uloženým identifikátorom sa preskočí a uložený záznam sa nezmení." }
  - { id: "BR-DRAFT-046", type: "rule", source: "DEC-10, DEC-11, DEC-12, DEC-13",
      statement: "Ukladajú sa iba prichádzajúce platby v EUR. Platná transakcia má identifikátor (najviac 100 znakov), dátum a sumu (najviac 1 000 000 000, najviac 2 desatinné miesta); voliteľný variabilný symbol má najviac 10 a meno platiteľa najviac 200 znakov. Neplatná sa preskočí, platné sa uložia." }
  - { id: "BR-DRAFT-047", type: "rule", source: "DEC-3, DEC-14, D-4",
      statement: "Novonačítaná transakcia sa spáruje, ak jej variabilný symbol je číslo faktúry bez pomlčky (presná textová zhoda, D-4), suma sa rovná sumaSpolu a faktúra nemá transakciu. Pri viacerých pre jednu faktúru sa spáruje skoršia podľa dátumu, potom identifikátora." }
  - { id: "BR-DRAFT-048", type: "rule", source: "DEC-2",
      statement: "Transakcie sa načítavajú iba na vyžiadanie účtovníka. Automaticky sa párujú iba novonačítané." }
  - { id: "BR-DRAFT-049", type: "rule", source: "DEC-12",
      statement: "Pri nedostupnosti bankového systému sa nič neuloží. Výsledok úspešného načítania uvádza počet nových, spárovaných a preskočených. Preskočené sú iba už uložené a neplatné; odchádzajúce, v inej mene a so sumou 0 sú mimo rozsahu a nerátajú sa (D-2)." }
  - { id: "BR-DRAFT-050", type: "invariant", source: "DEC-4, DEC-14",
      statement: "Transakcia má najviac jednu faktúru a faktúra najviac jednu transakciu, aj pri súbežných pokusoch. Ručne sa páruje iba nespárovaná transakcia so sumou rovnou sumaSpolu faktúry bez transakcie; čiastočné platby nie sú." }
  - { id: "BR-DRAFT-051", type: "rule", source: "DEC-5, DEC-8, D-3",
      statement: "Účtovník smie zrušiť ručné aj automatické párovanie; transakcia sa vráti medzi nespárované. Zrušenie na nespárovanej transakcii sa zamietne (409, D-3). Párovanie ani jeho zrušenie nemení faktúru." }
  - { id: "BR-DRAFT-052", type: "rule", source: "DEC-16",
      statement: "Číta sa zoznam všetkých transakcií bez filtra a limitu, podľa dátumu a identifikátora, a detail transakcie." }
  - { id: "BR-DRAFT-053", type: "rule", source: "DEC-12, DEC-17",
      statement: "Kontroly sa vyhodnocujú v poradí 401, 403, 400, 404 (neznáma transakcia alebo faktúra), 409 (porušenie BR-DRAFT-050 alebo zrušenie nespárovanej transakcie, s rozlíšeným dôvodom); nedostupnosť je 503." }
```

### 6.4 Lifecycle a quality requirements
```yaml
lifecycles_proposed:
  - id: "LC-DO-BankovaTransakcia"
    data_object: "DO-BankovaTransakcia"
    initial_state: "Nesparovana"   # automatické spárovanie môže nasledovať v tom istom načítaní
    transitions:
      - { from: "Nesparovana", to: "Sparovana", trigger: "automatické párovanie pri načítaní (BR-DRAFT-047) alebo ručné párovanie (BR-DRAFT-050)" }
      - { from: "Sparovana", to: "Nesparovana", trigger: "zrušenie párovania (BR-DRAFT-051)" }
    notes: ["Transakcia sa nemaže. Zrušenie v stave Nesparovana sa zamietne (D-3)."]

quality_requirements_proposed:
  - id: "QR-DRAFT-018"
    category: "security"
    statement: "Operácie vykonáva iba autentifikovaný používateľ s rolou ROLE-UctovnikFinancnyPracovnik (X-Role; chýbajúca rola 401, rola bez oprávnenia 403)."
    owner: "AC-FakturaciaAUctovnictvo"
    scenarios: ["SC-DRAFT-B-17", "SC-DRAFT-B-18"]
  - id: "QR-DRAFT-019"
    category: "privacy"
    statement: "Meno platiteľa je osobný údaj a poskytuje sa iba účtovníkovi. Čítanie sa nezaznamenáva; doba uchovávania je mimo rozsahu (DEC-18). Pri transakcii sa uchováva iba rola a čas poslednej zmeny (DEC-15)."
    owner: "AC-FakturaciaAUctovnictvo"
    scenarios: ["SC-DRAFT-B-15", "SC-DRAFT-B-17"]
  - id: "QR-DRAFT-020"
    category: "reliability"
    statement: "Pri nedostupnosti služby alebo bankového systému sa zobrazí chyba a actor akciu zopakuje ručne; bez automatického retry a idempotency key (QR-001)."
    owner: "AC-FakturaciaAUctovnictvo"
    scenarios: ["SC-DRAFT-B-08"]
```
SLA ani timeout banky nie sú určené a draft ich nepridáva.

## 7. Validation results
| Kontrola | Výsledok |
|---|---|
| Použité existujúce ID sú v textových podkladoch | PASS |
| Requirement a Service Realization podľa obrázkov REQ, SR | PASS |
| Application Usage (proces) v obrázku AU | PASS |
| Väzba služby na AI-RecepcneRozhranie v obrázku | UNKNOWN (iba DEC-6; AU ukazuje Rozhranie terminálu) |
| Data Object pre platbu v modeli | UNKNOWN (IS a AST ho nezobrazujú) |
| Schválenie Requirementu, DEC-1..20 a draft záznamov | PASS rozhodnutím D-1; status v súboroch ešte `draft` |
| Rules, scenarios, lifecycle, QR, traceability v autoritatívnych súboroch | FAIL (chýbajú) |
| Spustenie alebo parsovanie Gherkin a YAML v tomto drafte | UNKNOWN (nespustené) |
| Contract, testy, code | not applicable v PREPARE_SPEC |

## 8. Traceability summary (návrh)
- G-AutomatickeParovaniePlatieb ← R-IntegraciaBankovychVypisov ← AS-ParovaniePlatieb ← AC-FakturaciaAUctovnictvo
- AS-ParovaniePlatieb → BP-VyuctovanieAFakturacia → BS-FakturaciaAZuctovanie
- INT-014 → US-DRAFT-018..020; INT-015 → US-DRAFT-018 → NODE-BankovySystem
- BR-DRAFT-045 → B-04; 046 → B-05, 06; 047 → B-01..03, 22; 048 → B-07; 049 → B-08, 20; 050 → B-09..12; 051 → B-13, 21; 052 → B-14..16; 053 → B-19
- QR-DRAFT-018 → B-17, 18; 019 → B-15, 17; 020 → B-08

## 9. Rozhodnutia
Kontext: R-IntegraciaBankovychVypisov, 0.9.0 / B-02. Rozhodol používateľ 2026-12-14 („všetko podľa návrhu“).

| Otázka | Rozhodnutie | Návrh zápisu |
|---|---|---|
| D-1 | Requirement, DEC-1..20, draft záznamy (P1), doplnenia v schválených záznamoch (P2) a dôsledok P7 sú schválené | status `approved` |
| D-2 | Preskočené sú iba už uložené a neplatné; platby mimo rozsahu vrátane sumy 0 sa nerátajú | DEC-21, BR-DRAFT-049 |
| D-3 | Zrušenie párovania nespárovanej transakcie sa zamietne (409) | DEC-22, BR-DRAFT-051 |
| D-4 | Variabilný symbol sa porovnáva presne | DEC-23, BR-DRAFT-047 |

Nové rules, stories, scenarios, lifecycle a QR z kapitoly 6 schválené nie sú; potvrdzuje ich owner Requirementu. Otvorené otázky: žiadne. Nový ADR netreba.

> ZAPRACOVANÉ do autoritatívnych súborov na pokyn používateľa: D-1..D-7 (requirements.yaml DEC-15..20), US-013..015, SC-100..127, BR-025..033, QR-012..014, LC-DO-CennikATarify. Nové rules, QR, lifecycle a scenáre boli následne schválené (DEC-21). Nepoužíva sa ako vstup.

# DRAFT – R-NastrojNaFlexibilnuSpravuCennikov

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.7.0, architektonický baseline B-02.
**Aktualizácia:** používateľ rozhodol D-1 až D-6 možnosťou A (kap. 9). D-1 A schvaľuje Requirement a DEC-1..14; stav v autoritatívnych súboroch zatiaľ nie je zmenený. Nové drafty v tomto dokumente schválené nie sú. Otvorená je D-7.
Autor: AI. Zapracovanie do autoritatívnych súborov vykoná človek. ID s `DRAFT` nie sú ID existujúcich elementov.

## 1. Pochopenie úlohy
Skontrolovať kontext Requirementu (status `draft`) a pripraviť iba chýbajúce textové specifications: stories, Gherkin scenarios, rules, lifecycle, QR, glossary, traceability a otázky. Contract ani code sa negenerujú.

## 2. Režim a baseline
PREPARE_SPEC, spec 0.7.0, B-02 (views s prefixom B-01 sú v manifeste registrované ako approved a použité tak, ako sú).

## 3. Použité autoritatívne vstupy
Text: manifest.yaml, requirements.yaml (DEC-1..14), actors-processes.yaml, components.yaml, service-realization.yaml, interactions.yaml (INT-008, INT-009), data-objects.yaml, lifecycles.yaml, business-rules.yaml, quality-requirements.yaml, glossary.md, contract-design-profile.yaml, technology-context.yaml, deployment.yaml, architecture-context.yaml, ADR-004, ADR-006, gap-analysis.md (výrez G5), reuse-catalog.yaml, traceability.yaml.

Obrázky (manifest: approved, reviewed_by Adriana), čítané iba to, čo zobrazujú:

| Obrázok | Čo je zobrazené |
|---|---|
| B-02-business-process-cooperation-03 | Tvorba cenníka obsahuje Vyhodnotenie obsadenosti a výnosov → Nastavenie cenníka → Zverejnenie cien; Hotelový manažér je priradený k Tvorbe cenníka, Účtovník k Vyhodnoteniu; Nastavenie cenníka číta/zapisuje Cenník a realizuje Správu cien |
| B-02-service-realization | Správa cenníkov a optimalizácia cien obsluhuje Vyhodnotenie aj Nastavenie cenníka |
| B-01-requirements-realization | Správa cenníkov a optimalizácia cien realizuje Requirement |
| B-01-motivation | Requirement realizuje Goal Optimalizácia cien a výnosov |
| B-01-solution-concept | Manažment a cenotvorba realizuje službu a obsluhuje Hotelovú aplikáciu |
| B-01-application-structure | Manažment a cenotvorba pristupuje k Cenník a tarify aj Výnosový report; agregujú ho tri collaborations |
| B-01-application-usage | služba obsluhuje Tvorbu cenníka a Vyhodnotenie; čiara na Recepčné rozhranie nie je |
| B-01-application-cooperation | Manažment a cenotvorba je v Kancelárii; Hotelová aplikácia ho obsluhuje |
| B-01-information-structure | Cenník a tarify realizuje Cenník; je spojený s financial.db |
| B-01-technology-usage | Manažment a cenotvorba je vnorený v Hotelovej aplikácii |

Neotvorené: ORG, TECH, BPC01, BPC02, BPC04. Model .qea nebol použitý; celý model nie je overený. Názvy na obrázkoch nemajú ID; priradenie ID je z architecture-context.yaml.

## 4. Chýbajúce informácie alebo rozpory

### 4.1 Povinný kontext (AGENTS kap. 4)
| Položka | Výsledok |
|---|---|
| Goal, Requirement | G-OptimalizaciaCienAVynosov, R-NastrojNaFlexibilnuSpravuCennikov (`draft`) |
| Roles | ROLE-HotelovyManazer, ROLE-UctovnikFinancnyPracovnik |
| Process, Business Service | BP-NastavenieCennika, BP-VyhodnotenieObsadenostiAVynosov (`draft`), BS-SpravaCien |
| Application Usage | potvrdené obrázkami SR a AU; rozhranie AI-RecepcneRozhranie iba textovo (DEC-13) |
| Service Realization | AS-SpravaCennikovAOptimalizaciaCien ← AC-ManazmentACenotvorba (SC); záznam `draft` |
| Structure, dependencies, cooperation | AC-ManazmentACenotvorba bez allowed_dependencies; INT-008, INT-009 (`draft`) |
| Data Object, ownership, lifecycle | DO-CennikATarify (`draft`), owner podľa DEC-6; **lifecycle v lifecycles.yaml chýba** |
| Rules, scenarios, stories | **chýbajú** – kap. 6 |
| Quality / security / audit | pre tento Requirement **chýbajú** QR – kap. 6.4; audit rozhodnutý v DEC-9 |
| Privacy | DO-CennikATarify `sensitive_data: false`; not applicable – potvrdiť |
| ADR | žiadny nový potrebný (kap. 9) |
| Technológia | podľa DEC-4 ako ADR-004 (Python, in-memory) |
| Deployable Artifact | deployment.yaml `not applicable`; jeho zdôvodnenie tento Requirement neuvádza – potvrdiť |

### 4.2 Zistenia
- **P1**: Requirement, DEC-1..14, oba procesy, service realization, AC, DO, INT-008 a INT-009 sú `draft` alebo bez schválenia. Drafty nižšie z nich vychádzajú ako z návrhu.
- **P2**: lifecycles.yaml neobsahuje stavy Koncept/Aktivny z DEC-7; DO-CennikATarify nemá `lifecycle`.
- **P3**: X-Role mieša dva tvary: `ACT-Recepcny`, `ACT-PracovnikUdrzby` (profil, approved contracts, code) a `ROLE-HotelovyManazer`, `ROLE-UctovnikFinancnyPracovnik` (profil). Glossary a QR používajú `ROLE-`. Pre nové roly je profil jednoznačný, preto neblokuje; odporúča sa samostatný change request.
- **P4**: technology-context.yaml dostal odsek pre tento Requirement v commite 93e10b5; `reviewed_by` je jedno pre celý súbor, či pokrýva aj nový odsek, je UNKNOWN.
- **P5**: Goal hovorí o optimalizácii cien a výnosov; DEC-10 optimalizáciu vylučuje. Requirement teda pokrýva Goal iba sčasti.
- **P6**: AU nezobrazuje väzbu služby na Recepčné rozhranie (DEC-13 je textové rozhodnutie). Čiara z Jednotného systému na službu je v architecture-context vedená ako Specialization s otvorenou otázkou.
- **P7**: gap-analysis.md (Status APPROVED) vedie AS aj AC ako „Upravené, G5“ (OTA). OTA je podľa DEC-11 mimo rozsahu; Requirement sa o G5 neopiera.

## 5. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-NastrojNaFlexibilnuSpravuCennikov"
  specification_baseline: "0.7.0"
  reason: "Doplniť stories, scenarios, rules, lifecycle, QR a traceability pred DESIGN_CONTRACT"
  affected:
    goals: ["G-OptimalizaciaCienAVynosov"]
    actors_roles: ["ROLE-HotelovyManazer", "ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-NastavenieCennika", "BP-VyhodnotenieObsadenostiAVynosov"]
    business_services: ["BS-SpravaCien"]
    application_services: ["AS-SpravaCennikovAOptimalizaciaCien"]
    application_components: ["AC-ManazmentACenotvorba", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["INT-008", "INT-009", "AI-RecepcneRozhranie"]
    data_objects: ["DO-CennikATarify"]
    technology_elements: ["ART-FinancialDb (iba model; úložisko je in-memory)"]
    work_packages_deliverables: []
    decisions: ["ADR-004"]
    scenarios: []
    tests: []
  open_questions: ["D-7"]
```

## 6. Navrhovaný výstup (všetko proposed)

### 6.1 User stories
```
US-DRAFT-013 – Správa cenníkov
Ako hotelový manažér chcem vytvoriť, zobraziť, upraviť a zmazať cenník s cenami podľa typu izby a obdobia,
aby som mohol ceny flexibilne meniť.
Väzby: R-NastrojNaFlexibilnuSpravuCennikov; BP-NastavenieCennika; BS-SpravaCien; INT-008; DO-CennikATarify;
BR-DRAFT-025..028, 030..033; QR-DRAFT-012..014

US-DRAFT-014 – Aktivácia a deaktivácia cenníka
Ako hotelový manažér chcem cenník aktivovať a deaktivovať,
aby v každom období platil najviac jeden cenník.
Väzby: BP-NastavenieCennika; INT-008; BR-DRAFT-027, 029, 031

US-DRAFT-015 – Čítanie cenníkov
Ako účtovník / finančný pracovník chcem zobraziť zoznam a detail cenníkov,
aby som mal ceny pri vyhodnotení obsadenosti a výnosov.
Väzby: BP-VyhodnotenieObsadenostiAVynosov; INT-009; BR-DRAFT-030
```

### 6.2 Gherkin scenarios (owner potvrdzuje význam)
```gherkin
Feature: Správa cenníkov (US-DRAFT-013)

  @SC-DRAFT-C-01 @BR-DRAFT-025
  Scenario: Vytvorenie cenníka
    Given hotelový manažér je prihlásený
    When vytvorí cenník "Leto" od 1.6. do 31.8. s tarifou "dvojlôžková" za 80 EUR
    Then cenník "Leto" existuje v stave "Koncept"

  @SC-DRAFT-C-02 @BR-DRAFT-025
  Scenario: Cenník platný jediný deň
    Given hotelový manažér je prihlásený
    When vytvorí platný cenník od 1.6. do 1.6.
    Then cenník existuje v stave "Koncept"

  @SC-DRAFT-C-03 @BR-DRAFT-026
  Scenario Outline: Neplatný cenník sa neuloží
    Given hotelový manažér je prihlásený
    When vytvorí cenník, ktorý má <chyba>
    Then cenník sa neuloží
    And manažér je informovaný o neplatnom údaji

    Examples:
      | chyba                               |
      | prázdny názov                       |
      | názov iba z medzier                 |
      | žiadnu tarifu                       |
      | dve tarify pre rovnaký typ izby     |
      | tarifu s cenou 0 EUR                |
      | tarifu so zápornou cenou            |
      | tarifu s cenou s 3 desatinnými miestami |
      | začiatok platnosti po jej konci     |

  @SC-DRAFT-C-04 @BR-DRAFT-027
  Scenario: Úprava cenníka v stave Koncept
    Given cenník "Leto" je v stave "Koncept" s tarifou "dvojlôžková" za 80 EUR
    When manažér zmení cenu tarify na 90 EUR
    Then cenník "Leto" obsahuje tarifu "dvojlôžková" za 90 EUR

  @SC-DRAFT-C-05 @BR-DRAFT-026
  Scenario: Neplatná úprava nezmení cenník
    Given cenník "Leto" je v stave "Koncept" s tarifou "dvojlôžková" za 80 EUR
    When manažér zmení cenu tarify na 0 EUR
    Then úprava sa zamietne
    And cena tarify zostane 80 EUR

  @SC-DRAFT-C-06 @BR-DRAFT-027
  Scenario: Aktívny cenník sa nedá upraviť
    Given cenník "Leto" je v stave "Aktivny"
    When manažér ho skúsi upraviť
    Then úprava sa zamietne ako nepovolená v aktuálnom stave
    And cenník sa nezmení

  @SC-DRAFT-C-07 @BR-DRAFT-027
  Scenario: Zmazanie cenníka v stave Koncept
    Given cenník "Leto" je v stave "Koncept"
    When manažér ho zmaže
    Then cenník "Leto" už neexistuje

  @SC-DRAFT-C-08 @BR-DRAFT-027
  Scenario: Aktívny cenník sa nedá zmazať
    Given cenník "Leto" je v stave "Aktivny"
    When manažér ho skúsi zmazať
    Then zmazanie sa zamietne
    And cenník "Leto" existuje

  @SC-DRAFT-C-09 @BR-DRAFT-031
  Scenario: Pri súbežných úpravách platí posledný zápis
    Given dvaja manažéri zobrazili cenník "Leto" v stave "Koncept"
    And prvý uložil cenu tarify 90 EUR
    When druhý uloží cenu tarify 95 EUR
    Then cena tarify je 95 EUR
```
```gherkin
Feature: Aktivácia a deaktivácia cenníka (US-DRAFT-014)

  @SC-DRAFT-C-10 @BR-DRAFT-029
  Scenario: Aktivácia cenníka
    Given cenník "Leto" je v stave "Koncept"
    And žiadny aktívny cenník sa s jeho obdobím neprekrýva
    When manažér ho aktivuje
    Then cenník "Leto" je v stave "Aktivny"

  @SC-DRAFT-C-11 @BR-DRAFT-029
  Scenario: Aktivácia cenníka so spoločným dňom platnosti sa zamietne
    Given aktívny cenník "Leto" platí od 1.6. do 31.8.
    And cenník "Jeseň" v stave "Koncept" platí od 31.8. do 30.11.
    When manažér aktivuje cenník "Jeseň"
    Then aktivácia sa zamietne
    And cenník "Jeseň" zostane v stave "Koncept"

  @SC-DRAFT-C-12 @BR-DRAFT-029
  Scenario: Aktivácia nadväzujúceho cenníka
    Given aktívny cenník "Leto" platí od 1.6. do 31.8.
    And cenník "Jeseň" v stave "Koncept" platí od 1.9. do 30.11.
    When manažér aktivuje cenník "Jeseň"
    Then cenník "Jeseň" je v stave "Aktivny"

  @SC-DRAFT-C-13 @BR-DRAFT-029
  Scenario: Aktivácia cenníka s minulým obdobím
    Given cenník v stave "Koncept" má celé obdobie v minulosti a neprekrýva sa s aktívnym cenníkom
    When manažér ho aktivuje
    Then cenník je v stave "Aktivny"

  @SC-DRAFT-C-14 @BR-DRAFT-027
  Scenario: Deaktivácia cenníka
    Given cenník "Leto" je v stave "Aktivny"
    When manažér ho deaktivuje
    Then cenník "Leto" je v stave "Koncept"

  @SC-DRAFT-C-15 @BR-DRAFT-027
  Scenario: Opakovaná aktivácia sa zamietne
    Given cenník "Leto" je v stave "Aktivny"
    When manažér ho znova aktivuje
    Then aktivácia sa zamietne ako nepovolená v aktuálnom stave

  @SC-DRAFT-C-16 @BR-DRAFT-027
  Scenario: Deaktivácia cenníka v stave Koncept sa zamietne
    Given cenník "Leto" je v stave "Koncept"
    When manažér ho deaktivuje
    Then deaktivácia sa zamietne ako nepovolená v aktuálnom stave
```
```gherkin
Feature: Čítanie, oprávnenia a dostupnosť (US-DRAFT-015)

  @SC-DRAFT-C-17 @BR-DRAFT-030
  Scenario: Účtovník číta aj cenník v stave Koncept
    Given cenník "Leto" je v stave "Koncept"
    When účtovník zobrazí jeho detail
    Then vidí názov, obdobie, tarify a stav cenníka

  @SC-DRAFT-C-18 @BR-DRAFT-030 @QR-DRAFT-012
  Scenario Outline: Účtovník nemôže meniť cenníky
    Given účtovník je prihlásený
    When sa pokúsi o <akcia>
    Then akcia sa nevykoná
    And je informovaný o chýbajúcom oprávnení

    Examples:
      | akcia                |
      | vytvorenie cenníka   |
      | úpravu cenníka       |
      | zmazanie cenníka     |
      | aktiváciu cenníka    |
      | deaktiváciu cenníka  |

  @SC-DRAFT-C-19 @QR-DRAFT-012
  Scenario: Recepčný nemá prístup k cenníkom
    Given používateľ je prihlásený ako recepčný
    When sa pokúsi zobraziť cenníky
    Then cenníky sa nezobrazia
    And je informovaný o chýbajúcom oprávnení

  @SC-DRAFT-C-20 @QR-DRAFT-012
  Scenario: Neprihlásený používateľ nemá prístup
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť cenníky
    Then cenníky sa nezobrazia
    And je informovaný, že sa musí prihlásiť

  @SC-DRAFT-C-21 @QR-DRAFT-013
  Scenario: Služba je nedostupná
    Given správa cenníkov je dočasne nedostupná
    When manažér uloží cenník
    Then vidí chybovú hlášku a môže akciu zopakovať ručne

  @SC-DRAFT-C-22 @BR-DRAFT-028
  Scenario: Zaznamenanie poslednej zmeny
    Given cenník "Leto" je v stave "Koncept"
    When manažér upraví jeho názov
    Then pri cenníku je zaznamenaná rola hotelový manažér a čas tejto zmeny
```
```gherkin
Feature: Doplnenia po rozhodnutiach D-2 až D-6

  @SC-DRAFT-C-23 @BR-DRAFT-032
  Scenario: Zoznam obsahuje všetky cenníky v určenom poradí
    Given existuje aktívny cenník "Leto" od 1.6.
    And existuje cenník "Jar" v stave "Koncept" od 1.3.
    When účtovník zobrazí zoznam cenníkov
    Then vidí cenníky v poradí "Jar", "Leto"
    And pri každom vidí všetky údaje vrátane poslednej zmeny

  @SC-DRAFT-C-24 @BR-DRAFT-032
  Scenario: Zoznam bez cenníkov je prázdny
    Given neexistuje žiadny cenník
    When manažér zobrazí zoznam cenníkov
    Then vidí prázdny zoznam

  @SC-DRAFT-C-25 @BR-DRAFT-026
  Scenario: Rovnaký typ izby s inou veľkosťou písmen a medzerami sa zamietne
    Given hotelový manažér je prihlásený
    When vytvorí cenník s tarifami pre "Dvojlôžková" a " dvojlôžková "
    Then cenník sa neuloží

  @SC-DRAFT-C-26 @BR-DRAFT-025
  Scenario: Dva cenníky s rovnakým názvom
    Given existuje cenník "Leto"
    When manažér vytvorí ďalší platný cenník "Leto"
    Then existujú dva samostatné cenníky "Leto"

  @SC-DRAFT-C-27 @BR-DRAFT-033
  Scenario: Neexistujúci cenník
    Given požadovaný cenník neexistuje
    When manažér ho skúsi aktivovať
    Then je informovaný, že cenník neexistuje

  @SC-DRAFT-C-28 @BR-DRAFT-028
  Scenario: Aktivácia sa zaznamená ako posledná zmena
    Given cenník "Leto" je v stave "Koncept"
    When manažér ho aktivuje
    Then účtovník pri cenníku vidí rolu hotelový manažér a čas aktivácie
```

### 6.3 Rules a invarianty
```yaml
business_rules_proposed:
  - { id: "BR-DRAFT-025", type: "rule", source: "DEC-6, DEC-7, D-4",
      statement: "Cenník má názov, od, do a tarify (typ izby ako voľný text, cena za noc v EUR). Nový cenník je v stave Koncept. od a do sú prvý a posledný deň platnosti. Názvy sa môžu opakovať; cenníky rozlišuje idCennika." }
  - { id: "BR-DRAFT-026", type: "rule", source: "DEC-12, D-3",
      statement: "V názve a type izby sa orežú medzery na okrajoch; typ izby sa porovnáva bez ohľadu na veľkosť písmen (diakritika sa rozlišuje). Zamietne sa prázdny názov, cenník bez taríf, opakovaný typ izby, cena <= 0 alebo s viac ako 2 desatinnými miestami a od > do. Platí pri vytvorení aj úprave; pri zamietnutí sa nič nezmení." }
  - { id: "BR-DRAFT-027", type: "rule", source: "DEC-7, DEC-12",
      statement: "Upraviť, zmazať a aktivovať sa dá iba cenník v stave Koncept; deaktivovať iba cenník v stave Aktivny. Iná akcia je konflikt (409)." }
  - { id: "BR-DRAFT-028", type: "invariant", source: "DEC-9, D-5",
      statement: "Pri cenníku sa uchováva rola actora a čas poslednej zmeny (aj aktivácie a deaktivácie); história sa nevedie. Nastavuje ich systém a pri čítaní sa vracajú obom rolám." }
  - { id: "BR-DRAFT-029", type: "invariant", source: "DEC-7, DEC-12",
      statement: "Obdobia žiadnych dvoch aktívnych cenníkov nemajú spoločný deň, bez ohľadu na typy izieb. Platí aj pri súbežných aktiváciách." }
  - { id: "BR-DRAFT-030", type: "rule", source: "DEC-8",
      statement: "ROLE-HotelovyManazer cenníky číta a mení; ROLE-UctovnikFinancnyPracovnik ich iba číta vrátane stavu Koncept; iné roly nemajú prístup." }
  - { id: "BR-DRAFT-031", type: "rule", source: "DEC-12",
      statement: "Pri súbežných úpravách cenníka v stave Koncept vyhráva posledný zápis. Kontrola stavu a BR-DRAFT-029 platia pri každom zápise." }
  - { id: "BR-DRAFT-032", type: "rule", source: "D-2",
      statement: "Zoznam obsahuje všetky cenníky so všetkými údajmi, bez filtra a limitu, zoradené podľa od a potom idCennika." }
  - { id: "BR-DRAFT-033", type: "rule", source: "D-6",
      statement: "Kontroly sa vyhodnocujú v poradí 401, 403, 400, 404, 409; neexistujúci cenník je 404." }
```

### 6.4 Lifecycle a quality requirements
```yaml
lifecycles_proposed:
  - id: "LC-DO-CennikATarify"
    data_object: "DO-CennikATarify"
    initial_state: "Koncept"
    transitions:
      - { from: "Koncept", to: "Aktivny", trigger: "manažér aktivoval cenník", guard_rules: ["BR-DRAFT-029"] }
      - { from: "Aktivny", to: "Koncept", trigger: "manažér deaktivoval cenník", guard_rules: ["BR-DRAFT-027"] }
    notes: ["Zmazať sa dá iba cenník v stave Koncept (BR-DRAFT-027)."]

quality_requirements_proposed:
  - id: "QR-DRAFT-012"
    category: "security"
    statement: "Iba autentifikovaný používateľ AC-HotelovaAplikacia s rolou podľa BR-DRAFT-030; X-Role, chýbajúca rola 401, rola bez oprávnenia 403."
    owner: "AC-ManazmentACenotvorba"
    scenarios: ["SC-DRAFT-C-18", "SC-DRAFT-C-19", "SC-DRAFT-C-20"]
  - id: "QR-DRAFT-013"
    category: "reliability"
    statement: "Pri nedostupnosti služby sa zobrazí chyba a actor akciu zopakuje ručne; bez automatického retry, push a idempotency key (DEC-3, QR-001). Zmena je viditeľná pri najbližšom čítaní."
    owner: "AC-ManazmentACenotvorba"
    scenarios: ["SC-DRAFT-C-21"]
  - id: "QR-DRAFT-014"
    category: "audit"
    statement: "Zaznamenáva sa iba rola a čas poslednej zmeny (DEC-9); po zmazaní cenníka záznam nezostáva."
    owner: "AC-ManazmentACenotvorba"
    scenarios: ["SC-DRAFT-C-22"]
```
Poznámka: ručné zopakovanie vytvorenia môže vytvoriť druhý rovnaký Koncept (dôsledok „bez idempotency key“; rovnaké názvy sú povolené). SLA ani limit ceny nie sú určené a draft ich nepridáva.

### 6.5 Glossary (návrh doplnenia)
- **Koncept**: stav cenníka, v ktorom sa dá upraviť, zmazať a aktivovať. IDs: DO-CennikATarify.
- **Aktívny cenník**: cenník v stave Aktivny; neznamená zverejnené ceny. IDs: DO-CennikATarify.
- **Deaktivácia cenníka**: zmena zo stavu Aktivny do stavu Koncept.
- **Typ izby**: voľný text v tarife; nie je to zoznam izieb ani stav izby.

## 7. Validation results
| Kontrola | Výsledok |
|---|---|
| Použité existujúce ID sú v textových podkladoch | PASS |
| Requirement, Service Realization, Usage podľa obrázkov REQ, SR, AU, BPC03, SC | PASS |
| Väzba služby na AI-RecepcneRozhranie v obrázku | UNKNOWN (iba DEC-13) |
| Schválenie Requirementu a DEC-1..14 | PASS rozhodnutím D-1; status v súboroch ešte `draft` |
| Rules, scenarios, lifecycle, QR v autoritatívnych súboroch | FAIL (chýbajú) |
| Traceability v traceability.yaml | FAIL (chýba) |
| Syntax/schema contractu, testy, code | not applicable v PREPARE_SPEC |
| Deployable Artifact | not applicable podľa deployment.yaml; potvrdiť |
| Reuse | reuse-catalog neuvádza kandidátov; neblokuje |

## 8. Traceability summary (návrh)
- G-OptimalizaciaCienAVynosov → R-NastrojNaFlexibilnuSpravuCennikov ← AS-SpravaCennikovAOptimalizaciaCien ← AC-ManazmentACenotvorba
- R → BP-NastavenieCennika → BS-SpravaCien; R → BP-VyhodnotenieObsadenostiAVynosov (iba čítanie)
- INT-008 → US-DRAFT-013, 014; INT-009 → US-DRAFT-015; obe → DO-CennikATarify
- BR-DRAFT-025 → C-01, 02, 26; 026 → C-03, 05, 25; 027 → C-04, 06..08, 14..16; 028 → C-22, 28; 029 → C-10..13; 030 → C-17, 18; 031 → C-09; 032 → C-23, 24; 033 → C-27
- QR-DRAFT-012 → C-18..20; QR-DRAFT-013 → C-21; QR-DRAFT-014 → C-22

## 9. Decision required / ADR

**Uzavreté rozhodnutím používateľa (všetko možnosť A):**

| ID | Rozhodnutie | Kam zapísať |
|---|---|---|
| D-1 | Requirement a DEC-1..14 sú schválené v tomto znení | requirements.yaml (status) |
| D-2 | Zoznam: všetky cenníky so všetkými údajmi, zoradené podľa od, potom idCennika | Requirement, BR-DRAFT-032 |
| D-3 | Orezanie medzier; typ izby bez ohľadu na veľkosť písmen | BR-DRAFT-026 |
| D-4 | Názvy sa môžu opakovať | BR-DRAFT-025 |
| D-5 | Aktivácia a deaktivácia menia poslednú zmenu; vracia sa obom rolám | BR-DRAFT-028 |
| D-6 | Poradie 401, 403, 400, 404, 409; neexistujúci cenník 404 | BR-DRAFT-033, contract |

### DECISION REQUIRED D-7 – prázdny typ izby
Kontext: R-NastrojNaFlexibilnuSpravuCennikov, 0.7.0, DO-CennikATarify, BR-DRAFT-026.
Čo specification neurčuje: DEC-12 zamieta prázdny názov, o prázdnom type izby (ani po orezaní medzier) nehovorí.
A. Prázdny typ izby sa zamietne. B. Je povolený.
Odporúčanie AI (návrh): A, tarifa podľa DEC-6 patrí konkrétnemu typu izby.
Otázka: Zamieta sa tarifa s prázdnym typom izby?
Kam zapísať: Rule BR-DRAFT-026.

### ADR
Nový draft ADR nie je potrebný: D-1 potvrdzuje DEC-3, DEC-4 a DEC-13, komunikačný štýl aj technológia kopírujú prijaté rozhodnutia a nová závislosť medzi komponentmi nevzniká.

## Ďalšie kroky
1. Rozhodnúť D-7.
2. Na pokyn zapísať rozhodnutia a drafty do autoritatívnych súborov; potvrdiť privacy a Artifact ako not applicable.
3. DESIGN_CONTRACT pre INT-008 a INT-009. Zmena manifestu nie je potrebná.

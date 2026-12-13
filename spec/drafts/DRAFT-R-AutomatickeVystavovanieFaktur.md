> ZAPRACOVANÉ do autoritatívnych súborov na pokyn používateľa (2026-12-13): DEC-12..18, US-016, US-017, SC-128..155, BR-034..044, QR-015..017, LC-DO-UctovnyDoklad; všetko schválené používateľom. Nepoužíva sa ako vstup.

# DRAFT – R-AutomatickeVystavovanieFaktur

Stav: **DRAFT / Proposed**. Mode: PREPARE_SPEC, specification baseline 0.8.0, architektonický baseline B-02.
**Aktualizácia 2026-12-13:** používateľ rozhodol D-1 až D-8 a potvrdenia (kap. 9). D-1 schvaľuje Requirement a DEC-1..11 vrátane doplnení v approved záznamoch, D-2 prijíma ADR-007; stav v autoritatívnych súboroch ani v ADR zatiaľ nie je zmenený. Nové rules, scenáre, lifecycle a QR nižšie schválené nie sú. Otvorená je D-9.
Autor: AI. Zapracovanie do autoritatívnych súborov vykoná človek. ID s `DRAFT` nie sú ID existujúcich elementov.

## 1. Pochopenie úlohy
Skontrolovať kontext Requirementu (status `draft`) a pripraviť iba chýbajúce textové specifications. Contract ani code sa negenerujú.

## 2. Režim a baseline
PREPARE_SPEC, spec 0.8.0, B-02 (views s prefixom B-01 sú v manifeste registrované ako approved a použité tak, ako sú).

## 3. Použité vstupy
Text: manifest.yaml, requirements.yaml (DEC-1..11), actors-processes.yaml, components.yaml, service-realization.yaml, interactions.yaml (INT-010..013), data-objects.yaml, lifecycles.yaml, business-rules.yaml, quality-requirements.yaml, glossary.md, contract-design-profile.yaml, architecture-context.yaml (výrez), technology-context.yaml, deployment.yaml, reuse-catalog.yaml, implementation-context.yaml, gap-analysis.md (G4, G6), ADR-004, ADR-007, traceability.yaml, approved contract sprava-cennikov (výrez). Realization na posúdenie: doména rezervácie a cenníka, vnutorne_volania.py, tests/test_hranice.py.

Obrázky (manifest: approved, reviewed_by Adriana):

| Obrázok | Čo je zobrazené k Requirementu |
|---|---|
| B-02-service-realization | Automatická fakturácia obsluhuje Vyúčtovanie a fakturáciu v riadku pobytu; Účtovník je priradený k obom elementom s týmto názvom; Správa spotreby obsluhuje Evidenciu spotreby |
| B-02-business-process-cooperation-01 | proces číta Rezerváciu, číta a zapisuje Faktúru, realizuje Fakturáciu a zúčtovanie |
| B-02-business-process-cooperation-04 | proces číta Spotrebu a zapisuje Faktúru |
| B-01-requirements-realization | Automatická fakturácia realizuje Requirement |
| B-02-application-usage | Vyúčtovanie a fakturáciu obsluhuje iba Párovanie platieb; Automatická fakturácia nie je zobrazená; proces číta a zapisuje Faktúru |
| B-01-application-structure | Fakturácia a účtovníctvo → Účtovný doklad; Evidencia Spotreby → Konzumný lístok; Recepcia → Profil hosťa, Záznam rezervácie; Manažment → Cenník a tarify |
| B-01-application-cooperation | Flow z Hotelovej aplikácie do Fakturácie; závislosti Fakturácie na iných komponentoch nie sú zobrazené |
| B-01-information-structure | Účtovný doklad realizuje Faktúru (financial.db); Konzumný lístok realizuje Spotrebu (hotel.db) |

Neotvorené pre túto úlohu: MOT, ORG, SC, TU, TECH, BPC02, BPC03. Údaje o nich pochádzajú z architecture-context.yaml. Model .qea nebol použitý; celý model nie je overený.

## 4. Chýbajúce informácie alebo rozpory

### 4.1 Povinný kontext (AGENTS kap. 4)
| Položka | Výsledok |
|---|---|
| Goal, Requirement | G-AutomatizaciaVyplnaniaUdajov, R-AutomatickeVystavovanieFaktur (`draft`) |
| Role | ROLE-UctovnikFinancnyPracovnik |
| Process, Business Service | BP-VyuctovanieAFakturacia (`draft`), BS-FakturaciaAZuctovanie |
| Application Usage | SR áno; AU nie; rozhranie AI-RecepcneRozhranie iba textovo (DEC-10) |
| Service Realization | AS-AutomatickaFakturacia ← AC-FakturaciaAUctovnictvo (SC, podľa architecture-context); záznam `draft` |
| Structure, dependencies | AC-FakturaciaAUctovnictvo → 3 komponenty iba na čítanie; čaká na ADR-007 (`Proposed`) |
| Cooperation | INT-010..013 (`draft`) |
| Data Objects | DO-UctovnyDoklad, DO-KonzumnyListok (`draft`); DO-ZaznamRezervacie rozšírený o typIzby; DO-ProfilHosta, DO-CennikATarify |
| Lifecycle | **LC pre DO-UctovnyDoklad chýba** – kap. 6.4 |
| Rules, scenarios, stories | **chýbajú** – kap. 6 |
| Quality / security / privacy / audit | **QR chýbajú** – kap. 6.4; audit vystavenia je v DEC-8, čítanie sa nezaznamenáva, uchovávanie mimo rozsahu (D-8) |
| ADR | ADR-007: používateľ ho prijal (D-2); stav v súbore je ešte `Proposed`, mení ho človek |
| Technológia | textovo ako ADR-004 (Python, in-memory) |
| Deployable Artifact | not applicable (potvrdené používateľom); deployment.yaml ho pre tento Requirement ešte neuvádza |
| Reuse | not applicable (potvrdené používateľom) |

### 4.2 Zistenia
- **P1**: Requirement, DEC-1..11, BP-VyuctovanieAFakturacia, service realization, AC-FakturaciaAUctovnictvo, AC-EvidenciaSpotreby, oba nové DO a INT-010..013 sú `draft`. manifest.yaml pritom uvádza baseline 0.8.0 `approved`; ten stav drafty neschvaľuje.
- **P2**: Prípravný commit 9e308e8 doplnil do záznamov so stavom `approved` nové údaje: povinné pole typIzby v DO-ZaznamRezervacie a Requirement v AC-RecepciaARezervacie, AC-ManazmentACenotvorba, DO-ProfilHosta a DO-CennikATarify. Schválenie týchto doplnení nie je zaznamenané.
- **P3** (vyriešené): views pri väzbách BO-Faktura, BO-Rezervacia a BO-Spotreba v architecture-context.yaml sú zosúladené s obrázkami.
- **P4** (rozhodnuté): model má dva elementy „Vyúčtovanie a fakturácia“ (BPC01/AU a BPC04); v špecifikácii sa vedú ako jeden proces BP-VyuctovanieAFakturacia (potvrdené používateľom).
- **P5**: V code DO-ZaznamRezervacie typIzby nemá. IMPLEMENT_CHANGE ho bude musieť doplniť vrátane testovacích dát; approved contracts kalendára a vyhľadávania toto pole neobsahujú a meniť sa nemusia.
- **P6**: Noci sa počítajú z dní rezervácie (DEC-5), nie zo skutočného check-inu a check-outu, ktoré smú nastať v ľubovoľný deň (BR-018). Skorší odchod sa účtuje celý. Je to dôsledok DEC-5, potvrdiť zámer spolu s D-1.
- **P7**: technology-context.yaml dostal odsek pre tento Requirement; či naň platí spoločné `reviewed_by`, je UNKNOWN.
- **P8**: ADR-007 v repozitári a „ADR-07“ v modeli sú rôzne rozhodnutia s podobným číslom. ADR-007 navrhuje vlastný modul spotreby, čím sa dotýka otázky ADR-07 (nahradiť alebo integrovať reštauračný systém, gap G4).
- **P9**: BPC01 (check-in, check-out) a BPC02 (Zaevidovanie požiadavky) pri poslednej kontrole modelu kreslili zápis Stavu izby, čo odporuje BR-015 a BR-006. Známy nesúlad, fakturáciu neblokuje.

## 5. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-AutomatickeVystavovanieFaktur"
  specification_baseline: "0.8.0"
  reason: "Doplniť stories, scenarios, rules, lifecycle, QR a traceability pred DESIGN_CONTRACT"
  affected:
    goals: ["G-AutomatizaciaVyplnaniaUdajov"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-AutomatickaFakturacia", "AS-SpravaCennikovAOptimalizaciaCien", "AS-SpravaRezervaciiACheckIn", "AS-SpravaSpotreby"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-EvidenciaSpotreby", "AC-RecepciaARezervacie", "AC-ManazmentACenotvorba", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["INT-010", "INT-011", "INT-012", "INT-013", "AI-RecepcneRozhranie", "sprava-cennikov (iba použitie)"]
    data_objects: ["DO-UctovnyDoklad", "DO-KonzumnyListok", "DO-ZaznamRezervacie", "DO-ProfilHosta", "DO-CennikATarify"]
    technology_elements: ["ART-FinancialDb, ART-HotelDb, ART-GuestsDb (iba model; úložisko je in-memory)"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-007"]
    scenarios: []
    tests: []
  open_questions: ["D-9"]
```

## 6. Navrhovaný výstup (všetko proposed)

### 6.1 User stories
```
US-DRAFT-016 – Vystavenie faktúry
Ako účtovník / finančný pracovník chcem pre odhlásenú rezerváciu vystaviť faktúru s automaticky doplnenými údajmi,
aby som ich neprepisoval ručne.
Väzby: R-AutomatickeVystavovanieFaktur; BP-VyuctovanieAFakturacia; BS-FakturaciaAZuctovanie; INT-010..013;
DO-UctovnyDoklad; BR-DRAFT-034..038; QR-DRAFT-015..017

US-DRAFT-017 – Čítanie faktúr
Ako účtovník / finančný pracovník chcem zobraziť vystavené faktúry,
aby som vedel, čo bolo hosťovi účtované.
Väzby: INT-010; DO-UctovnyDoklad; BR-DRAFT-039; QR-DRAFT-015, 016   (zoznam a detail, D-3)
```

### 6.2 Gherkin scenarios (owner potvrdzuje význam)
```gherkin
Feature: Vystavenie faktúry (US-DRAFT-016)

  Background:
    Given účtovník je prihlásený

  @SC-DRAFT-F-01 @BR-DRAFT-035 @BR-DRAFT-037
  Scenario: Faktúra za ubytovanie a spotrebu
    Given rezervácia v stave "Odhlasena" má typ izby "dvojlôžková" od 10.6. do 12.6.
    And aktívny cenník pre toto obdobie má pre "dvojlôžková" cenu 80 EUR za noc
    And k rezervácii patrí spotreba "Obed", 2 kusy po 12,50 EUR
    When účtovník vystaví faktúru
    Then faktúra obsahuje 3 noci po 80 EUR a spotrebu "Obed" za 25 EUR
    And suma spolu je 265 EUR
    And faktúra obsahuje číslo, čas vystavenia, idRezervacie, meno hosťa, izbu, od a do
    And faktúra je v stave "Vystavena"

  @SC-DRAFT-F-02 @BR-DRAFT-037
  Scenario: Rezervácia bez spotreby
    Given odhlásená rezervácia s oceniteľným pobytom nemá žiadnu spotrebu
    When účtovník vystaví faktúru
    Then faktúra vznikne bez položiek spotreby

  @SC-DRAFT-F-03 @BR-DRAFT-035
  Scenario: Pobyt cez dva aktívne cenníky
    Given odhlásená rezervácia "dvojlôžková" trvá od 30.8. do 2.9.
    And aktívny cenník do 31.8. má cenu 80 EUR a aktívny cenník od 1.9. cenu 60 EUR
    When účtovník vystaví faktúru
    Then 2 noci sú ocenené po 80 EUR a 2 noci po 60 EUR
    And suma za ubytovanie je 280 EUR

  @SC-DRAFT-F-04 @BR-DRAFT-035
  Scenario: Pobyt na jediný deň
    Given odhlásená rezervácia má od aj do 10.6. a cena za noc je 80 EUR
    When účtovník vystaví faktúru
    Then za ubytovanie je účtovaná 1 noc za 80 EUR

  @SC-DRAFT-F-05 @BR-DRAFT-035
  Scenario: Typ izby sa porovnáva bez ohľadu na veľkosť písmen
    Given odhlásená rezervácia má typ izby " Dvojlôžková "
    And aktívny cenník má tarifu pre "dvojlôžková"
    When účtovník vystaví faktúru
    Then pobyt je ocenený touto tarifou

  @SC-DRAFT-F-06 @BR-DRAFT-036
  Scenario: Noc bez aktívneho cenníka
    Given pre jednu noc odhlásenej rezervácie neexistuje aktívny cenník
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, ktorý údaj chýba

  @SC-DRAFT-F-07 @BR-DRAFT-035 @BR-DRAFT-036
  Scenario: Cenník v stave Koncept sa nepoužije
    Given obdobie rezervácie pokrýva iba cenník v stave "Koncept"
    When účtovník vystaví faktúru
    Then faktúra nevznikne

  @SC-DRAFT-F-08 @BR-DRAFT-036
  Scenario: Cenník nemá tarifu pre typ izby
    Given aktívny cenník nemá tarifu pre typ izby rezervácie
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, že chýba cena pre typ izby

  @SC-DRAFT-F-09 @BR-DRAFT-036
  Scenario: Rezervácia bez typu izby
    Given odhlásená rezervácia nemá určený typ izby
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, že chýba typ izby

  @SC-DRAFT-F-10 @BR-DRAFT-034
  Scenario Outline: Neodhlásená rezervácia sa nefakturuje
    Given rezervácia je v stave "<stav>"
    When účtovník vystaví faktúru
    Then faktúra nevznikne

    Examples:
      | stav        |
      | Rezervovana |
      | Ubytovana   |

  @SC-DRAFT-F-11 @BR-DRAFT-034
  Scenario: Neznáma rezervácia
    Given požadovaná rezervácia neexistuje
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, že rezervácia neexistuje

  @SC-DRAFT-F-12 @BR-DRAFT-034
  Scenario: Druhá faktúra pre tú istú rezerváciu
    Given pre rezerváciu už existuje faktúra
    When účtovník ju skúsi vystaviť znova
    Then pokus sa zamietne
    And existuje iba pôvodná faktúra

  @SC-DRAFT-F-13 @BR-DRAFT-034
  Scenario: Súbežné vystavenie
    Given pre odhlásenú rezerváciu nie je faktúra
    When dva pokusy o vystavenie prebehnú súčasne
    Then vznikne práve jedna faktúra a druhý pokus sa zamietne

  @SC-DRAFT-F-14 @BR-DRAFT-038
  Scenario: Neskoršie zmeny faktúru nemenia
    Given pre rezerváciu je vystavená faktúra
    When sa potom zmení cenník alebo pribudne spotreba
    Then faktúra obsahuje pôvodné položky a sumu

  @SC-DRAFT-F-15 @BR-DRAFT-034
  Scenario: Check-out faktúru nevystaví
    Given rezervácia je v stave "Ubytovana"
    When recepčný zapíše check-out
    Then pre rezerváciu nevznikne faktúra

  @SC-DRAFT-F-16 @QR-DRAFT-017
  Scenario Outline: Nedostupný zdroj údajov
    Given <zdroj> je dočasne nedostupný
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník vidí chybu a môže akciu zopakovať ručne

    Examples:
      | zdroj               |
      | zdroj rezervácií    |
      | zdroj cenníkov      |
      | zdroj spotreby      |

  @SC-DRAFT-F-17 @QR-DRAFT-017
  Scenario: Nedostupná fakturácia
    Given fakturácia je dočasne nedostupná
    When účtovník vystaví faktúru
    Then vidí chybu a môže akciu zopakovať ručne
```
```gherkin
Feature: Čítanie faktúr a oprávnenia (US-DRAFT-017)

  @SC-DRAFT-F-18 @BR-DRAFT-039
  Scenario: Zobrazenie vystavenej faktúry
    Given existuje vystavená faktúra
    When účtovník ju zobrazí
    Then vidí všetky údaje faktúry vrátane roly a času vystavenia

  @SC-DRAFT-F-19 @QR-DRAFT-015
  Scenario Outline: Iná rola nemá prístup k faktúram
    Given používateľ je prihlásený ako <rola>
    When sa pokúsi vystaviť alebo zobraziť faktúru
    Then akcia sa nevykoná
    And je informovaný o chýbajúcom oprávnení

    Examples:
      | rola              |
      | recepčný          |
      | pracovník údržby  |
      | hotelový manažér  |

  @SC-DRAFT-F-20 @QR-DRAFT-015
  Scenario: Neprihlásený používateľ
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť faktúru
    Then faktúra sa nezobrazí
    And je informovaný, že sa musí prihlásiť
```

```gherkin
Feature: Doplnenia po rozhodnutiach D-3 až D-6

  Background:
    Given účtovník je prihlásený

  @SC-DRAFT-F-21 @BR-DRAFT-040
  Scenario: Čísla faktúr idú v rade za rok
    Given posledná faktúra vystavená v roku 2026 má číslo "2026-0001"
    When účtovník v roku 2026 vystaví ďalšiu faktúru
    Then faktúra má číslo "2026-0002"

  @SC-DRAFT-F-22 @BR-DRAFT-040
  Scenario: Nový rok začína nový rad
    Given v roku 2027 ešte nebola vystavená žiadna faktúra
    When účtovník vystaví faktúru
    Then faktúra má číslo "2027-0001"

  @SC-DRAFT-F-23 @BR-DRAFT-041
  Scenario Outline: Neplatný konzumný lístok zabráni vystaveniu
    Given k odhlásenej rezervácii patrí konzumný lístok, ktorý má <chyba>
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, ktorý údaj je neplatný

    Examples:
      | chyba                                |
      | prázdny názov položky                |
      | množstvo 0                           |
      | desatinné množstvo                   |
      | cenu 0 EUR                           |
      | cenu s 3 desatinnými miestami        |

  @SC-DRAFT-F-24 @BR-DRAFT-042
  Scenario: Noci s rovnakou cenou tvoria jednu položku
    Given odhlásená rezervácia cez dva aktívne cenníky má všetky noci za 80 EUR
    When účtovník vystaví faktúru
    Then faktúra má jednu položku ubytovania so všetkými nocami

  @SC-DRAFT-F-25 @BR-DRAFT-043
  Scenario: Zoznam faktúr podľa času vystavenia
    Given existujú dve vystavené faktúry
    When účtovník zobrazí zoznam faktúr
    Then vidí obe so všetkými údajmi, staršiu ako prvú

  @SC-DRAFT-F-26 @BR-DRAFT-043
  Scenario: Prázdny zoznam faktúr
    Given neexistuje žiadna faktúra
    When účtovník zobrazí zoznam faktúr
    Then vidí prázdny zoznam

  @SC-DRAFT-F-27 @BR-DRAFT-044
  Scenario: Neexistujúca faktúra
    Given faktúra s číslom "2026-9999" neexistuje
    When účtovník ju zobrazí
    Then je informovaný, že faktúra neexistuje

  @SC-DRAFT-F-28 @BR-DRAFT-044
  Scenario: Oprávnenie sa kontroluje pred existenciou
    Given používateľ je prihlásený ako recepčný
    When sa pokúsi vystaviť faktúru pre neznámu rezerváciu
    Then je informovaný o chýbajúcom oprávnení
```

### 6.3 Rules a invarianty
```yaml
business_rules_proposed:
  - { id: "BR-DRAFT-034", type: "invariant", source: "DEC-2, DEC-7",
      statement: "Faktúra vzniká iba na vyžiadanie účtovníka pre existujúcu rezerváciu v stave Odhlasena. Na rezerváciu je najviac jedna faktúra, aj pri súbežných pokusoch. Check-out faktúru nevystavuje." }
  - { id: "BR-DRAFT-035", type: "rule", source: "DEC-5",
      statement: "Noci sú všetky dni od od po do vrátane. Každá noc sa ocení tarifou pre typ izby rezervácie z cenníka v stave Aktivny v čase vystavenia, ktorý ju pokrýva; typ izby sa porovnáva ako v BR-026." }
  - { id: "BR-DRAFT-036", type: "rule", source: "DEC-6",
      statement: "Ak chýba cena pre niektorú noc, typ izby alebo iný potrebný údaj, faktúra nevznikne ani sčasti a actor dostane informáciu, čo chýba." }
  - { id: "BR-DRAFT-037", type: "rule", source: "DEC-3, DEC-4, DEC-5",
      statement: "Faktúra obsahuje číslo, čas vystavenia, idRezervacie, meno hosťa, izbu, od, do, položky ubytovania, všetky položky spotreby rezervácie s cenami z konzumných lístkov a sumu spolu v EUR bez rozpisu DPH. Chýbajúca spotreba nie je chyba." }
  - { id: "BR-DRAFT-038", type: "invariant", source: "DEC-7",
      statement: "Vystavená faktúra sa nemení, nemaže ani nestornuje; neskoršie zmeny cenníka, rezervácie alebo spotreby ju neovplyvnia. Vystavenie nemení žiadne zdrojové údaje." }
  - { id: "BR-DRAFT-039", type: "rule", source: "DEC-8",
      statement: "Faktúry vystavuje a číta iba ROLE-UctovnikFinancnyPracovnik. Pri faktúre sa uchováva rola actora a čas vystavenia." }
  - { id: "BR-DRAFT-040", type: "invariant", source: "DEC-13",
      statement: "Číslo faktúry je RRRR-NNNN: rok vystavenia a poradie v rámci roka od 0001; je jedinečné. Medzery v rade a určenie roka: otvorené (D-9)." }
  - { id: "BR-DRAFT-041", type: "rule", source: "DEC-14",
      statement: "Konzumný lístok je platný, ak má neprázdny názov, množstvo ako celé číslo > 0 a jednotkovú cenu > 0 s najviac 2 desatinnými miestami. Neplatný lístok zabráni vystaveniu faktúry." }
  - { id: "BR-DRAFT-042", type: "rule", source: "DEC-14",
      statement: "Noci s rovnakou cenou za noc tvoria jednu položku ubytovania. Každý konzumný lístok tvorí samostatnú položku spotreby." }
  - { id: "BR-DRAFT-043", type: "rule", source: "DEC-12",
      statement: "Čítanie faktúr je zoznam všetkých faktúr so všetkými údajmi, bez filtra a limitu, zoradený podľa času vystavenia a potom čísla, a detail podľa čísla faktúry." }
  - { id: "BR-DRAFT-044", type: "rule", source: "DEC-15",
      statement: "Kontroly sa vyhodnocujú v poradí 401, 403, 400, 404 (neznáma rezervácia alebo faktúra), 409 (rezervácia nie je Odhlasena, faktúra existuje, údaj chýba alebo je neplatný; s rozlíšeným dôvodom); nedostupnosť služby alebo zdroja je 503." }
```

### 6.4 Lifecycle a quality requirements
```yaml
lifecycles_proposed:
  - id: "LC-DO-UctovnyDoklad"
    data_object: "DO-UctovnyDoklad"
    initial_state: "Vystavena"
    transitions: []
    notes: ["Jediný stav; bez úpravy a storna (DEC-7)."]

quality_requirements_proposed:
  - id: "QR-DRAFT-015"
    category: "security"
    statement: "Iba autentifikovaný používateľ AC-HotelovaAplikacia s rolou ROLE-UctovnikFinancnyPracovnik; X-Role, chýbajúca rola 401, rola bez oprávnenia 403."
    owner: "AC-FakturaciaAUctovnictvo"
    scenarios: ["SC-DRAFT-F-19", "SC-DRAFT-F-20"]
  - id: "QR-DRAFT-016"
    category: "privacy"
    statement: "Z DO-ProfilHosta sa na faktúre uchováva a poskytuje iba meno hosťa, iba oprávnenej role. Čítanie sa nezaznamenáva; doba uchovávania je mimo rozsahu (D-8)."
    owner: "AC-FakturaciaAUctovnictvo"
    scenarios: ["SC-DRAFT-F-18", "SC-DRAFT-F-19"]
  - id: "QR-DRAFT-017"
    category: "reliability"
    statement: "Pri nedostupnosti služby alebo zdroja údajov faktúra nevznikne, zobrazí sa chyba a actor akciu zopakuje ručne; bez automatického retry, push a idempotency key (QR-001)."
    owner: "AC-FakturaciaAUctovnictvo"
    scenarios: ["SC-DRAFT-F-16", "SC-DRAFT-F-17"]
```
Poznámka: ručné zopakovanie nevytvorí duplicitu (BR-DRAFT-034). SLA nie je určené a draft ho nepridáva.

### 6.5 Glossary (návrh doplnenia)
- **Noc**: každý deň od prvého po posledný deň rezervácie vrátane; účtuje sa ako jedna noc. IDs: DO-ZaznamRezervacie, BR-DRAFT-035.
- **Položka faktúry**: riadok ubytovania alebo spotreby so sumou. IDs: DO-UctovnyDoklad.

## 7. Validation results
| Kontrola | Výsledok |
|---|---|
| Použité existujúce ID sú v textových podkladoch | PASS |
| Requirement a Service Realization podľa obrázkov REQ, SR | PASS |
| Application Usage v obrázku AU | UNKNOWN (AS nie je zobrazená; SR väzbu na proces zobrazuje) |
| Väzba služby na AI-RecepcneRozhranie v obrázku | UNKNOWN (iba DEC-10) |
| Zhoda architecture-context s obrázkami vo výreze (Faktúra, Rezervácia, Spotreba) | PASS |
| Schválenie Requirementu a DEC-1..11 | PASS rozhodnutím D-1; status v súboroch ešte `draft` |
| ADR-007 rozhodnuté | PASS rozhodnutím D-2; stav v súbore ešte `Proposed` |
| Rules, scenarios, lifecycle, QR v autoritatívnych súboroch | FAIL (chýbajú) |
| Traceability v traceability.yaml | FAIL (chýba) |
| Contract, testy, code | not applicable v PREPARE_SPEC |

## 8. Traceability summary (návrh)
- G-AutomatizaciaVyplnaniaUdajov → R-AutomatickeVystavovanieFaktur ← AS-AutomatickaFakturacia ← AC-FakturaciaAUctovnictvo
- R → BP-VyuctovanieAFakturacia → BS-FakturaciaAZuctovanie
- INT-010 → US-DRAFT-016, 017 → DO-UctovnyDoklad
- INT-011 → DO-CennikATarify; INT-012 → DO-ZaznamRezervacie, DO-ProfilHosta; INT-013 → DO-KonzumnyListok
- BR-DRAFT-034 → F-10..13, 15; 035 → F-01, 03..05, 07; 036 → F-06..09; 037 → F-01, 02; 038 → F-14; 039 → F-18; 040 → F-21, 22; 041 → F-23; 042 → F-24; 043 → F-25, 26; 044 → F-27, 28
- QR-DRAFT-015 → F-19, 20; QR-DRAFT-016 → F-18, 19; QR-DRAFT-017 → F-16, 17

## 9. Rozhodnutia a otvorená otázka

Kontext: R-AutomatickeVystavovanieFaktur, baseline 0.8.0 / B-02. Rozhodol používateľ 2026-12-13.

| Otázka | Rozhodnutie | Návrh zápisu |
|---|---|---|
| D-1 | Requirement, DEC-1..11 a doplnenia v approved záznamoch sú schválené | status `approved` |
| D-2 | ADR-007 prijatý | stav Accepted nastaví človek |
| D-3 | Zoznam všetkých faktúr a detail | DEC-12 |
| D-4 | Číslo v ročnom rade, napr. 2026-0001 | DEC-13 |
| D-5 | Množstvo celé > 0, cena > 0 na 2 miesta, neplatný lístok zabráni vystaveniu, rovnaká cena = jedna položka | DEC-14 |
| D-6 | Poradie 401, 403, 400, 404, 409, 503 | DEC-15 |
| D-7 | Účtovník zadá idRezervacie získané mimo systému; vyhľadávanie sa nepridáva | DEC-16 |
| D-8 | Čítanie sa nezaznamenáva; uchovávanie mimo rozsahu | DEC-17 |
| Potvrdenia | Deployable Artifact a reuse not applicable; jeden proces pre oba elementy; nesúlad P9 je známy | scope_notes, architecture-context |

### DECISION REQUIRED – D-9 (číselný rad)
Kontext: DEC-13, DO-UctovnyDoklad.cisloFaktury, BR-DRAFT-040.
Neurčuje: či smú v rade vzniknúť medzery a podľa ktorého času sa určuje rok.
- A. Bez medzier (neúspešný pokus číslo nespotrebuje); rok podľa vystavene_kedy v UTC.
- B. Medzery povolené alebo rok podľa miestneho času hotela.

Odporúčanie AI: A. Otázka: Platí A? Zápis: Rule.

Blokuje: iba číslovanie (BR-DRAFT-040, SC-DRAFT-F-21, F-22) a s ním operáciu vystavenia v contracte.

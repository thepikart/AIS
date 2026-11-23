> ZAPRACOVANÉ: stories (US-007..010), scenáre (SC-036..SC-069), rules (BR-012..018), QR-006..008, LC-DO-ZaznamRezervacie, ADR-006, DEC-17 a traceability sú v spec. Nepoužíva sa ako vstup.

# DRAFT v2 – R-InteraktivnyKalendarObsadenosti

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.5.0, architektonický baseline B-01.
Autor: AI. Zapracovanie do autoritatívnych súborov a manifestu vykoná človek. Nahrádza v1 (`DRAFT-R-InteraktivnyKalendarObsadenosti.md`), ktorého DEC-12..DEC-16 sú už zapísané v requirements.yaml.

## 1. Pochopenie úlohy
Po zápise DEC-12..16 prekontrolovať zmenené podklady a doplniť iba chýbajúce textové specifications (stories, scenarios, rules, lifecycle, QR, ADR draft, traceability) a otázky. Contract ani code sa negenerujú.

## 2. Režim a specification baseline
PREPARE_SPEC, spec 0.5.0, B-01.

Zmeny oproti v1 (git diff voči HEAD `cbb4b8c`):
- requirements.yaml: pribudli DEC-12 (A), DEC-13 (A), DEC-14 (A), DEC-15 (A), DEC-16 (A); scope_notes obsahuje Hlásenie pobytu.
- interactions.yaml: INT-006 používa approved contract stav-izby (zobrazitStavyIzieb, zobrazitStavIzby) pod rolou ACT-Recepcny.
- actors-processes.yaml: BP-CheckIn má výnimky pre nedostupný stav izby (DEC-15) a súbeh (DEC-14).
- Ostatné súbory a všetky obrázky sú od v1 nezmenené (podľa časov zmeny súborov).

## 3. Použité autoritatívne vstupy
Opäť prečítané: manifest.yaml, requirements.yaml, actors-processes.yaml, interactions.yaml a zhodou časov nezmenené components.yaml, data-objects.yaml, service-realization.yaml, glossary.md, business-rules.yaml (BR-001..011), quality-requirements.yaml (QR-001..005), lifecycles.yaml, technology-context.yaml, deployment.yaml, ADR-003, ADR-005, stav-izby.openapi.yaml, traceability.yaml, contract-design-profile.yaml.
Obrázky B-01 (SR, AU, AST, REQ, BPC01, IS, ACO) som otvorila v predchádzajúcom behu; súbory sa nezmenili, preto tvrdenia P1–P10 z v1 preberám. MOT, SC, TECH, TU, ORG, BPC02–04 ostávajú neotvorené (UNKNOWN).
Neoverené: DEC-12..16 a nové zápisy nemajú `reviewed_by`; zápis `approved` preberám bez overenia schválenia. Zápis „(A)“ považujem za rozhodnutie človeka zaznamenané v requirements.yaml.

## 4. Stav otvorených bodov z v1
| v1 | Stav | Poznámka |
|---|---|---|
| G3, G4 (INT-006, ADR) | rozhodnuté DEC-12; ADR zostáva predložiť | draft ADR v 6.7; ADR-005 (Accepted) tvrdí „žiadna nová závislosť“, DEC-12 ju pridáva; ACO/AST ju stále nezobrazujú (P10) |
| G5, G6, G8, G9 | rozhodnuté DEC-13 | zvyšné nejasnosti v DEC-17 |
| G10, G11 | rozhodnuté DEC-14 | |
| G12 | rozhodnuté DEC-15 | |
| G7 | rozhodnuté DEC-16 (mimo rozsahu) | BP-CheckIn a BP-CheckOut majú v `accesses_business_objects` stále BO-HlasenieSpobytu (zhoduje sa s BPC01); odporúčam poznámku v `model_notes`, rozhodnutie je na človeku |
| G1, G2, G13–G15 | draft nižšie | |
| G16, G17, G18 | otvorené, neblokujú | Business Service nie je určená; deployment.yaml neuvádza tento Requirement; Work Package, reuse, GAP nevykonané |

### Nové nálezy
| # | Nález | Blokuje |
|---|---|---|
| N1 ▶ | DEC-3 hovorí, že blokovanie vychádza z aktuálneho stavu izby, nie po dňoch. Nie je určené, či je izba v zvolenom období blokovaná vo všetkých dňoch, alebo iba od dnešného dňa. | scenár blokovanej izby, contract |
| N2 ▶ | DEC-13 zobrazuje izby, ktoré majú v období „rezerváciu alebo záznam stavu“. Nie je určené, či sa rezervácia v stave Odhlasena počíta ako „má rezerváciu“ (izba bez príznaku). | scenár zoznamu izieb |
| N3 ▶ | Ak má izba v deň viac rezervácií, detail má obsahovať idRezervacie, od, do a stav, ale nie je určené, či sa zobrazia všetky. | scenár detailu |
| N4 | approved contract stav-izby uvádza `x-interactions: [INT-003, INT-004]` a mapping neobsahuje INT-006. DEC-12 hovorí, že sa nemení; väzba INT-006 sa preto zapisuje iba do traceability. | – (na vedomie) |
| N5 | QR-001 a QR-002 sú formulované pre tickety, QR-004 pre stav izby; pre INT-005 (iba ACT-Recepcny) chýba QR a vlastník QR nie je určený. | draft QR; owner potvrdí človek |

## 5. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-InteraktivnyKalendarObsadenosti"
  specification_baseline: "0.5.0"
  reason: "Doplniť stories, scenarios, rules, lifecycle, QR, draft ADR a traceability po DEC-1..16 pred DESIGN_CONTRACT"
  affected:
    goals: ["G-PrehladBlokovanychAObsadenychIzieb"]
    actors_roles: ["ACT-Recepcny"]
    business_processes: ["BP-CheckIn", "BP-CheckOut"]
    business_services: []
    application_services: ["AS-SpravaRezervaciiACheckIn", "AS-RealTimeStavIzieb"]
    application_components: ["AC-RecepciaARezervacie", "AC-UdrzbaAServis", "AC-HotelovaAplikacia", "AI-RecepcneRozhranie"]
    interfaces_contracts: ["INT-005", "INT-006", "stav-izby 0.1.0 (approved, bez zmeny)"]
    data_objects: ["DO-ZaznamRezervacie", "DO-StavIzby"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-003", "ADR-004", "ADR-005", "ADR-DRAFT-006 (Proposed)"]
    scenarios: []
    tests: []
  open_questions: ["DEC-17"]
```

## 6. Navrhovaný výstup (všetko proposed; „DRAFT“ ID sú návrhy nových ID)

### 6.1 User stories
```
US-DRAFT-007 – Zobrazenie kalendára obsadenosti
Ako recepčný chcem pre zvolené obdobie vidieť rezervované, obsadené a blokované izby,
aby som predišiel overbookingu.
Väzby: R-InteraktivnyKalendarObsadenosti; G-PrehladBlokovanychAObsadenychIzieb; ACT-Recepcny; AS-SpravaRezervaciiACheckIn;
AS-RealTimeStavIzieb; INT-005; INT-006; DO-ZaznamRezervacie; DO-StavIzby; BR-DRAFT-012, BR-DRAFT-013, BR-DRAFT-017; QR-DRAFT-006..008
```
```
US-DRAFT-008 – Detail izby a dňa
Ako recepčný chcem pre vybranú izbu a deň zobraziť detail,
aby som vedel, ktorá rezervácia sa dňa týka a mohol zapísať check-in alebo check-out.
Väzby: R-InteraktivnyKalendarObsadenosti; ACT-Recepcny; INT-005; DO-ZaznamRezervacie; BR-DRAFT-013, BR-DRAFT-017
```
```
US-DRAFT-009 – Zápis check-inu
Ako recepčný chcem v kalendári zapísať check-in, aby bola rezervácia vedená ako ubytovaná a izba obsadená.
Väzby: BP-CheckIn; AS-SpravaRezervaciiACheckIn; AS-RealTimeStavIzieb; INT-005; INT-006; DO-ZaznamRezervacie; LC-DO-ZaznamRezervacie;
BR-DRAFT-014, BR-DRAFT-015, BR-DRAFT-016, BR-DRAFT-018
```
```
US-DRAFT-010 – Zápis check-outu
Ako recepčný chcem v kalendári zapísať check-out, aby izba už nebola vedená ako obsadená.
Väzby: BP-CheckOut; AS-SpravaRezervaciiACheckIn; INT-005; DO-ZaznamRezervacie; LC-DO-ZaznamRezervacie; BR-DRAFT-014, BR-DRAFT-016, BR-DRAFT-018
```
Poznámka: DEC-16 – Hlásenie pobytu je mimo rozsahu, preto žiadna story ho nespomína.

### 6.2 Gherkin scenarios (draft; owner Requirementu potvrdzuje význam)
Tag `@depends:DEC-17` označuje scenár závislý od otvorenej otázky; jeho výsledok je návrh.

```gherkin
Feature: Kalendár obsadenosti (US-DRAFT-007)

  @SC-DRAFT-K-01 @BR-DRAFT-012
  Scenario: Izba s rezerváciou v stave Rezervovana je v dňoch rezervácie rezervovaná
    Given izba 101 má rezerváciu v stave "Rezervovana" na dni 10. až 12.
    When recepčný zobrazí kalendár pre obdobie 9. až 13.
    Then recepčný vidí izbu 101 ako rezervovanú v dňoch 10., 11. a 12.
    And recepčný nevidí izbu 101 ako rezervovanú v dňoch 9. a 13.

  @SC-DRAFT-K-02 @BR-DRAFT-012
  Scenario: Izba s rezerváciou v stave Ubytovana je obsadená
    Given izba 102 má rezerváciu v stave "Ubytovana" na dni 10. až 12.
    When recepčný zobrazí kalendár pre obdobie 10. až 12.
    Then recepčný vidí izbu 102 ako obsadenú v dňoch 10., 11. a 12.

  @SC-DRAFT-K-03 @BR-DRAFT-012
  Scenario: Odhlásená rezervácia izbu nerezervuje ani neobsadzuje
    Given izba 103 má rezerváciu v stave "Odhlasena" na dni 10. až 12.
    When recepčný zobrazí kalendár pre obdobie 10. až 12.
    Then recepčný nevidí izbu 103 ako rezervovanú ani obsadenú

  @SC-DRAFT-K-04 @BR-DRAFT-012
  Scenario: Prekrývajúce sa rezervácie sú viditeľné naraz
    Given izba 107 má rezerváciu v stave "Ubytovana" na dni 10. až 12.
    And izba 107 má rezerváciu v stave "Rezervovana" na dni 12. až 14.
    When recepčný zobrazí kalendár pre obdobie 10. až 14.
    Then recepčný vidí izbu 107 v deň 12. ako obsadenú aj rezervovanú

  @SC-DRAFT-K-05 @BR-DRAFT-012 @depends:DEC-17
  Scenario: Izba v údržbe je blokovaná
    Given izba 104 má aktuálny stav "VUdrzbe"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný vidí izbu 104 ako blokovanú

  @SC-DRAFT-K-06 @BR-DRAFT-012
  Scenario: Pripravená izba a izba bez záznamu stavu nie sú blokované
    Given izba 105 má stav "Pripravena"
    And pre izbu 106 ešte nikto nezaznamenal stav
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný nevidí izbu 105 ani izbu 106 ako blokovanú

  @SC-DRAFT-K-07 @BR-DRAFT-013
  Scenario: Kalendár nezobrazuje údaje hosťa
    Given izba 101 má rezerváciu hosťa v stave "Rezervovana"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný nevidí v kalendári údaje hosťa

  @SC-DRAFT-K-08 @BR-DRAFT-017 @depends:DEC-17
  Scenario: Kalendár zobrazuje izby s rezerváciou alebo záznamom stavu v období
    Given izba 101 má rezerváciu v období
    And izba 105 má zaznamenaný stav
    And izba 200 nemá v období rezerváciu ani záznam stavu
    When recepčný zobrazí kalendár pre toto obdobie
    Then recepčný vidí izby 101 a 105
    And recepčný nevidí izbu 200

  @SC-DRAFT-K-09 @BR-DRAFT-017
  Scenario: Obdobie s začiatkom po konci sa zamietne
    Given recepčný je prihlásený
    When recepčný zvolí obdobie od 14. do 10.
    Then kalendár sa nezobrazí
    And recepčný je informovaný o neplatnom období

  @SC-DRAFT-K-10 @QR-DRAFT-007
  Scenario: Pracovník údržby nemá prístup ku kalendáru
    Given používateľ je prihlásený s rolou pracovník údržby
    When sa pokúsi zobraziť kalendár obsadenosti
    Then kalendár sa nezobrazí
    And používateľ je informovaný o chýbajúcom oprávnení

  @SC-DRAFT-K-11 @QR-DRAFT-007
  Scenario: Neprihlásený používateľ nevidí kalendár
    Given používateľ nie je prihlásený do hotelovej aplikácie
    When sa pokúsi zobraziť kalendár obsadenosti
    Then kalendár sa nezobrazí
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-DRAFT-K-12 @QR-DRAFT-006
  Scenario: Nedostupný stav izby pri zobrazení kalendára
    Given stav izieb je dočasne nedostupný
    When recepčný zobrazí kalendár obsadenosti
    Then kalendár sa nezobrazí
    And recepčný vidí chybovú hlášku a môže akciu zopakovať ručne

  @SC-DRAFT-K-13 @QR-DRAFT-006 @QR-003
  Scenario: Stav izby VUdrzbe je v kalendári viditeľný pri najbližšom čítaní
    Given pracovník údržby zaznamenal izbe 104 stav "VUdrzbe"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný vidí izbu 104 ako blokovanú
```
```gherkin
Feature: Detail izby a dňa (US-DRAFT-008)

  @SC-DRAFT-K-14 @BR-DRAFT-013 @BR-DRAFT-017
  Scenario: Detail izby a dňa s rezerváciou
    Given izba 101 má v deň 11. rezerváciu v stave "Rezervovana" na dni 10. až 12.
    When recepčný zobrazí detail izby 101 a dňa 11.
    Then recepčný vidí identifikátor rezervácie, dni od a do a stav rezervácie
    And recepčný nevidí údaje hosťa

  @SC-DRAFT-K-15 @BR-DRAFT-017 @depends:DEC-17
  Scenario: Detail dňa s dvoma rezerváciami
    Given izba 107 má v deň 12. dve rezervácie
    When recepčný zobrazí detail izby 107 a dňa 12.
    Then recepčný vidí obe rezervácie s ich stavom

  @SC-DRAFT-K-16 @BR-DRAFT-017
  Scenario: Detail dňa bez rezervácie
    Given izba 101 nemá v deň 20. žiadnu rezerváciu
    When recepčný zobrazí detail izby 101 a dňa 20.
    Then recepčný vidí, že izba nie je v ten deň rezervovaná ani obsadená
```
```gherkin
Feature: Zápis check-inu (US-DRAFT-009)

  @SC-DRAFT-K-17 @BR-DRAFT-014
  Scenario: Recepčný zapíše check-in
    Given izba 101 má rezerváciu v stave "Rezervovana" a stav "Pripravena"
    When recepčný zapíše check-in tejto rezervácie
    Then rezervácia je v stave "Ubytovana"
    And recepčný vidí izbu 101 ako obsadenú

  @SC-DRAFT-K-18 @BR-DRAFT-015
  Scenario: Check-in nezmení stav izby
    Given izba 101 má rezerváciu v stave "Rezervovana" a stav "Pripravena"
    When recepčný zapíše check-in tejto rezervácie
    Then stav izby 101 zostane "Pripravena"

  @SC-DRAFT-K-19 @BR-DRAFT-015
  Scenario: Check-in do izby v údržbe sa zamietne
    Given izba 104 má rezerváciu v stave "Rezervovana" a stav "VUdrzbe"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Rezervovana"
    And recepčný je informovaný o dôvode zamietnutia

  @SC-DRAFT-K-20 @BR-DRAFT-014
  Scenario: Opakovaný check-in sa zamietne
    Given rezervácia je v stave "Ubytovana"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Ubytovana"

  @SC-DRAFT-K-21 @BR-DRAFT-014
  Scenario: Check-in neznámej rezervácie sa zamietne
    Given rezervácia s daným identifikátorom neexistuje
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And recepčný je informovaný, že rezervácia neexistuje

  @SC-DRAFT-K-22 @BR-DRAFT-014
  Scenario: Check-in odhlásenej rezervácie sa zamietne
    Given rezervácia je v stave "Odhlasena"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Odhlasena"

  @SC-DRAFT-K-23 @BR-DRAFT-016
  Scenario: Check-in zaznamená rolu a čas poslednej zmeny pobytu
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When recepčný zapíše check-in tejto rezervácie
    Then rezervácia eviduje rolu recepčný a čas zmeny

  @SC-DRAFT-K-24 @BR-DRAFT-014 @QR-DRAFT-007
  Scenario: Pracovník údržby nemôže zapísať check-in
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When pracovník údržby sa pokúsi zapísať check-in
    Then rezervácia zostane v stave "Rezervovana"
    And pracovník údržby je informovaný o chýbajúcom oprávnení

  @SC-DRAFT-K-25 @QR-DRAFT-006
  Scenario: Nedostupný stav izby pri check-ine
    Given stav izieb je dočasne nedostupný
    And izba 101 má rezerváciu v stave "Rezervovana"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa nevykoná
    And rezervácia zostane v stave "Rezervovana"
    And recepčný vidí chybovú hlášku a môže akciu zopakovať ručne

  @SC-DRAFT-K-26 @BR-DRAFT-018
  Scenario: Súbežný check-in tej istej rezervácie
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When dvaja recepční súčasne zapíšu check-in tejto rezervácie
    Then uspeje prvý zápis a rezervácia je v stave "Ubytovana"
    And druhý zápis sa zamietne

  @SC-DRAFT-K-27 @BR-DRAFT-018
  Scenario: Check-in je možný v ľubovoľný deň voči obdobiu rezervácie
    Given izba 101 má rezerváciu v stave "Rezervovana" na dni 10. až 12.
    When recepčný zapíše check-in tejto rezervácie v deň 8.
    Then rezervácia je v stave "Ubytovana"
```
```gherkin
Feature: Zápis check-outu (US-DRAFT-010)

  @SC-DRAFT-K-28 @BR-DRAFT-014
  Scenario: Recepčný zapíše check-out
    Given izba 102 má rezerváciu v stave "Ubytovana"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia je v stave "Odhlasena"
    And recepčný vidí izbu 102 ako neobsadenú

  @SC-DRAFT-K-29 @BR-DRAFT-015
  Scenario: Check-out nezmení stav izby a nekontroluje ho
    Given izba 102 má rezerváciu v stave "Ubytovana" a stav "VUdrzbe"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia je v stave "Odhlasena"
    And stav izby 102 zostane "VUdrzbe"

  @SC-DRAFT-K-30 @BR-DRAFT-014
  Scenario: Check-out rezervácie, ktorá nie je ubytovaná, sa zamietne
    Given rezervácia je v stave "Rezervovana"
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And rezervácia zostane v stave "Rezervovana"

  @SC-DRAFT-K-31 @BR-DRAFT-014
  Scenario: Opakovaný check-out sa zamietne
    Given rezervácia je v stave "Odhlasena"
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And rezervácia zostane v stave "Odhlasena"

  @SC-DRAFT-K-32 @BR-DRAFT-014
  Scenario: Check-out neznámej rezervácie sa zamietne
    Given rezervácia s daným identifikátorom neexistuje
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And recepčný je informovaný, že rezervácia neexistuje

  @SC-DRAFT-K-33 @QR-DRAFT-006
  Scenario: Check-out nezávisí od stavu izieb
    Given stav izieb je dočasne nedostupný
    And izba 102 má rezerváciu v stave "Ubytovana"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia je v stave "Odhlasena"

  @SC-DRAFT-K-34 @BR-DRAFT-018
  Scenario: Check-out je možný v ľubovoľný deň voči obdobiu rezervácie
    Given izba 102 má rezerváciu v stave "Ubytovana" na dni 10. až 12.
    When recepčný zapíše check-out tejto rezervácie v deň 15.
    Then rezervácia je v stave "Odhlasena"
```
Súbeh dvoch check-outov tej istej rezervácie nemá samostatný scenár; vyplýva z DEC-14 a SC-DRAFT-K-31 a nemá ďalšie pravidlo.

### 6.3 Návrh rules / invariants (proposed)
```yaml
business_rules_proposed:
  - id: "BR-DRAFT-012"
    title: "Príznaky rezervovaná, obsadená a blokovaná"
    type: "rule"
    statement: >
      Izba je v dni rezervovaná, ak v ten deň existuje rezervácia v stave Rezervovana, a obsadená, ak v ten deň existuje
      rezervácia v stave Ubytovana. Izba je blokovaná, ak má aktuálny stav VUdrzbe; stav sa neeviduje po dňoch.
      Všetky príznaky, ktoré v dni platia, sa zobrazia naraz. Rezervácia v stave Odhlasena izbu nerezervuje ani neobsadzuje.
    source: "DEC-3, DEC-13; stav Odhlasena vyplýva z data-objects.yaml a DEC-10 – NA POTVRDENIE"
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
    scenarios: ["SC-DRAFT-K-01", "K-02", "K-03", "K-04", "K-05", "K-06"]
  - id: "BR-DRAFT-013"
    title: "Kalendár nezobrazuje údaje hosťa"
    type: "invariant"
    statement: "Kalendár ani detail izby a dňa nezobrazujú údaje hosťa (DO-ProfilHosta)."
    source: "DEC-4, DEC-13"
    scenarios: ["SC-DRAFT-K-07", "K-14"]
  - id: "BR-DRAFT-014"
    title: "Check-in a check-out zapisuje iba recepčný povolenými prechodmi"
    type: "rule"
    statement: >
      Check-in a check-out zapisuje iba ACT-Recepcny. Check-in je povolený iba pre rezerváciu v stave Rezervovana,
      check-out iba pre rezerváciu v stave Ubytovana. Iný prechod, opakovaný zápis aj neznáma rezervácia sa zamietnu a stav sa nezmení.
    source: "DEC-10"
    scenarios: ["SC-DRAFT-K-17", "K-20", "K-21", "K-22", "K-24", "K-28", "K-30", "K-31", "K-32"]
  - id: "BR-DRAFT-015"
    title: "Check-in a check-out nemenia stav izby"
    type: "invariant"
    statement: >
      Check-in ani check-out stav izby (DO-StavIzby) nemení. Check-in je zamietnutý, ak má izba aktuálny stav VUdrzbe;
      check-out stav izby nekontroluje. DO-StavIzby mení iba AC-UdrzbaAServis (BR-006, ADR-005).
    source: "DEC-11, DEC-5, DEC-15"
    scenarios: ["SC-DRAFT-K-18", "K-19", "K-29"]
  - id: "BR-DRAFT-016"
    title: "Záznam poslednej zmeny pobytu"
    type: "rule"
    statement: "Pri check-ine a check-oute sa zaznamená rola actora a čas zmeny; uchováva sa iba posledná zmena, história sa nevedie."
    source: "DEC-11"
    scenarios: ["SC-DRAFT-K-23"]
  - id: "BR-DRAFT-017"
    title: "Obdobie, zobrazené izby a detail kalendára"
    type: "rule"
    statement: >
      Obdobie musí mať od <= do, bez maximálnej dĺžky. Kalendár zobrazuje izby, ktoré majú v období rezerváciu alebo záznam stavu.
      Detail izby a dňa obsahuje idRezervacie, od, do a stav rezervácie, bez údajov hosťa.
    source: "DEC-13 (jednotlivé body čakajú na DEC-17: N2, N3)"
    scenarios: ["SC-DRAFT-K-08", "K-09", "K-14", "K-15", "K-16"]
  - id: "BR-DRAFT-018"
    title: "Bez dátumového obmedzenia, súbeh zápisov"
    type: "rule"
    statement: >
      Check-in a check-out sa smú zapísať v ľubovoľný deň voči od a do. Pri súbehu zápisov tej istej rezervácie uspeje prvý,
      ďalšie sa zamietnu podľa BR-DRAFT-014; zámok medzi rezerváciami sa nepoužíva.
    source: "DEC-14"
    scenarios: ["SC-DRAFT-K-26", "K-27", "K-34"]
```
Rule pre Hlásenie pobytu sa nepripravuje (DEC-16).

### 6.4 Návrh lifecycle (proposed, do `lifecycles.yaml`)
```yaml
lifecycle_proposed:
  id: "LC-DO-ZaznamRezervacie"
  data_object: "DO-ZaznamRezervacie"
  initial_state: "Rezervovana"
  transitions:
    - { from: "Rezervovana", to: "Ubytovana", trigger: "recepčný zapísal check-in", guard_rules: ["BR-DRAFT-014", "BR-DRAFT-015", "BR-DRAFT-018"], requirements: ["R-InteraktivnyKalendarObsadenosti"] }
    - { from: "Ubytovana", to: "Odhlasena", trigger: "recepčný zapísal check-out", guard_rules: ["BR-DRAFT-014", "BR-DRAFT-018"], requirements: ["R-InteraktivnyKalendarObsadenosti"] }
  notes:
    - "Check-in a check-out stav izby nemenia (BR-DRAFT-015)."
    - "Odhlasena je koncový stav."
```
Prenos z data-objects.yaml; ktoré miesto je zdrojom pravdy, určí človek.

### 6.5 Návrh quality requirements (proposed)
```yaml
quality_requirements_proposed:
  - id: "QR-DRAFT-006"
    category: "reliability"
    statement: >
      Zmena zapísaná check-inom alebo check-outom a zmena stavu izby sú v kalendári viditeľné pri najbližšom čítaní.
      Ak je stav izby (AS-RealTimeStavIzieb) nedostupný, kalendár sa nezobrazí a check-in sa nevykoná; actor akciu zopakuje manuálne.
      Check-out stav izby nepoužíva, preto od jeho dostupnosti nezávisí. Bez automatického retry, push a idempotency key (DEC-7, DEC-15, QR-001, QR-003).
    scenarios: ["SC-DRAFT-K-12", "K-13", "K-25", "K-33"]
    owner: "NA POTVRDENIE človekom (N5)"
  - id: "QR-DRAFT-007"
    category: "security"
    statement: >
      Kalendár, detail, check-in a check-out vykonáva iba autentifikovaný používateľ AC-HotelovaAplikacia s rolou ACT-Recepcny;
      iná rola je zamietnutá (contract-design-profile.yaml: X-Role, chýbajúca rola 401, rola bez oprávnenia 403).
    scenarios: ["SC-DRAFT-K-10", "K-11", "K-24"]
  - id: "QR-DRAFT-008"
    category: "privacy"
    statement: "Údaje hosťa sa v kalendári ani v detaile neposkytujú (DEC-4; DO-ZaznamRezervacie je sensitive_data)."
    scenarios: ["SC-DRAFT-K-07", "K-14"]
```

### 6.6 Návrh glossary
Nové pojmy: **Rezervovaná izba** (BR-DRAFT-012), **Detail izby a dňa** (BR-DRAFT-017), **Obdobie kalendára** (od <= do, DEC-13).

### 6.7 Draft ADR (Proposed; stav nemením)
```
ADR-DRAFT-006 – Čítanie stavu izby komponentom AC-RecepciaARezervacie (INT-006)
Status: Proposed
Context: DEC-5 a DEC-12 pridávajú závislosť AC-RecepciaARezervacie -> AC-UdrzbaAServis (iba čítanie). ADR-005 (Accepted) uvádza
  „žiadna nová závislosť medzi komponentmi“; ACO a AST väzbu nezobrazujú.
Options: 1. approved contract stav-izby (zobrazitStavyIzieb, zobrazitStavIzby) pod rolou ACT-Recepcny; 2. samostatné vnútorné rozhranie.
Decision (návrh z DEC-12 A, na rozhodnutie človeka): možnosť 1. Approved contract sa nemení.
Consequences: DO-StavIzby ďalej mení iba AC-UdrzbaAServis; zoznam obsahuje iba izby so záznamom, čo stačí na blokované izby (BR-009);
  voči ADR-005 treba určiť vzťah (doplnenie / nahradenie) – rozhoduje človek.
Related: R-InteraktivnyKalendarObsadenosti, INT-005, INT-006, DO-StavIzby, ADR-003, ADR-004, ADR-005
```

### 6.8 Návrh traceability
- G-PrehladBlokovanychAObsadenychIzieb → R-InteraktivnyKalendarObsadenosti; R-… → BP-CheckIn, BP-CheckOut; → AS-SpravaRezervaciiACheckIn, AS-RealTimeStavIzieb; → INT-005, INT-006; → DO-ZaznamRezervacie → LC-DO-ZaznamRezervacie.
- AS-SpravaRezervaciiACheckIn → AC-RecepciaARezervacie; AS-RealTimeStavIzieb → AC-UdrzbaAServis; INT-005 → AS-SpravaRezervaciiACheckIn; INT-006 → AS-RealTimeStavIzieb; INT-006 → stav-izby (iba traceability, N4); INT-006 → ADR-DRAFT-006; INT-005, INT-006 → ADR-004.
- R-… → BR-DRAFT-012..018, QR-DRAFT-006..008, US-DRAFT-007..010, SC-DRAFT-K-01..34.
- BR-012 → K-01..06; BR-013 → K-07, 14; BR-014 → K-17, 20–22, 24, 28, 30–32; BR-015 → K-18, 19, 29; BR-016 → K-23; BR-017 → K-08, 09, 14–16; BR-018 → K-26, 27, 34.
- QR-006 → K-12, 13, 25, 33; QR-007 → K-10, 11, 24; QR-008 → K-07, 14.
- Existujúce BR-006, BR-009, QR-001, QR-003, QR-004 sa iba odkazujú.

## 7. Validation results
- PASS: ID existujú a sú konzistentné (requirements.yaml DEC-12..16, interactions INT-006, actors-processes BP-CheckIn/BP-CheckOut, components, data-objects, service-realization); INT-006 → operácie zobrazitStavyIzieb a zobrazitStavIzby existujú v stav-izby.openapi.yaml a povoľujú ACT-Recepcny.
- PASS: DEC-15 sa zhoduje s actors-processes (výnimky BP-CheckIn).
- PASS (obrázky z v1, nezmenené): P1–P4, P6–P9.
- Zaznamenané, nie opravené: P5, P10 (väzba AC-Recepcia → AC-Udrzba nie je v ACO/AST; vychádza z DEC-5, DEC-12), BO-HlasenieSpobytu ostáva v `accesses_business_objects` napriek DEC-16.
- UNKNOWN: schválenie DEC-1..16 človekom (`reviewed_by` chýba); MOT, SC, TECH, TU, ORG, BPC02–04 neotvorené.
- Otvorené: DEC-17, N5, G16–G18.
- Not applicable (zapísané v spec, potvrdenie človekom): nový UI klient, technológia, deployable Artifact; `deployment.yaml` tento Requirement menovite neuvádza.

## 8. Traceability summary
G-PrehladBlokovanychAObsadenychIzieb → R-InteraktivnyKalendarObsadenosti ← AS-SpravaRezervaciiACheckIn (REQ) → BP-CheckIn, BP-CheckOut ← ACT-Recepcny (SR). AC-RecepciaARezervacie → DO-ZaznamRezervacie; stav izby sa číta od AC-UdrzbaAServis cez approved contract stav-izby. Vetva Requirement → Rule → Scenario existuje iba ako návrh; contract a test neexistujú.

## 9. DECISION REQUIRED

### DEC-17 – Blokovanie v období, zobrazené izby a detail (N1, N2, N3)
**Kontext:** R-InteraktivnyKalendarObsadenosti, baseline 0.5.0, DEC-3, DEC-13, DO-ZaznamRezervacie, DO-StavIzby.
**Čo specification neurčuje:** (a) či je izba blokovaná vo všetkých dňoch zvoleného obdobia, alebo iba od dnešného dňa; (b) či rezervácia v stave Odhlasena stačí na zobrazenie izby v kalendári; (c) či detail dňa s viacerými rezerváciami zobrazí všetky.
**Možnosti:**
A. (a) blokovaná vo všetkých dňoch obdobia (platí aktuálny stav, DEC-3); (b) Odhlasena sa počíta ako rezervácia – izba sa zobrazí bez príznaku; (c) detail zobrazí všetky rezervácie dňa. Dôsledok: zhoduje sa s doslovným znením DEC-3 a DEC-13.
B. (a) blokovaná od dnešného dňa; (b) Odhlasena sa nepočíta; (c) detail zobrazí iba aktívnu rezerváciu. Dôsledok: nové pravidlá o dátumoch a o výbere rezervácie.
**Odporúčanie AI:** A (zodpovedá doslovným DEC-3 a DEC-13).
**Otázka pre človeka:** Platí pre (a), (b), (c) možnosť A?
**Kam zapísať rozhodnutie:** Requirement (DEC-17) a Rule BR-DRAFT-012/017.

## 10. ADR a ďalšie kroky
- ADR-DRAFT-006 predkladám človeku; ADR-005 nemením. ADR potrebuje rozhodnutie pred contractom INT-006 len formálne (contract sa nemení).
- Podľa DEC-12 sa approved contract stav-izby nemení; INT-006 nepotrebuje nový contract. Nový contract bude potrebný iba pre INT-005 (kalendár, detail, check-in, check-out) v DESIGN_CONTRACT, ktorý možno spustiť po zodpovedaní DEC-17.
- Na potvrdenie človekom: vlastník QR-DRAFT-006..008 (N5), not applicable pre deployment, Work Package, reuse a GAP (G17).
- Návrh zmeny manifestu: žiadny.

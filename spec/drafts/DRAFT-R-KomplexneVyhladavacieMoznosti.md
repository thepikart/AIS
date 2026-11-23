> ZAPRACOVANÉ: D-1..D-7 sú rozhodnuté (requirements.yaml DEC-10..16), stories US-011..012, scenáre SC-079..SC-098, rules BR-019..023 a QR-009..011 sú v spec. Nepoužíva sa ako vstup.

# DRAFT – R-KomplexneVyhladavacieMoznosti

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.6.0, architektonický baseline B-01.
**Aktualizácia:** otázky D-1..D-7 uzavreté rozhodnutím používateľa (splnomocnenie AI), zapísané ako DEC-10..DEC-16 v requirements.yaml; D-1 A, D-2 A, D-3 B, D-4 A, D-5 všetky stavy bez limitu so zoradením od, idRezervacie, D-6 A, D-7 potvrdené. Draft ID sa v spec premietli takto: US-DRAFT-011/012 → US-011/012, SC-DRAFT-V-01..20 → SC-079..098, BR-DRAFT-019..024 → BR-019..023, QR-DRAFT-009..011 → QR-009..011.
Autor: AI. Zapracovanie do autoritatívnych súborov a manifestu vykoná človek. Návrh nové ID sú označené `DRAFT` a nie sú ID existujúcich elementov modelu.

## 1. Pochopenie úlohy
Skontrolovať kontext Requirementu R-KomplexneVyhladavacieMoznosti (status `draft`) a pripraviť iba chýbajúce textové specifications: stories, Gherkin scenarios, rules, lifecycle (nepotrebný), QR, traceability a otázky. Contract ani code sa negenerujú.

## 2. Režim a baseline
PREPARE_SPEC, spec 0.6.0, B-01.

## 3. Použité autoritatívne vstupy
Prečítané: manifest.yaml, requirements.yaml (DEC-1..9, OQ-1..8), actors-processes.yaml (BP-PrijatieRezervacie), components.yaml, service-realization.yaml, data-objects.yaml, interactions.yaml (INT-007), business-rules.yaml (BR-001..018), quality-requirements.yaml (QR-001..008), lifecycles.yaml, glossary.md, technology-context.yaml, deployment.yaml, contract-design-profile.yaml, architecture-context.yaml, traceability.yaml, ADR-002..006 (zoznam), gap-analysis.md, reuse-catalog.yaml.

Obrázky B-01 (status approved, reviewed_by Adriana), otvorené v tomto behu a čítané iba to, čo zobrazujú:
- **AU** (Application Usage): „Vyhľadávanie rezervácií“ obsluhuje „Správa pobytu hosta“ a je spojená s „Recepčné rozhranie“.
- **AST** (Application Structure): „Recepcia a rezervácie“ má prístup (prerušovaná čiara) k „Profil hosťa“ aj „Záznam rezervácie“; „Recepčné rozhranie“ je zložené v „Aktuálny stav izieb“ a „Externé služby“ a obsluhuje „Hotelová aplikácia“.
- **IS** (Information Structure): „Záznam rezervácie“ agreguje „Profil hosťa“; Záznam je spojený s hotel.db, Profil hosťa s guests.db.
- **SR** (Service Realization): „Vyhľadávanie rezervácií“ obsluhuje „Prijatie rezervácie“; Recepčný je priradený k „Prijatie rezervácie“.

Neotvorené (UNKNOWN, spoliehala som sa na textový záznam v architecture-context.yaml): REQ, SC, BPC01, MOT, TECH, TU, ORG, ACO, BPC02–04. Model .qea nie je dostupný; neoverila som celý model.
Neoverené: Requirement má `status: draft`, DEC-2 a DEC-7 sú označené „návrh, potvrdiť“, `reviewed_by` chýba.

## 4. Chýbajúce informácie alebo rozpory

### 4.1 Kontrola povinného kontextu (AGENTS kap. 4)
| Položka | Výsledok |
|---|---|
| Goal, Requirement | G-ZrychleneVyhladavacieProcesy, R-KomplexneVyhladavacieMoznosti – nájdené (MOT/REQ záznamy v architecture-context) |
| Actor | ACT-Recepcny – nájdený |
| Business Process, Business Service | BP-PrijatieRezervacie, BS-SpravaRezervacii – nájdené (SR potvrdené obrázkom) |
| Application Usage | AS-VyhladavanieRezervacii – AI-RecepcneRozhranie – potvrdené obrázkom AU |
| Application Service + komponent, Service Realization | AS-VyhladavanieRezervacii ← AC-RecepciaARezervacie (SC záznam; SC obrázok neotvorený) |
| Allowed dependencies, Cooperation | AC-RecepciaARezervacie – bez závislosti na AC-UdrzbaAServis pre toto vyhľadávanie (DEC-3); ACO neotvorený |
| Data Objects, ownership | DO-ZaznamRezervacie (owner AC-RecepciaARezervacie), **DO-ProfilHosta (owner null)** |
| Rules, scenarios | pre tento Requirement **chýbajú** (BR, SC, stories) – tento draft |
| Quality / security / privacy / audit | QR-001, QR-002 sa týkajú ticketov; pre vyhľadávanie **chýbajú** reliability, security, privacy aj audit QR |
| ADR | žiadny ADR pre INT-007; ADR-002 platí pre INT-001 |
| Technológia / deployment | ako ADR-004; deployment.yaml je `not applicable` a Requirement menovite neuvádza (potvrdenie človekom) |

### 4.2 Rozpory a poznámky
- **P1**: data-objects.yaml, DO-ZaznamRezervacie.model_notes uvádza vyhľadávanie „podľa idRezervacie, izby, obdobia a stavu“; DEC-1 pridáva meno hosťa. Nejde o rozpor správania (meno cez `host`), ale text je neúplný. Návrh opravy textu je na človeku.
- **P2**: DO-ZaznamRezervacie.host má poznámku „v kalendári sa nezobrazuje (DEC-4)“; vyhľadávanie meno zobrazuje (DEC-1). BR-013 a QR-008 sú scoped na kalendár (DEC-9), takže rozpor nevzniká, ak zostane rozsah „kalendár a detail“ explicitný.
- **P3**: BP-PrijatieRezervacie je v modeli spustený BE-ZiadostORezervaciu a hlavný obsah (vytvorenie rezervácie) je mimo rozsahu; vyhľadávanie je jediný zapísaný krok. Potvrdenie, že proces je správny hlavný proces, je na človeku (DEC-6, ďalšia väzba: AU obsluhuje BP-SpravaPobytuHosta).
- **P4**: DO-ProfilHosta je spojený s ART-GuestsDb, DO-ZaznamRezervacie s ART-HotelDb; ADR-004 určuje in-memory úložisko, takže rozdiel databáz sa v tomto zadaní neuplatní (technológia: not applicable, potvrdiť).
- **P5**: Požiadavka `priority: must` nie je v modeli (OQ-8).

### 4.3 Blokujúce a neblokujúce
Blokujú contract (DESIGN_CONTRACT): D-1 až D-7 v kap. 9. Neblokujú draft stories, scenárov ani glossary: nezávislé časti (id rezervácie, izba, stav, oprávnenia, nedostupnosť, iba čítanie).

## 5. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-KomplexneVyhladavacieMoznosti"
  specification_baseline: "0.6.0"
  reason: "Doplniť stories, scenarios, rules, QR a traceability pred DESIGN_CONTRACT"
  affected:
    goals: ["G-ZrychleneVyhladavacieProcesy"]
    actors_roles: ["ACT-Recepcny"]
    business_processes: ["BP-PrijatieRezervacie"]
    business_services: ["BS-SpravaRezervacii"]
    application_services: ["AS-VyhladavanieRezervacii"]
    application_components: ["AC-RecepciaARezervacie", "AI-RecepcneRozhranie", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["INT-007 (draft, bez contractu)"]
    data_objects: ["DO-ZaznamRezervacie", "DO-ProfilHosta"]
    technology_elements: []   # ako ADR-004; not applicable na potvrdenie
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-004", "ADR-DRAFT-007 (iba ak D-6 zmení komunikačný štýl)"]
    scenarios: []
    tests: []
  open_questions: ["D-1", "D-2", "D-3", "D-4", "D-5", "D-6", "D-7"]
```

## 6. Navrhovaný výstup (všetko proposed)

### 6.1 User stories
```
US-DRAFT-011 – Vyhľadanie rezervácie podľa kritérií
Ako recepčný chcem vyhľadať rezerváciu podľa kombinácie kritérií (idRezervacie, izba, obdobie, stav rezervácie, meno hosťa),
aby som ju rýchlo identifikoval.
Väzby: R-KomplexneVyhladavacieMoznosti; G-ZrychleneVyhladavacieProcesy; ACT-Recepcny; BP-PrijatieRezervacie; BS-SpravaRezervacii;
AS-VyhladavanieRezervacii; AC-RecepciaARezervacie; INT-007; DO-ZaznamRezervacie; DO-ProfilHosta;
BR-DRAFT-019, BR-DRAFT-020, BR-DRAFT-021; QR-DRAFT-009..011
```
```
US-DRAFT-012 – Zobrazenie nájdených rezervácií
Ako recepčný chcem vidieť nájdené rezervácie (idRezervacie, izba, od, do, stav, meno hosťa),
aby som vedel, ktorá rezervácia je tá hľadaná.
Väzby: R-KomplexneVyhladavacieMoznosti; ACT-Recepcny; INT-007; DO-ZaznamRezervacie; DO-ProfilHosta; BR-DRAFT-020, BR-DRAFT-022; QR-DRAFT-011
```

### 6.2 Gherkin scenarios (draft; owner potvrdzuje význam)
Tag `@depends:D-n` označuje scenár závislý od otvorenej otázky; jeho výsledok je len návrh a pre contract sa nepoužije, kým sa otázka neuzavrie.

```gherkin
Feature: Vyhľadanie rezervácie (US-DRAFT-011)

  @SC-DRAFT-V-01 @BR-DRAFT-019
  Scenario: Vyhľadanie podľa identifikátora rezervácie
    Given existuje rezervácia R-100 pre izbu 101
    And existuje rezervácia R-200 pre izbu 102
    When recepčný vyhľadá rezerváciu s identifikátorom R-100
    Then recepčný vidí rezerváciu R-100
    And recepčný nevidí rezerváciu R-200

  @SC-DRAFT-V-02 @BR-DRAFT-019
  Scenario: Vyhľadanie podľa izby
    Given izba 101 má rezervácie R-100 a R-101
    And izba 102 má rezerváciu R-200
    When recepčný vyhľadá rezervácie izby 101
    Then recepčný vidí rezervácie R-100 a R-101
    And recepčný nevidí rezerváciu R-200

  @SC-DRAFT-V-03 @BR-DRAFT-019
  Scenario: Vyhľadanie podľa stavu rezervácie
    Given rezervácia R-100 je v stave "Rezervovana"
    And rezervácia R-200 je v stave "Ubytovana"
    When recepčný vyhľadá rezervácie v stave "Ubytovana"
    Then recepčný vidí rezerváciu R-200
    And recepčný nevidí rezerváciu R-100

  @SC-DRAFT-V-04 @BR-DRAFT-019 @depends:D-4
  Scenario: Vyhľadanie podľa obdobia
    Given rezervácia R-100 trvá od 10. do 12.
    And rezervácia R-300 trvá od 20. do 22.
    When recepčný vyhľadá rezervácie pre obdobie 9. až 13.
    Then recepčný vidí rezerváciu R-100
    And recepčný nevidí rezerváciu R-300

  @SC-DRAFT-V-05 @BR-DRAFT-019 @depends:D-3
  Scenario: Vyhľadanie podľa mena hosťa
    Given rezervácia R-100 patrí hosťovi "Ján Novák"
    And rezervácia R-200 patrí hosťovi "Eva Kováčová"
    When recepčný vyhľadá rezervácie hosťa "Ján Novák"
    Then recepčný vidí rezerváciu R-100
    And recepčný nevidí rezerváciu R-200

  @SC-DRAFT-V-06 @BR-DRAFT-019 @depends:D-1
  Scenario: Kombinácia kritérií platí súčasne
    Given izba 101 má rezerváciu R-100 v stave "Rezervovana"
    And izba 101 má rezerváciu R-101 v stave "Ubytovana"
    And izba 102 má rezerváciu R-200 v stave "Rezervovana"
    When recepčný vyhľadá rezervácie izby 101 v stave "Rezervovana"
    Then recepčný vidí rezerváciu R-100
    And recepčný nevidí rezervácie R-101 a R-200

  @SC-DRAFT-V-07 @BR-DRAFT-019
  Scenario: Žiadna rezervácia nezodpovedá kritériám
    Given neexistuje rezervácia s identifikátorom R-999
    When recepčný vyhľadá rezerváciu s identifikátorom R-999
    Then recepčný vidí prázdny výsledok
    And recepčný nie je informovaný o chybe

  @SC-DRAFT-V-08 @BR-DRAFT-023 @depends:D-4
  Scenario: Vyhľadanie bez kritérií
    Given recepčný je prihlásený
    When recepčný spustí vyhľadávanie bez zadaného kritéria
    Then výsledok vyhľadávania je podľa rozhodnutia D-4

  @SC-DRAFT-V-09 @BR-DRAFT-023
  Scenario: Obdobie s začiatkom po konci sa zamietne
    Given recepčný je prihlásený
    When recepčný vyhľadá rezervácie pre obdobie od 14. do 10.
    Then vyhľadávanie sa nevykoná
    And recepčný je informovaný o neplatnom období

  @SC-DRAFT-V-10 @BR-DRAFT-020 @depends:D-2
  Scenario: Vyhľadanie nemení rezerváciu
    Given rezervácia R-100 je v stave "Rezervovana"
    When recepčný vyhľadá rezerváciu R-100
    Then rezervácia R-100 zostane v stave "Rezervovana"
    And údaje rezervácie ani hosťa sa nezmenia

  @SC-DRAFT-V-11 @BR-DRAFT-021 @depends:D-5
  Scenario: Odhlásená rezervácia vo výsledku
    Given rezervácia R-400 je v stave "Odhlasena"
    When recepčný vyhľadá rezervácie izby tejto rezervácie
    Then výsledok obsahuje alebo neobsahuje rezerváciu R-400 podľa rozhodnutia D-5

  @SC-DRAFT-V-12 @BR-DRAFT-024 @depends:D-5
  Scenario: Veľký počet nájdených rezervácií
    Given zodpovedá viac rezervácií, než dovoľuje limit výsledku
    When recepčný vyhľadá tieto rezervácie
    Then výsledok je obmedzený, zoradený alebo stránkovaný podľa rozhodnutia D-5
```
```gherkin
Feature: Zobrazenie nájdených rezervácií (US-DRAFT-012)

  @SC-DRAFT-V-13 @BR-DRAFT-022 @depends:D-2
  Scenario: Výsledok obsahuje určené údaje rezervácie
    Given rezervácia R-100 pre izbu 101 trvá od 10. do 12. a je v stave "Rezervovana"
    And rezervácia R-100 patrí hosťovi "Ján Novák"
    When recepčný vyhľadá rezerváciu R-100
    Then recepčný vidí identifikátor, izbu, dni od a do, stav rezervácie a meno hosťa

  @SC-DRAFT-V-14 @BR-DRAFT-022 @QR-DRAFT-011 @depends:D-2
  Scenario: Výsledok neobsahuje ďalšie údaje hosťa
    Given rezervácia R-100 patrí hosťovi s ďalšími osobnými údajmi
    When recepčný vyhľadá rezerváciu R-100
    Then recepčný vidí meno hosťa
    And recepčný nevidí iné údaje hosťa
```
```gherkin
Feature: Oprávnenia a dostupnosť vyhľadávania (US-DRAFT-011)

  @SC-DRAFT-V-15 @QR-DRAFT-010
  Scenario: Pracovník údržby nemôže vyhľadávať rezervácie
    Given používateľ je prihlásený s rolou pracovník údržby
    When sa pokúsi vyhľadať rezerváciu
    Then vyhľadávanie sa nevykoná
    And používateľ je informovaný o chýbajúcom oprávnení

  @SC-DRAFT-V-16 @QR-DRAFT-010
  Scenario: Neprihlásený používateľ nemôže vyhľadávať rezervácie
    Given používateľ nie je prihlásený do hotelovej aplikácie
    When sa pokúsi vyhľadať rezerváciu
    Then vyhľadávanie sa nevykoná
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-DRAFT-V-17 @QR-DRAFT-009
  Scenario: Nedostupná služba vyhľadávania
    Given služba vyhľadávania rezervácií je dočasne nedostupná
    When recepčný vyhľadá rezerváciu
    Then recepčný vidí chybovú hlášku a môže akciu zopakovať ručne

  @SC-DRAFT-V-18 @QR-DRAFT-009
  Scenario: Nová rezervácia je vo výsledku viditeľná pri najbližšom vyhľadaní
    Given rezervácia R-500 bola práve zaevidovaná
    When recepčný vyhľadá rezerváciu R-500
    Then recepčný vidí rezerváciu R-500

  @SC-DRAFT-V-19 @QR-DRAFT-009
  Scenario: Vyhľadávanie nezávisí od stavu izieb
    Given stav izieb je dočasne nedostupný
    And rezervácia R-100 existuje
    When recepčný vyhľadá rezerváciu R-100
    Then recepčný vidí rezerváciu R-100

  @SC-DRAFT-V-20 @QR-DRAFT-010 @depends:D-1
  Scenario: Audit vyhľadávania podľa mena hosťa
    Given recepčný je prihlásený
    When recepčný vyhľadá rezervácie podľa mena hosťa
    Then záznam o vyhľadávaní je podľa rozhodnutia D-1
```
Poznámka: SC-DRAFT-V-08, V-11, V-12, V-20 neobsahujú overiteľný Then; sú to zástupné scenáre a musia sa dopísať až po rozhodnutí. Do contractu ani testov nepatria.

### 6.3 Návrh rules / invariants (proposed)
```yaml
business_rules_proposed:
  - id: "BR-DRAFT-019"
    title: "Kritériá vyhľadávania rezervácií"
    type: "rule"
    statement: >
      Recepčný môže vyhľadať rezerváciu podľa idRezervacie, izby, obdobia, stavu rezervácie a mena hosťa.
      Zadané kritériá platia súčasne (AND). Vyhľadávanie bez zhody vráti prázdny výsledok.
    source: "R-KomplexneVyhladavacieMoznosti DEC-1, DEC-2 (návrh); prázdny výsledok je NA POTVRDENIE"
    requirements: ["R-KomplexneVyhladavacieMoznosti"]
    scenarios: ["SC-DRAFT-V-01..07"]
  - id: "BR-DRAFT-020"
    title: "Vyhľadávanie je iba čítanie"
    type: "invariant"
    statement: "Vyhľadávanie nemení DO-ZaznamRezervacie ani DO-ProfilHosta a nepoužíva DO-StavIzby."
    source: "DEC-3"
    scenarios: ["SC-DRAFT-V-10", "SC-DRAFT-V-19"]
  - id: "BR-DRAFT-021"
    title: "Zahrnutie rezervácií podľa stavu"
    type: "rule"
    statement: "OTVORENÉ (D-5): či sa vo výsledku zobrazujú aj rezervácie v stave Odhlasena."
    scenarios: ["SC-DRAFT-V-11"]
  - id: "BR-DRAFT-022"
    title: "Obsah výsledku vyhľadávania"
    type: "rule"
    statement: >
      Výsledok obsahuje idRezervacie, izbu, od, do, stav rezervácie a meno hosťa. Ďalšie údaje hosťa sa nezobrazujú.
    source: "DEC-1"
    scenarios: ["SC-DRAFT-V-13", "SC-DRAFT-V-14"]
  - id: "BR-DRAFT-023"
    title: "Platnosť kritérií"
    type: "rule"
    statement: "OTVORENÉ (D-4): obdobie musí mať od <= do (návrh podľa BR-017); povinnosť zadať aspoň jedno kritérium."
    scenarios: ["SC-DRAFT-V-08", "SC-DRAFT-V-09"]
  - id: "BR-DRAFT-024"
    title: "Limit, zoradenie a stránkovanie výsledku"
    type: "rule"
    statement: "OTVORENÉ (D-5): nie je určené."
    scenarios: ["SC-DRAFT-V-12"]
```
Zhoda mena hosťa (D-3) a prekrytie obdobia (D-4) sa do BR-DRAFT-019 doplnia až po rozhodnutí.

### 6.4 Lifecycle
Nepotrebný: vyhľadávanie nemení stav; platí LC-DO-ZaznamRezervacie bez zmeny.

### 6.5 Návrh quality requirements (proposed)
```yaml
quality_requirements_proposed:
  - id: "QR-DRAFT-009"
    category: "reliability"
    statement: >
      Vyhľadávanie rezervácií je iba čítanie a vráti stav pri najbližšom čítaní. Ak je AS-VyhladavanieRezervacii dočasne
      nedostupná, rozhranie zobrazí chybu a actor akciu zopakuje manuálne; bez automatického retry, push a idempotency key (DEC-7, QR-001).
    scenarios: ["SC-DRAFT-V-17", "SC-DRAFT-V-18", "SC-DRAFT-V-19"]
    owner: "NA POTVRDENIE človekom (návrh AC-RecepciaARezervacie)"
  - id: "QR-DRAFT-010"
    category: "security"
    statement: >
      Vyhľadávanie vykonáva iba autentifikovaný používateľ AC-HotelovaAplikacia s rolou ACT-Recepcny; iná rola je zamietnutá
      (contract-design-profile.yaml: X-Role, chýbajúca rola 401, rola bez oprávnenia 403).
    scenarios: ["SC-DRAFT-V-15", "SC-DRAFT-V-16", "SC-DRAFT-V-20"]
  - id: "QR-DRAFT-011"
    category: "privacy"
    statement: "OTVORENÉ (D-1): ochrana a audit mena hosťa (DO-ProfilHosta je sensitive_data). Navrhnuté je iba zobraziť meno a nič ďalšie (DEC-1)."
    scenarios: ["SC-DRAFT-V-14", "SC-DRAFT-V-20"]
```

### 6.6 Návrh glossary
Pojmy **Vyhľadávanie rezervácií**, **Kritérium vyhľadávania** a **Profil hosťa** sú už v glossary.md. Chýba pojem **Výsledok vyhľadávania** (zoznam nájdených rezervácií s údajmi z BR-DRAFT-022); návrh doplniť po D-5. Zjednotiť „meno hosťa“ ako samostatný pojem až po D-2.

### 6.7 Draft ADR
Žiadny samostatný ADR nie je nutný, ak D-6 potvrdí DEC-7 (rovnaký štýl ako ADR-002 a ADR-004). Ak sa zvolí event alebo iný štýl, pripravím ADR-DRAFT-007 (Proposed) s dôvodom integračného spôsobu. ADR o privacy mena hosťa závisí od D-1.

### 6.8 Návrh traceability
- G-ZrychleneVyhladavacieProcesy → R-KomplexneVyhladavacieMoznosti ← AS-VyhladavanieRezervacii (REQ záznam) ← AC-RecepciaARezervacie (SC záznam).
- R-… → BP-PrijatieRezervacie → BS-SpravaRezervacii; ACT-Recepcny → BP-PrijatieRezervacie (SR obrázok).
- AS-VyhladavanieRezervacii – AI-RecepcneRozhranie (AU obrázok); INT-007 → AS-VyhladavanieRezervacii; INT-007 → ADR-002 (štýl), ADR-004 (technológia).
- INT-007 → DO-ZaznamRezervacie, DO-ProfilHosta.
- R-… → US-DRAFT-011..012, BR-DRAFT-019..024, QR-DRAFT-009..011, SC-DRAFT-V-01..20.
- BR-019 → V-01..07; BR-020 → V-10, 19; BR-021 → V-11; BR-022 → V-13, 14; BR-023 → V-08, 09; BR-024 → V-12; QR-009 → V-17..19; QR-010 → V-15, 16, 20; QR-011 → V-14, 20.
- traceability.yaml zatiaľ neobsahuje záznam pre tento Requirement (grep bez nálezu): návrh doplnenia.

## 7. Validation results
- PASS: všetky použité ID existujú v requirements.yaml, components.yaml, service-realization.yaml, data-objects.yaml, interactions.yaml, actors-processes.yaml a architecture-context.yaml.
- PASS (obrázky AU, AST, IS, SR): väzby z DEC-1, DEC-5, DEC-6 sú v obrázkoch zobrazené.
- PASS: vyhľadávanie je mimo závislosti na AC-UdrzbaAServis (components.yaml `allowed_dependencies` ju nepoužíva pre toto).
- UNKNOWN: schválenie Requirementu a DEC-1..9 (status draft); REQ, SC, BPC01, ACO, TECH, TU obrázky neotvorené; existencia DEC-2/DEC-7 potvrdenia.
- FAIL (otvorené): DO-ProfilHosta nemá owner_component; chýba rozhodnutie o privacy a audite mena hosťa; INT-007 aj Requirement sú `draft`.
- Not applicable (na potvrdenie človekom): deployable Artifact, nová technológia, GAP Analysis, reuse (gap-analysis.md: NOT YET PERFORMED; neblokuje, Requirement je odôvodnený modelom).
- Synax/schema: tento draft neobsahuje súbory na validáciu schémy.

## 8. Traceability summary
G-ZrychleneVyhladavacieProcesy → R-KomplexneVyhladavacieMoznosti ← AS-VyhladavanieRezervacii ← AC-RecepciaARezervacie; BP-PrijatieRezervacie (SR) → BS-SpravaRezervacii; INT-007 → DO-ZaznamRezervacie, DO-ProfilHosta. Vetva Requirement → Rule → Scenario existuje iba ako návrh; contract, test a code neexistujú.

## 9. DECISION REQUIRED

**D-1 – Privacy a audit mena hosťa (OQ-1)**
Kontext: R-KomplexneVyhladavacieMoznosti, 0.6.0, DO-ProfilHosta (sensitive_data), INT-007.
Čo specification neurčuje: či a ako sa zaznamenáva, kto a podľa čoho vyhľadával meno hosťa, a aké ďalšie pravidlá ochrany platia.
A. Bez auditu; meno sa zobrazí iba oprávnenému recepčnému. Dôsledok: jednoduché, žiadny nový Data Object.
B. Audit vyhľadávaní (actor, čas, použité kritériá). Dôsledok: nové pravidlo a pravdepodobne nový Data Object a vlastník.
Odporúčanie AI: bez odporúčania, ide o privacy rozhodnutie.
Otázka: Zaznamenáva sa vyhľadávanie podľa mena hosťa, a ak áno, čo presne?
Kam zapísať: Requirement, Rule, QR-DRAFT-011.

**D-2 – DO-ProfilHosta: polia a vlastník (OQ-2)**
Kontext: DO-ProfilHosta (owner null), AST: AC-RecepciaARezervacie k nemu pristupuje, IS: spojený s guests.db.
Čo specification neurčuje: vlastníka a definíciu polí okrem mena.
A. Vlastník AC-RecepciaARezervacie (iba prístup podľa AST, nie vlastníctvo). B. Samostatný vlastník alebo komponent mimo vyhľadávania. Dôsledok: určuje, odkiaľ sa meno číta.
Odporúčanie AI: bez odporúčania, model vlastníka neurčuje.
Otázka: Kto vlastní DO-ProfilHosta a stačí pole „meno“ pre toto vyhľadávanie?
Kam zapísať: Requirement (nový DEC), data-objects.yaml, components.yaml.

**D-3 – Zhoda mena hosťa (OQ-3)**
A. Presná zhoda. B. Čiastočná zhoda bez ohľadu na veľkosť písmen a diakritiku. Dôsledok: A je jednoduchšia, B je pre rýchlu identifikáciu praktickejšia, ale mení správanie.
Odporúčanie AI: bez odporúčania.
Otázka: Aká zhoda mena hosťa platí?
Kam zapísať: Rule BR-DRAFT-019.

**D-4 – Povinné kritériá a obdobie (OQ-4, OQ-5)**
Čo specification neurčuje: či musí byť zadané aspoň jedno kritérium; či obdobie znamená prekrytie, alebo presnú zhodu od a do; či platí od <= do.
A. Aspoň jedno kritérium je povinné (bez kritérií chyba); obdobie = prekrytie; od <= do (ako BR-017). B. Bez kritérií vráti všetky rezervácie; obdobie = presná zhoda.
Odporúčanie AI: A je konzistentné s BR-017, no ide o návrh.
Otázka: Platí pre D-4 možnosť A?
Kam zapísať: Rule BR-DRAFT-023.

**D-5 – Odhlásené rezervácie a veľkosť výsledku (OQ-6, OQ-7)**
Čo specification neurčuje: či sa vyhľadávajú aj rezervácie v stave Odhlasena; limit, stránkovanie a zoradenie.
A. Zahrnúť všetky stavy, bez limitu a stránkovania, bez zoradenia. B. Zahrnúť všetky stavy, s limitom a zoradením. C. Bez Odhlasena. Dôsledok: určuje scenáre V-11, V-12 a contract odpovede.
Odporúčanie AI: bez odporúčania.
Otázka: Ktorá možnosť platí a aký je limit (ak B)?
Kam zapísať: Rule BR-DRAFT-021 a BR-DRAFT-024.

**D-6 – Potvrdenie DEC-2 a DEC-7**
Čo specification neurčuje: DEC-2 (AND) a DEC-7 (synchronous HTTP REST, bez push a brokera) sú iba návrhy; API verzus event nie je rozhodnuté.
A. Potvrdiť obe. B. Zmeniť (vyžaduje ADR-DRAFT-007).
Odporúčanie AI: A, zhoduje sa s ADR-002/004 a contract-design-profile.yaml.
Otázka: Potvrdzujete DEC-2 a DEC-7?
Kam zapísať: Requirement, ADR podľa výsledku.

**D-7 – Status, priorita a hlavný proces (OQ-8, P3)**
Čo specification neurčuje: schválenie Requirementu (status draft), priorita must a to, že BP-PrijatieRezervacie je správny hlavný proces.
Otázka: Schvaľujete Requirement, prioritu must a viazanie na BP-PrijatieRezervacie?
Kam zapísať: Requirement.

## 10. ADR a ďalšie kroky
- Žiadny ADR nenastavujem; stav všetkých rozhodnutí určuje človek.
- Po D-1..D-7: doplniť scenáre V-08, V-11, V-12, V-20, potom DESIGN_CONTRACT (proposed contract pre INT-007).
- Návrh zmeny manifestu: žiadny.
- Návrh opráv textu na zváženie človekom: P1 (data-objects.yaml model_notes), záznam v traceability.yaml.

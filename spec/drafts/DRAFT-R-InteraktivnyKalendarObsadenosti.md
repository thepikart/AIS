> ZAPRACOVANÉ: stories (US-007..010), scenáre (SC-036..SC-069), rules (BR-012..018), QR-006..008, LC-DO-ZaznamRezervacie, ADR-006, DEC-17 a traceability sú v spec. Nepoužíva sa ako vstup.

> NAHRADENÉ: v2 (`DRAFT-R-InteraktivnyKalendarObsadenosti-v2.md`) po zápise DEC-12..16 do requirements.yaml. Nepoužíva sa ako vstup.

# DRAFT – R-InteraktivnyKalendarObsadenosti

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.5.0, architektonický baseline B-01.
Autor: AI. Zapracovanie do autoritatívnych súborov a manifestu vykoná človek. Draft nemení žiadny schválený vstup.

## 1. Pochopenie úlohy
Skontrolovať, čo pre R-InteraktivnyKalendarObsadenosti po DEC-1..DEC-11 stále chýba, a pripraviť iba draft chýbajúcich textových specifications (stories, scenarios, rules, lifecycle, quality requirements, traceability, glossary) a otázky. Žiadny contract ani code.

## 2. Režim a specification baseline
PREPARE_SPEC, spec 0.5.0 (manifest `status: approved`), B-01. Pracovný strom má neuložené zmeny (git: `M` na requirements, components, data-objects, interactions, service-realization, actors-processes, glossary, technology-context). Zápis `approved` som preberala bez overenia schválenia.

## 3. Použité autoritatívne vstupy a ich stav
Prečítané: manifest.yaml, requirements.yaml (DEC-1..11), actors-processes.yaml (BP-CheckIn, BP-CheckOut), service-realization.yaml, components.yaml, interactions.yaml (INT-005, INT-006), data-objects.yaml (DO-ZaznamRezervacie), business-rules.yaml (BR-001..011), quality-requirements.yaml (QR-001..005), lifecycles.yaml, glossary.md, technology-context.yaml, deployment.yaml, contract-design-profile.yaml, ADR-003, ADR-005, stav-izby.openapi.yaml, traceability.yaml, architecture-context.yaml, gap-analysis.md, implementation-context.yaml, reuse-catalog.yaml, US-004 + feature (ako vzor).

**Obrázky otvorené v tomto behu (B-01, `approved`, reviewed_by Adriana):** SR, AU, AST, REQ, BPC01, IS, ACO.
**Neotvorené – UNKNOWN:** MOT, SC, BPC02/03/04, TECH, TU, ORG. Tvrdenia z nich preberám len z architecture-context.yaml (neoverené v tomto behu).
Neoverené: schválenie DEC-1..11 a nových prvkov BP-CheckIn/BP-CheckOut/INT-005/INT-006/DO-ZaznamRezervacie/AC-RecepciaARezervacie – majú `status: approved`, ale požiadavka a väčšina DEC nemá `reviewed_by`.

### Overenie voči obrázkom
| # | Tvrdenie | Obrázok | Výsledok |
|---|---|---|---|
| P1 | Správa rezervácií a check-in → Serving → Check-in aj Check-out | SR | PASS |
| P2 | Recepčný → Assignment → Prijatie rezervácie, Check-in, Check-out | SR | PASS |
| P3 | Real-time stav izieb a Správa rezervácií a check-in realizujú Requirement Interaktívny kalendár obsadenosti | REQ | PASS |
| P4 | Check-in a Check-out nerealizujú Business Service súvisiacu s týmto Requirementom (`business_service: null`) | SR | PASS |
| P5 | Real-time stav izieb **neobsluhuje** Check-in ani Check-out; obsluhuje iba Aktualizáciu stavu izby | SR | rozdiel voči `served_by_application_services` v BP-CheckIn/BP-CheckOut (už zaznamenané v model_notes; vyplýva z DEC-3, DEC-5) |
| P6 | Správa rezervácií a check-in je v AU pripojená na Recepčné rozhranie; obsluhuje Správu pobytu hosťa a Aktualizáciu stavu izby, nie Check-in/Check-out | AU | PASS (podklad DEC-7) |
| P7 | Recepcia a rezervácie → Access → Záznam rezervácie, Profil hosťa; Aktuálny stav izieb agreguje Recepciu, Údržbu a Manažment | AST | PASS |
| P8 | Záznam rezervácie je spojený s hotel.db; agreguje Profil hosťa | IS | PASS |
| P9 | Check-in má Access na Rezerváciu, Stav izby a Hlásenie pobytu; Check-out na Stav izby a Hlásenie pobytu | BPC01 | PASS (viď G7) |
| P10 | Recepcia a rezervácie a Údržba a servis sú v ACO obe v „Hotelové služby“; **medzi nimi nie je zobrazená žiadna väzba** | ACO | väzba AC-RecepciaARezervacie → AC-UdrzbaAServis (DEC-5) nie je v modeli; vychádza iba z rozhodnutia človeka |

## 4. Chýbajúce informácie alebo rozpory
Blokujúce pre závislé časti sú označené ▶.

| # | Nález | Blokuje |
|---|---|---|
| G1 | `acceptance_scenarios: []`; neexistujú stories, scenarios, rules ani QR pre kalendár. Číslovanie pokračuje po SC-035, US-006, BR-011, QR-005. | nič – drafty nižšie |
| G2 | LC pre DO-ZaznamRezervacie je iba vložený do data-objects.yaml, nie v lifecycles.yaml; chýbajú guard rules. | nič – draft v 6.4 |
| G3 ▶ | Nová závislosť AC-RecepciaARezervacie → AC-UdrzbaAServis (DEC-5) nie je v ACO/AST (P10), ADR-005 (Accepted) uvádza „žiadna nová závislosť medzi komponentmi“ a „ak by stav izby mali meniť aj check-in…, treba nové rozhodnutie“. Podľa AGENTS §13 je potrebný draft ADR. | contract INT-006, implementácia |
| G4 ▶ | INT-006 je „vnútorné volanie“; nie je určené, či používa approved contract stav-izby 0.1.0 (a ako sa preukazuje rola volajúceho komponentu voči X-Role, kde `zobrazitStavyIzieb`/`zobrazitStavIzby` povoľujú ACT-Recepcny aj ACT-PracovnikUdrzby) alebo samostatné rozhranie. | contract INT-006 |
| G5 ▶ | Kombinácie príznakov: DEC-3 dovoľuje, že v jeden deň existuje viac rezervácií (aj Rezervovana, aj Ubytovana – prípad overbooking, ASM-Overbooking) a že izba je zároveň blokovaná. Zobrazenie kombinácie a priorita nie sú určené. | scenáre kombinácií, contract |
| G6 ▶ | Rozsah „detail izby a dňa“ nie je určený (DEC-4: izba, deň, príznak; bez DO-ProfilHosta). Nie je jasné, či detail obsahuje idRezervacie, od, do, stav rezervácie, a ako recepčný bez údajov hosťa identifikuje rezerváciu pre check-in. | contract, scenáre detailu |
| G7 ▶ | BP-CheckIn a BP-CheckOut majú `accesses_business_objects: BO-HlasenieSpobytu` (BPC01 ukazuje Access; BP-CheckIn aj Realization BS-SynchronizaciaSExternymiSystemami), ale žiadny DEC, DO ani správanie. Nie je určené, či check-in/out Hlásenie pobytu vytvára alebo synchronizuje. | scenáre check-in/out, contract |
| G8 ▶ | Obdobie kalendára: najväčší rozsah, správanie pri `od` > `do`, pri prázdnom období, a či sa zobrazujú dni v minulosti. | scenáre výberu obdobia, contract |
| G9 ▶ | Ktoré izby kalendár zobrazuje? Existencia izby sa neoveruje (ADR-003), DO-StavIzby zoznam obsahuje iba izby so záznamom (BR-009); zoznam všetkých izieb hotela v spec neexistuje. | scenáre zobrazenia izieb, contract |
| G10 ▶ | Check-in/out vs. dátum: DEC-10 neobmedzuje dátum zápisu voči `od`/`do` (skorý/neskorý check-in, check-out po `do`); rezervácia, ktorej `do` už uplynulo a ostala Rezervovana (neprišiel), nie je definovaná. | scenáre, lifecycle guard |
| G11 ▶ | Súbeh: dvaja recepční zapíšu check-in tej istej rezervácie, alebo stav izby sa zmení na VUdrzbe počas check-inu. DEC-10 pokrýva iba opakovaný zápis, nie súbeh. | negatívny scenár súbehu, BR |
| G12 ▶ | Nedostupnosť AC-UdrzbaAServis pri check-ine: DEC-7 hovorí „zobrazí sa chyba“; nie je určené, či sa check-in v tom prípade zamietne (nemožno overiť VUdrzbe), alebo či sa kalendár zobrazí bez príznaku blokovaná. | scenár nedostupnosti, contract |
| G13 | QR-001 a QR-002 sú formulované pre tickety, QR-004 pre stav izby (rola Recepcny aj Údržba). Pre INT-005 (iba ACT-Recepcny, DEC-2) chýba QR. DEC-7 ich odkazuje, ale ich rozsah nerozširuje. | QR draft v 6.5 |
| G14 | Súkromie: DO-ZaznamRezervacie je `sensitive_data: true`; DEC-4 hosťa v kalendári nezobrazuje, ale chýba pravidlo/QR, ktoré to vynucuje. | QR/BR draft |
| G15 | Audit: DEC-11 určuje rolu a čas poslednej zmeny pobytu, bez histórie. Chýba pravidlo (obdoba BR-010) a či sa audit vzťahuje aj na zamietnuté pokusy (nepredpokladám). | BR draft |
| G16 | Business Service pre kalendár nie je určená (DEC-6, P4) – na vedomie, neblokuje. | – |
| G17 | `deployment.yaml` zdôvodnenie not applicable menuje R-AutomatickaAktualizaciaStavuIzby a ADR-005, nie tento Requirement (DEC-8 to uvádza). implementation-context.yaml neobsahuje Work Package pre tento Requirement. GAP Analysis nevykonaná (neblokuje, Requirement je odôvodnený schváleným Goalom G-PrehladBlokovanychAObsadenychIzieb). reuse-catalog bez položky. | potvrdenie človekom |
| G18 | Vznik rezervácií je mimo rozsahu (DEC-9); spec nemá Requirement ani realizáciu pre BP-PrijatieRezervacie. Testy budú potrebovať predpripravené rezervácie – na vedomie pre IMPLEMENT_CHANGE. | – |

## 5. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-InteraktivnyKalendarObsadenosti"
  specification_baseline: "0.5.0"
  reason: "Doplniť chýbajúce stories, scenarios, rules, lifecycle, QR a traceability po DEC-1..11 pred DESIGN_CONTRACT"
  affected:
    goals: ["G-PrehladBlokovanychAObsadenychIzieb"]
    actors_roles: ["ACT-Recepcny"]
    business_processes: ["BP-CheckIn", "BP-CheckOut"]
    business_services: []          # P4, DEC-6
    application_services: ["AS-SpravaRezervaciiACheckIn", "AS-RealTimeStavIzieb"]
    application_components: ["AC-RecepciaARezervacie", "AC-UdrzbaAServis", "AC-HotelovaAplikacia", "AI-RecepcneRozhranie"]
    interfaces_contracts: ["INT-005", "INT-006"]   # approved contract neexistuje; stav-izby 0.1.0 je potenciálne využiteľný (G4)
    data_objects: ["DO-ZaznamRezervacie", "DO-StavIzby"]   # DO-ProfilHosta sa nezobrazuje (DEC-4)
    technology_elements: []        # DEC-8: ako ADR-004; deployable Artifact not applicable (potvrdiť, G17)
    work_packages_deliverables: [] # G17
    decisions: ["ADR-003", "ADR-004", "ADR-005", "ADR-DRAFT-006 (nový, Proposed)"]
    scenarios: []                  # návrhy v 6.2
    tests: []
  open_questions: ["DEC-12", "DEC-13", "DEC-14", "DEC-15", "DEC-16"]
```

## 6. Navrhovaný výstup (všetko proposed; ID s „DRAFT“ sú návrhy nových ID, nie existujúce elementy)

### 6.1 User stories
```
US-DRAFT-007 – Zobrazenie kalendára obsadenosti
Ako recepčný
chcem pre zvolené obdobie vidieť, ktoré izby sú rezervované, obsadené a blokované
aby som predišiel overbookingu a vedel, ktorú izbu môžem ponúknuť.
Väzby: R-InteraktivnyKalendarObsadenosti; G-PrehladBlokovanychAObsadenychIzieb; ACT-Recepcny;
AS-SpravaRezervaciiACheckIn; AS-RealTimeStavIzieb; INT-005; INT-006; DO-ZaznamRezervacie; DO-StavIzby;
BR-DRAFT-012, BR-DRAFT-013; QR-DRAFT-006, QR-DRAFT-007, QR-DRAFT-008
```
```
US-DRAFT-008 – Detail izby a dňa
Ako recepčný
chcem pre vybranú izbu a deň zobraziť detail
aby som vedel, ktorá rezervácia sa dňa týka.
Väzby: R-InteraktivnyKalendarObsadenosti; ACT-Recepcny; AS-SpravaRezervaciiACheckIn; INT-005; DO-ZaznamRezervacie; BR-DRAFT-013
Závislosť: obsah detailu je otvorený (DEC-13)
```
```
US-DRAFT-009 – Zápis check-inu
Ako recepčný
chcem v kalendári zapísať check-in hosťa
aby bola rezervácia vedená ako ubytovaná a izba ako obsadená.
Väzby: R-InteraktivnyKalendarObsadenosti; BP-CheckIn; ACT-Recepcny; AS-SpravaRezervaciiACheckIn; AS-RealTimeStavIzieb;
INT-005; INT-006; DO-ZaznamRezervacie; LC-DO-ZaznamRezervacie; BR-DRAFT-014, BR-DRAFT-015, BR-DRAFT-016
```
```
US-DRAFT-010 – Zápis check-outu
Ako recepčný
chcem v kalendári zapísať check-out hosťa
aby izba už nebola vedená ako obsadená.
Väzby: R-InteraktivnyKalendarObsadenosti; BP-CheckOut; ACT-Recepcny; AS-SpravaRezervaciiACheckIn; INT-005;
DO-ZaznamRezervacie; LC-DO-ZaznamRezervacie; BR-DRAFT-014, BR-DRAFT-016
```
Poznámka: ACT-Recepcny je v SR priradený k BP-CheckIn aj BP-CheckOut (P2), takže na rozdiel od US-004 nejde o odvodenú väzbu.

### 6.2 Gherkin scenarios (draft; owner Requirementu potvrdzuje význam)
Pripravené iba z už rozhodnutých pravidiel (DEC-1..11). Tag `@depends:DEC-xx` označuje časť čakajúcu na otvorené rozhodnutie; takéto scenáre sú návrhy bez záväzného výsledku.

```gherkin
Feature: Zobrazenie kalendára obsadenosti recepčným (US-DRAFT-007)

  @SC-DRAFT-K-01 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-012
  Scenario: Izba s rezerváciou v stave Rezervovana je v daný deň rezervovaná
    Given izba 101 má rezerváciu v stave "Rezervovana" na dni 10. až 12.
    When recepčný zobrazí kalendár obsadenosti pre obdobie 9. až 13.
    Then recepčný vidí izbu 101 ako rezervovanú v dňoch 10., 11. a 12.
    And recepčný nevidí izbu 101 ako rezervovanú v dňoch 9. a 13.

  @SC-DRAFT-K-02 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-012
  Scenario: Izba s rezerváciou v stave Ubytovana je v daný deň obsadená
    Given izba 102 má rezerváciu v stave "Ubytovana" na dni 10. až 12.
    When recepčný zobrazí kalendár obsadenosti pre obdobie 10. až 12.
    Then recepčný vidí izbu 102 ako obsadenú v dňoch 10., 11. a 12.

  @SC-DRAFT-K-03 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-012
  Scenario: Odhlásená rezervácia izbu nerezervuje ani neobsadzuje
    Given izba 103 má rezerváciu v stave "Odhlasena" na dni 10. až 12.
    When recepčný zobrazí kalendár obsadenosti pre obdobie 10. až 12.
    Then recepčný nevidí izbu 103 ako rezervovanú ani obsadenú

  @SC-DRAFT-K-04 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-012 @BR-008
  Scenario: Izba v údržbe je blokovaná
    Given izba 104 má aktuálny stav "VUdrzbe"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný vidí izbu 104 ako blokovanú

  @SC-DRAFT-K-05 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-012 @BR-009
  Scenario: Izba pripravená alebo bez záznamu stavu nie je blokovaná
    Given izba 105 má stav "Pripravena"
    And pre izbu 106 ešte nikto nezaznamenal stav
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný nevidí izbu 105 ani izbu 106 ako blokovanú

  @SC-DRAFT-K-06 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-013
  Scenario: Kalendár nezobrazuje údaje hosťa
    Given izba 101 má rezerváciu hosťa v stave "Rezervovana"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný nevidí v kalendári údaje hosťa

  @SC-DRAFT-K-07 @R-InteraktivnyKalendarObsadenosti @QR-DRAFT-007 @INT-005
  Scenario: Pracovník údržby nemá prístup ku kalendáru
    Given používateľ je prihlásený s rolou pracovník údržby
    When sa pokúsi zobraziť kalendár obsadenosti
    Then kalendár sa nezobrazí
    And používateľ je informovaný o chýbajúcom oprávnení

  @SC-DRAFT-K-08 @R-InteraktivnyKalendarObsadenosti @QR-DRAFT-007 @INT-005
  Scenario: Neprihlásený používateľ nevidí kalendár
    Given používateľ nie je prihlásený do hotelovej aplikácie
    When sa pokúsi zobraziť kalendár obsadenosti
    Then kalendár sa nezobrazí
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-DRAFT-K-09 @R-InteraktivnyKalendarObsadenosti @QR-DRAFT-006 @INT-005 @INT-006 @depends:DEC-15
  Scenario: Nedostupná služba stavu izieb pri zobrazení kalendára
    Given služba stavu izieb je dočasne nedostupná
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný vidí chybovú hlášku
    And môže akciu zopakovať ručne
    # či sa kalendár zobrazí aj čiastočne – DEC-15

  @SC-DRAFT-K-10 @R-InteraktivnyKalendarObsadenosti @QR-DRAFT-006 @QR-003 @INT-006
  Scenario: Zmena stavu izby na VUdrzbe je v kalendári viditeľná pri najbližšom čítaní
    Given pracovník údržby zaznamenal izbe 104 stav "VUdrzbe"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný vidí izbu 104 ako blokovanú
```
```gherkin
Feature: Detail izby a dňa (US-DRAFT-008)

  @SC-DRAFT-K-11 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-013 @depends:DEC-13
  Scenario: Recepčný zobrazí detail rezervovanej izby a dňa
    Given izba 101 je v deň 11. rezervovaná
    When recepčný zobrazí detail izby 101 a dňa 11.
    Then recepčný vidí príznak "rezervovaná"
    And recepčný nevidí údaje hosťa
    # ďalší obsah detailu – DEC-13

  @SC-DRAFT-K-12 @R-InteraktivnyKalendarObsadenosti @depends:DEC-13
  Scenario: Detail izby a dňa bez rezervácie
    Given izba 101 nemá v deň 20. žiadnu rezerváciu a nie je blokovaná
    When recepčný zobrazí detail izby 101 a dňa 20.
    Then recepčný vidí, že izba nie je rezervovaná, obsadená ani blokovaná
```
```gherkin
Feature: Zápis check-inu (US-DRAFT-009)

  @SC-DRAFT-K-13 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @BP-CheckIn
  Scenario: Recepčný zapíše check-in rezervácie
    Given izba 101 má rezerváciu v stave "Rezervovana"
    And izba 101 má stav "Pripravena"
    When recepčný zapíše check-in tejto rezervácie
    Then rezervácia je v stave "Ubytovana"
    And recepčný vidí izbu 101 ako obsadenú

  @SC-DRAFT-K-14 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-015 @BP-CheckIn
  Scenario: Check-in nezmení stav izby
    Given izba 101 má rezerváciu v stave "Rezervovana"
    And izba 101 má stav "Pripravena"
    When recepčný zapíše check-in tejto rezervácie
    Then stav izby 101 zostane "Pripravena"

  @SC-DRAFT-K-15 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-015 @BP-CheckIn
  Scenario: Check-in do izby v údržbe sa zamietne
    Given izba 104 má rezerváciu v stave "Rezervovana"
    And izba 104 má stav "VUdrzbe"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Rezervovana"
    And recepčný je informovaný o dôvode zamietnutia

  @SC-DRAFT-K-16 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @BP-CheckIn
  Scenario: Opakovaný check-in sa zamietne
    Given rezervácia je v stave "Ubytovana"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Ubytovana"

  @SC-DRAFT-K-17 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @BP-CheckIn
  Scenario: Check-in neznámej rezervácie sa zamietne
    Given rezervácia s daným identifikátorom neexistuje
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And recepčný je informovaný, že rezervácia neexistuje

  @SC-DRAFT-K-18 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @BP-CheckIn
  Scenario: Check-in odhlásenej rezervácie sa zamietne
    Given rezervácia je v stave "Odhlasena"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Odhlasena"

  @SC-DRAFT-K-19 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-016 @BP-CheckIn
  Scenario: Check-in zaznamená rolu a čas poslednej zmeny pobytu
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When recepčný zapíše check-in tejto rezervácie
    Then rezervácia eviduje rolu recepčný a čas zmeny

  @SC-DRAFT-K-20 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @QR-DRAFT-007
  Scenario: Pracovník údržby nemôže zapísať check-in
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When pracovník údržby sa pokúsi zapísať check-in
    Then rezervácia zostane v stave "Rezervovana"
    And pracovník údržby je informovaný o chýbajúcom oprávnení

  @SC-DRAFT-K-21 @R-InteraktivnyKalendarObsadenosti @QR-DRAFT-006 @depends:DEC-15
  Scenario: Nedostupná služba stavu izieb pri check-ine
    Given služba stavu izieb je dočasne nedostupná
    When recepčný zapíše check-in rezervácie
    Then recepčný vidí chybovú hlášku
    And môže akciu zopakovať ručne
    # výsledok zápisu pri nedostupnosti – DEC-15

  @SC-DRAFT-K-22 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @depends:DEC-14
  Scenario: Súbežný check-in tej istej rezervácie
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When dvaja recepční súčasne zapíšu check-in tejto rezervácie
    Then rezervácia je v stave "Ubytovana"
    # výsledok druhého pokusu – DEC-14
```
```gherkin
Feature: Zápis check-outu (US-DRAFT-010)

  @SC-DRAFT-K-23 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @BP-CheckOut
  Scenario: Recepčný zapíše check-out rezervácie
    Given izba 102 má rezerváciu v stave "Ubytovana"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia je v stave "Odhlasena"
    And recepčný vidí izbu 102 ako neobsadenú

  @SC-DRAFT-K-24 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-015 @BP-CheckOut
  Scenario: Check-out nezmení stav izby a nekontroluje ho
    Given izba 102 má rezerváciu v stave "Ubytovana"
    And izba 102 má stav "VUdrzbe"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia je v stave "Odhlasena"
    And stav izby 102 zostane "VUdrzbe"

  @SC-DRAFT-K-25 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @BP-CheckOut
  Scenario: Check-out rezervácie, ktorá nie je ubytovaná, sa zamietne
    Given rezervácia je v stave "Rezervovana"
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And rezervácia zostane v stave "Rezervovana"

  @SC-DRAFT-K-26 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @BP-CheckOut
  Scenario: Opakovaný check-out sa zamietne
    Given rezervácia je v stave "Odhlasena"
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And rezervácia zostane v stave "Odhlasena"

  @SC-DRAFT-K-27 @R-InteraktivnyKalendarObsadenosti @BR-DRAFT-014 @BP-CheckOut
  Scenario: Check-out neznámej rezervácie sa zamietne
    Given rezervácia s daným identifikátorom neexistuje
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And recepčný je informovaný, že rezervácia neexistuje
```
Nepripravujem scenáre pre: kombinácie príznakov (G5), výber obdobia a jeho hranice (G8), zoznam zobrazených izieb (G9), dátumové obmedzenie check-inu/outu (G10), Hlásenie pobytu (G7), pretože správanie nie je určené.

### 6.3 Návrh rules / invariants (proposed)
```yaml
business_rules_proposed:
  - id: "BR-DRAFT-012"
    title: "Príznaky rezervovaná, obsadená a blokovaná v kalendári"
    type: "rule"
    statement: >
      Izba je v dni rezervovaná, ak v ten deň existuje rezervácia v stave Rezervovana, a obsadená,
      ak v ten deň existuje rezervácia v stave Ubytovana. Izba je blokovaná, ak má aktuálny stav VUdrzbe;
      stav sa neeviduje po dňoch. Rezervácia v stave Odhlasena izbu ani nerezervuje, ani neobsadzuje.
      Obsadenosť nie je stav izby.
    source: "requirements.yaml DEC-3; glossary (Obsadenosť izby, Blokovaná izba); stav Odhlasena vyplýva z DEC-10 a data-objects.yaml – NA POTVRDENIE"
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
    scenarios: ["SC-DRAFT-K-01", "SC-DRAFT-K-02", "SC-DRAFT-K-03", "SC-DRAFT-K-04", "SC-DRAFT-K-05"]
  - id: "BR-DRAFT-013"
    title: "Kalendár nezobrazuje údaje hosťa"
    type: "invariant"
    statement: "Kalendár a detail izby a dňa nezobrazujú údaje hosťa (DO-ProfilHosta)."
    source: "requirements.yaml DEC-4; data-objects.yaml (DO-ZaznamRezervacie.host)"
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
    scenarios: ["SC-DRAFT-K-06", "SC-DRAFT-K-11"]
  - id: "BR-DRAFT-014"
    title: "Check-in a check-out zapisuje iba recepčný a iba povolenými prechodmi"
    type: "rule"
    statement: >
      Check-in a check-out zapisuje iba ACT-Recepcny. Check-in je povolený iba pre rezerváciu v stave
      Rezervovana (prechod na Ubytovana), check-out iba pre rezerváciu v stave Ubytovana (prechod na Odhlasena).
      Iný prechod, opakovaný zápis aj neznáma rezervácia sa zamietnu a stav sa nezmení.
    source: "requirements.yaml DEC-10"
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
    scenarios: ["SC-DRAFT-K-13", "SC-DRAFT-K-16", "SC-DRAFT-K-17", "SC-DRAFT-K-18", "SC-DRAFT-K-20", "SC-DRAFT-K-22", "SC-DRAFT-K-23", "SC-DRAFT-K-25", "SC-DRAFT-K-26", "SC-DRAFT-K-27"]
  - id: "BR-DRAFT-015"
    title: "Check-in a check-out nemenia stav izby"
    type: "invariant"
    statement: >
      Check-in ani check-out stav izby (DO-StavIzby) nemení. Check-in je zamietnutý, ak má izba aktuálny stav
      VUdrzbe; check-out stav izby nekontroluje. DO-StavIzby mení iba AC-UdrzbaAServis (BR-006, ADR-005).
    source: "requirements.yaml DEC-11, DEC-5"
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
    scenarios: ["SC-DRAFT-K-14", "SC-DRAFT-K-15", "SC-DRAFT-K-24"]
  - id: "BR-DRAFT-016"
    title: "Záznam poslednej zmeny pobytu"
    type: "rule"
    statement: >
      Pri check-ine a check-oute sa zaznamená rola actora a čas zmeny (DO-ZaznamRezervacie.zmenil,
      zmenene_kedy). Uchováva sa iba posledná zmena, história sa nevedie.
    source: "requirements.yaml DEC-11; data-objects.yaml"
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
    scenarios: ["SC-DRAFT-K-19"]
```
Otvorené (bez návrhu textu pravidla): súbeh (G11 → DEC-14), obdobie (G8 → DEC-13), kombinácie príznakov (G5 → DEC-13), dátumové obmedzenia (G10 → DEC-14).
Vzťah k existujúcim pravidlám: BR-006 (stav izby mení iba údržba) ostáva; BR-DRAFT-015 je jeho dôsledok pre check-in/out.

### 6.4 Návrh lifecycle (proposed, do `lifecycles.yaml`)
```yaml
lifecycle_proposed:
  id: "LC-DO-ZaznamRezervacie"
  data_object: "DO-ZaznamRezervacie"
  initial_state: "Rezervovana"     # data-objects.yaml, DEC-10; vznik rezervácie mimo rozsahu (DEC-9)
  transitions:
    - from: "Rezervovana"
      to: "Ubytovana"
      trigger: "recepčný zapísal check-in"
      guard_rules: ["BR-DRAFT-014", "BR-DRAFT-015"]
      requirements: ["R-InteraktivnyKalendarObsadenosti"]
    - from: "Ubytovana"
      to: "Odhlasena"
      trigger: "recepčný zapísal check-out"
      guard_rules: ["BR-DRAFT-014"]
      requirements: ["R-InteraktivnyKalendarObsadenosti"]
  notes:
    - "Check-in a check-out stav izby nemenia (BR-DRAFT-015)."
    - "Odhlasena je koncový stav; ďalší prechod nie je určený."
```
Ide iba o prenos už rozhodnutého lifecycle z data-objects.yaml; v data-objects.yaml ostáva pôvodný zápis až do rozhodnutia človeka, ktoré miesto je zdrojom pravdy.

### 6.5 Návrh quality requirements (proposed)
```yaml
quality_requirements_proposed:
  - id: "QR-DRAFT-006"
    category: "reliability"
    statement: >
      Zmena zapísaná check-inom alebo check-outom a zmena stavu izby zaznamenaná údržbou sú v kalendári viditeľné pri
      najbližšom čítaní. Ak je AS-SpravaRezervaciiACheckIn alebo pri čítaní stavu izby AS-RealTimeStavIzieb dočasne
      nedostupná, rozhranie zobrazí chybu a actor akciu zopakuje manuálne; bez automatického retry, bez push a bez
      idempotency key (DEC-7, QR-001, QR-003).
    scenarios: ["SC-DRAFT-K-09", "SC-DRAFT-K-10", "SC-DRAFT-K-21"]
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
    owner: "AC-RecepciaARezervacie"          # NA POTVRDENIE; AGENTS §5 – vlastníka neodhadujem, návrh nie je rozhodnutie
  - id: "QR-DRAFT-007"
    category: "security"
    statement: >
      Zobrazenie kalendára, detailu a zápis check-inu a check-outu vykonáva iba autentifikovaný používateľ aplikácie
      (AC-HotelovaAplikacia) s rolou ACT-Recepcny; iná rola je zamietnutá a actor je informovaný (DEC-2, DEC-7;
      contract-design-profile.yaml: X-Role, chýbajúca rola 401, rola bez oprávnenia 403).
    scenarios: ["SC-DRAFT-K-07", "SC-DRAFT-K-08", "SC-DRAFT-K-20"]
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
  - id: "QR-DRAFT-008"
    category: "privacy"
    statement: "Údaje hosťa (DO-ProfilHosta) sa v kalendári ani v detaile izby a dňa neposkytujú (DEC-4; DO-ZaznamRezervacie je sensitive_data)."
    scenarios: ["SC-DRAFT-K-06", "SC-DRAFT-K-11"]
    requirements: ["R-InteraktivnyKalendarObsadenosti"]
```
Použitá technická politika: contract-design-profile.yaml (X-Role, 401/403, bez retry). SLA, latency, availability sa neurčujú.

### 6.6 Návrh glossary (proposed)
- **Rezervovaná izba** – izba, ktorá má v danom dni rezerváciu v stave Rezervovana (BR-DRAFT-012). IDs: DO-ZaznamRezervacie. Nepoužívať ako synonymum: obsadená izba.
- **Detail izby a dňa** – zobrazenie v kalendári pre jednu izbu a jeden deň. IDs: INT-005. Obsah je otvorený (DEC-13).
- **Obdobie kalendára** – rozsah dní, ktoré recepčný zvolil na zobrazenie. Hranice sú otvorené (DEC-13).

### 6.7 Návrh ADR (iba draft, stav Proposed)
```
ADR-DRAFT-006 – Čítanie stavu izby komponentom AC-RecepciaARezervacie (INT-006)
Status: Proposed
Context: DEC-5 pridáva povolenú závislosť AC-RecepciaARezervacie -> AC-UdrzbaAServis (iba čítanie
  AS-RealTimeStavIzieb). ADR-005 (Accepted) uvádza „žiadna nová závislosť medzi komponentmi“. ACO a AST túto väzbu nezobrazujú.
Options: 1. Použiť approved contract stav-izby (zobrazitStavyIzieb, zobrazitStavIzby) cez AI-RecepcneRozhranie; 
  2. Samostatné vnútorné rozhranie AC-UdrzbaAServis pre AC-RecepciaARezervacie (nový contract).
Decision: čaká na človeka.
Consequences: Možnosť 1 nemení approved contract; možnosť 2 vyžaduje DESIGN_CONTRACT.
Related: R-InteraktivnyKalendarObsadenosti, INT-005, INT-006, DO-StavIzby, ADR-003, ADR-005
```
AI ADR nepovyšuje ani nesupersedeuje; ADR-005 nemením.

### 6.8 Návrh traceability (proposed riadky)
- G-PrehladBlokovanychAObsadenychIzieb → R-InteraktivnyKalendarObsadenosti (MOT neoverené v tomto behu; z architecture-context).
- R-InteraktivnyKalendarObsadenosti → BP-CheckIn; → BP-CheckOut (actors-processes.yaml; SR P1, P2).
- BP-CheckIn, BP-CheckOut → AS-SpravaRezervaciiACheckIn (SR P1); AS-SpravaRezervaciiACheckIn → AC-RecepciaARezervacie (SC, neoverené).
- R-InteraktivnyKalendarObsadenosti → AS-RealTimeStavIzieb (REQ P3); AS-RealTimeStavIzieb → AC-UdrzbaAServis (ADR-005).
- AC-RecepciaARezervacie → DO-ZaznamRezervacie (AST P7).
- R-InteraktivnyKalendarObsadenosti → INT-005, INT-006; INT-005 → AS-SpravaRezervaciiACheckIn; INT-006 → AS-RealTimeStavIzieb; INT-006 → ADR-DRAFT-006; INT-005/INT-006 → ADR-004.
- R-InteraktivnyKalendarObsadenosti → DO-ZaznamRezervacie → LC-DO-ZaznamRezervacie.
- R-InteraktivnyKalendarObsadenosti → BR-DRAFT-012..016, QR-DRAFT-006..008, US-DRAFT-007..010, SC-DRAFT-K-01..27.
- BR-DRAFT-012 → SC-K-01..05; BR-DRAFT-013 → SC-K-06, 11; BR-DRAFT-014 → SC-K-13, 16–18, 20, 22, 23, 25–27; BR-DRAFT-015 → SC-K-14, 15, 24; BR-DRAFT-016 → SC-K-19.
- QR-DRAFT-006 → SC-K-09, 10, 21; QR-DRAFT-007 → SC-K-07, 08, 20; QR-DRAFT-008 → SC-K-06, 11.
- Existujúce ID: BR-006, BR-008, BR-009, QR-001, QR-003, QR-004 sa používajú ako odkaz; nemenia sa.

Návrh doplnenia `requirements.yaml`: `acceptance_scenarios` po prijatí scenárov; návrh človeku, nemením.

## 7. Validation results
- PASS: ID R-InteraktivnyKalendarObsadenosti, G-PrehladBlokovanychAObsadenychIzieb, BP-CheckIn, BP-CheckOut, AS-SpravaRezervaciiACheckIn, AS-RealTimeStavIzieb, AC-RecepciaARezervacie, AC-UdrzbaAServis, DO-ZaznamRezervacie, DO-StavIzby, INT-005, INT-006, BR-006, BR-008, BR-009, QR-001, QR-003, QR-004, ADR-003, ADR-004, ADR-005 existujú; P1–P4, P6–P9 voči obrázkom.
- Konzistencia: komponenty, interakcie, service-realization a requirements.yaml sa pre tento Requirement navzájom nerozporujú (AS → AC, INT → AS, DO → vlastník).
- Rozdiely zaznamenané, nie opravené: P5 (AS-RealTimeStavIzieb neobsluhuje Check-in/Check-out v SR), P10 (väzba AC-Recepcia → AC-Udrzba nie je v ACO/AST).
- UNKNOWN: MOT, SC, TECH, TU, ORG, BPC02–04 neotvorené; ID nových prvkov (BR-DRAFT-*, QR-DRAFT-*, SC-DRAFT-K-*, US-DRAFT-*) sú návrhy, nie ID existujúcich elementov.
- UNKNOWN: schválenie DEC-1..11 človekom (chýba `reviewed_by`).
- Otvorené: G3–G12.
- Not applicable (už zapísané v requirements.yaml DEC-8 / technology-context.yaml; potvrdiť, G17): nový UI klient, nová technológia, deployable Artifact.

## 8. Traceability summary
G-PrehladBlokovanychAObsadenychIzieb → R-InteraktivnyKalendarObsadenosti ← AS-SpravaRezervaciiACheckIn (REQ) → Serving → BP-CheckIn, BP-CheckOut ← ACT-Recepcny (SR). AS-SpravaRezervaciiACheckIn ← AC-RecepciaARezervacie → DO-ZaznamRezervacie. AS-RealTimeStavIzieb ← AC-UdrzbaAServis → DO-StavIzby (iba čítanie z AC-RecepciaARezervacie, DEC-5, bez väzby v ACO/AST). INT-005, INT-006 → AS. Vetva Requirement → Rule → Scenario → Test existuje iba ako návrh v 6.3 a 6.8; contract ani test neexistuje.

## 9. DECISION REQUIRED

### DEC-12 – Spôsob čítania stavu izby v INT-006 (G3, G4)
**Kontext:** R-InteraktivnyKalendarObsadenosti, baseline 0.5.0, B-01, AC-RecepciaARezervacie, AC-UdrzbaAServis, INT-006, ADR-005, stav-izby 0.1.0.
**Čo specification neurčuje alebo v čom si odporuje:** či INT-006 používa approved contract stav-izby (ktorého operácie povoľujú rolu ACT-Recepcny a ACT-PracovnikUdrzby cez X-Role) a pod akou identitou volá komponent, a či sa tým ADR-005 „žiadna nová závislosť“ mení novým ADR.
**Možnosti:**
A. INT-006 volá existujúce operácie `zobrazitStavyIzieb` a `zobrazitStavIzby` s rolou ACT-Recepcny. Dôsledok: approved contract sa nemení; vznikne ADR (nová závislosť).
B. Samostatné vnútorné rozhranie. Dôsledok: nový contract a DESIGN_CONTRACT, väčší rozsah.
**Odporúčanie AI (nie rozhodnutie):** A, lebo nemení approved contract a čítanie je pokryté (zoznam obsahuje všetky izby so záznamom, teda aj všetky blokované).
**Otázka pre človeka:** Používa INT-006 existujúci approved contract stav-izby pod rolou ACT-Recepcny, a schvaľuješ vytvorenie ADR pre novú závislosť?
**Kam zapísať:** ADR + Contract (prípadne interactions.yaml).

### DEC-13 – Obsah a hranice kalendára (G5, G6, G8, G9)
**Kontext:** R-InteraktivnyKalendarObsadenosti, DEC-3, DEC-4, INT-005, DO-ZaznamRezervacie.
**Čo specification neurčuje:** (a) čo sa zobrazí pri viacerých rezerváciách v ten istý deň alebo pri kombinácii rezervovaná/obsadená/blokovaná, (b) obsah detailu izby a dňa (napr. idRezervacie, od, do, stav rezervácie; bez hosťa), (c) rozsah a validáciu obdobia (`od` > `do`, maximálna dĺžka), (d) ktoré izby sa zobrazujú.
**Možnosti:**
A. Kalendár zobrazí všetky príznaky, ktoré v dni platia (aj viac naraz); detail obsahuje idRezervacie, od, do a stav; obdobie musí mať `od` ≤ `do`, bez maxima; zobrazujú sa izby, ktoré majú rezerváciu alebo záznam stavu v zvolenom období. Dôsledok: konzistentné s DEC-3, nevyžaduje zoznam izieb hotela.
B. Priorita jedného príznaku na deň (napr. obsadená > rezervovaná). Dôsledok: skrýva overbooking, pre ktorý Requirement vznikol (ASM-Overbooking).
**Odporúčanie AI:** A vo všetkých bodoch (b) až (d) je návrh na potvrdenie; bod (a) A zodpovedá cieľu zobraziť overbooking.
**Otázka pre človeka:** Ktoré z bodov (a)–(d) platia ako v možnosti A a čo upraviť?
**Kam zapísať:** Requirement | Rule | Contract.

### DEC-14 – Dátumové obmedzenia a súbeh check-inu a check-outu (G10, G11)
**Kontext:** DEC-10, DEC-11, BP-CheckIn, BP-CheckOut, LC-DO-ZaznamRezervacie.
**Čo specification neurčuje:** či check-in/out smie byť zapísaný v ľubovoľný deň voči `od`/`do`, a ako sa rieši súbeh dvoch zápisov rovnakej rezervácie.
**Možnosti:**
A. Bez dátumového obmedzenia; pri súbehu uspeje prvý zápis, ďalšie sa zamietnu podľa DEC-10 (analogicky BR-005). Dôsledok: žiadna nová business rule o dátumoch.
B. Dátumové obmedzenia (napr. check-in najskôr v deň `od`) a/alebo zámok. Dôsledok: nové pravidlo a výnimky (skorý príchod).
**Otázka pre človeka:** Platí A (bez dátumového obmedzenia, prvý zápis uspeje)?
**Kam zapísať:** Rule + lifecycle.

### DEC-15 – Správanie pri nedostupnosti stavu izby (G12)
**Kontext:** DEC-7, QR-003, INT-006, SC-DRAFT-K-09, SC-DRAFT-K-21.
**Čo specification neurčuje:** či pri nedostupnosti AC-UdrzbaAServis sa kalendár nezobrazí vôbec, alebo sa zobrazí bez príznaku blokovaná, a či sa check-in zamietne.
**Možnosti:**
A. Operácia zlyhá s chybou (kalendár sa nezobrazí, check-in sa nevykoná), actor zopakuje. Dôsledok: žiadne mylné zobrazenie ani check-in do izby v údržbe.
B. Kalendár sa zobrazí bez blokovaných izieb s upozornením; check-in zlyhá. Dôsledok: riziko mylného obrazu.
**Odporúčanie AI:** A (zodpovedá DEC-7 „zobrazí sa chyba“).
**Otázka pre človeka:** Platí A pre kalendár aj check-in?
**Kam zapísať:** Quality requirement (QR-DRAFT-006) + Scenario.

### DEC-16 – Hlásenie pobytu pri check-ine a check-oute (G7)
**Kontext:** BP-CheckIn, BP-CheckOut, BO-HlasenieSpobytu, BPC01, DEC-6, DEC-9.
**Čo specification neurčuje:** či check-in/out vytvára alebo odosiela Hlásenie pobytu (vrátane synchronizácie s Štátnou správou, BS-SynchronizaciaSExternymiSystemami).
**Možnosti:**
A. Mimo rozsahu tohto Requirementu; vzťah na BO-HlasenieSpobytu ostáva len v modeli. Dôsledok: scenáre a contract ho neobsahujú.
B. V rozsahu. Dôsledok: nový Data Object, ownership, integrácia a pravidlá (súkromie, audit) – vyžaduje ďalšie rozhodnutia.
**Odporúčanie AI:** A, v súlade s DEC-1 a scope_notes.
**Otázka pre človeka:** Je Hlásenie pobytu mimo rozsahu tohto Requirementu?
**Kam zapísať:** Requirement (scope_notes) + actors-processes.yaml.

## 10. ADR / ďalšie kroky
- ADR-DRAFT-006 (Proposed) v 6.7; ADR-005 nemením.
- Na potvrdenie človekom: G17 (not applicable pre deployment, Work Package, reuse, GAP).
- Návrh zmeny manifestu: žiadny (draft je v `spec/drafts/`, kategória working).
- DESIGN_CONTRACT pre INT-005 (a prípadne INT-006) ešte nespúšťať; závisí od DEC-12 až DEC-16. Contract ani code sa negenerujú.

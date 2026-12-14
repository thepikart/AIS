# DESIGN_CONTRACT report – R-RESTAPIRozhranie

Stav: report návrhu. **Aktualizácia 2026-12-14:** contract 0.1.0 vrátane N1..N6 schválil človek a je v `spec/contracts/approved/` (ota-rozhranie.approval.yaml). Text nižšie opisuje stav pri návrhu.

## Pochopenie úlohy
Navrhnúť contract pre INT-016 až INT-018 podľa approved architecture a contract-design-profile.yaml a namapovať každú operáciu.

## Režim a specification baseline
DESIGN_CONTRACT, spec 0.10.0, B-02 (views s prefixom B-01 sú v manifeste registrované ako approved).

## Použité autoritatívne vstupy
requirements.yaml (DEC-1..25), actors-processes, service-realization, components, data-objects, interactions (INT-016..018), lifecycles, business-rules (BR-054..059, BR-029), quality-requirements (QR-021..023), glossary, US-021..023 a features, contract-design-profile.yaml, ADR-004, ADR-010 (Accepted), approved contracts (iba vzor konvencií).

| Obrázok (manifest: approved, Adriana) | Použitá väzba |
|---|---|
| B-01-requirements-realization | REST API služba realizuje REST API rozhranie; Integračná brána realizuje službu |
| B-02-service-realization | REST API služba obsluhuje Prijatie rezervácie |
| B-02-business-process-cooperation-01 | Prijatie rezervácie pristupuje k Rezervácii; Synchronizácia obsluhuje OTA |
| B-02-business-process-cooperation-03 | Zverejnenie cien číta Cenník a realizuje Synchronizáciu |
| B-01-application-structure | OTA kanály pristupujú k Externej objednávke; Recepcia k Záznamu rezervácie a Profilu hosťa; Manažment k Cenníku a tarifám |
| B-01-application-cooperation | Integračná brána obsluhuje OTA kanály |
| B-01-solution-concept | Recepcia a rezervácie obsluhuje Bránu (OTA synchronizácia) |

## Chýbajúce informácie alebo rozpory
Blokujúca integračná ani business otázka nevznikla.

Väzby, ktoré obrázky **nezobrazujú** a neodhadujú sa; contract sa opiera o textové rozhodnutie:
- REST API služba obsluhuje Zverejnenie cien (DEC-15),
- Integračná brána závisí od Manažmentu a cenotvorby (DEC-15, ADR-010),
- Application Interface pre REST API službu model neurčuje, preto sa žiadne neuvádza.

Prvé dve má vlastník modelu doplniť (N-1 z PREPARE_SPEC).

Riziká, nie otázky:
- Úložisko je in-memory (ADR-004): po reštarte sa stratia rezervácie aj kontrola duplicít.
- Izba sa neoveruje (DEC-17). Rezervácia na neexistujúcu izbu sa prijme; personál ju nájde vyhľadávaním, v kalendári sa nemusí zobraziť. Správanie pri check-ine takej rezervácie treba overiť v implementácii.
- Zrušenie sa neposkytuje (DEC-4), chybná rezervácia z OTA ostáva a blokuje izbu.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-RESTAPIRozhranie"
  specification_baseline: "0.10.0"
  reason: "Navrhnúť contract INT-016 až INT-018"
  affected:
    goals: ["G-IntegraciaSExternymiRozhraniami"]
    actors_roles: ["ACT-OTA"]
    business_processes: ["BP-PrijatieRezervacie", "BP-ZverejnenieCien"]
    business_services: ["BS-SynchronizaciaSExternymiSystemami"]
    application_services: ["AS-RESTAPISluzba", "AS-SpravaRezervaciiACheckIn", "AS-SpravaCennikovAOptimalizaciaCien"]
    application_components: ["AC-IntegracnaBrana", "AC-RecepciaARezervacie", "AC-ManazmentACenotvorba", "AC-OTABookingKanaly"]
    interfaces_contracts: ["ota-rozhranie 0.1.0 (proposed)", "ota-zdroje 0.1.0 (proposed)", "INT-016", "INT-017", "INT-018"]
    data_objects: ["DO-ExternaObjednavka", "DO-ZaznamRezervacie", "DO-ProfilHosta", "DO-CennikATarify"]
    technology_elements: ["TI-RESTAPIHTTPS (nerealizované v candidate code, DEC-14)"]
    work_packages_deliverables: ["WP-IntegraciaOTA"]
    decisions: ["ADR-004", "ADR-010"]
    scenarios: ["SC-180..SC-213"]
    tests: []
  open_questions: ["N1..N6 (potvrdenie volieb návrhu)"]
```

## Navrhovaný výstup
- [ota-rozhranie.openapi.yaml](../spec/contracts/approved/ota-rozhranie.openapi.yaml): dve HTTP operácie.
- [ota-zdroje.interface.yaml](../spec/contracts/approved/ota-zdroje.interface.yaml): dve vnútorné volania z brány.
- [ota-rozhranie.mapping.yaml](../spec/contracts/approved/ota-rozhranie.mapping.yaml): mapovanie a voľby N1..N6.

Event sa nenavrhuje (DEC-13). Approved contracts sa nemenia. Nové ADR nevzniká.

## Validation results
- PASS: všetky tri YAML sa dajú načítať; lokálne $ref v OpenAPI sa rozložia.
- PASS: ID použité v návrhu existujú v specification.
- PASS: SC-180..213 sú priradené v contracte aj mappingu.
- UNKNOWN: validácia voči OpenAPI 3.1 schéme (validátor nie je nainštalovaný).

Schéma nevynúti a musí to implementácia: orezanie textov a dĺžky po orezaní, poradie kontrol, duplicitu, prekrytie aj pri súbehu, atomické uloženie rezervácie s profilom, deň prijatia v UTC.

Medzery v scenároch: telo, ktoré nie je JSON objekt, neznámy údaj a nesprávny typ hodnoty (N4) nemajú scenár.

### Approval checklist (AGENTS kap. 9)
| Podmienka | Výsledok |
|---|---|
| Každá operácia má business dôvod a Requirement ID | PASS |
| Mapovanie na Application Service a Component | PASS |
| Názvy podľa glossary | PASS |
| Pozitívne a negatívne scenáre s pozorovateľným výsledkom | PASS s medzerou uvedenou vyššie |
| Rules, invariants a lifecycle overiteľné | PASS |
| Authentication, authorization, audit, citlivé údaje | PASS; audit iba kanál, číslo objednávky a čas prijatia (DEC-9, DEC-10) |
| Error behavior a retry/idempotency | PASS; N2, N3, N4 na potvrdenie |
| Project policy | PASS |
| Breaking changes | not applicable (nové contracty) |
| Relevantné DECISION REQUIRED uzavreté | PASS |

## Traceability summary
G-IntegraciaSExternymiRozhraniami → R-RESTAPIRozhranie → US-021..023 → BR-054..059, QR-021..023 → SC-180..213 → odoslatRezervaciu (INT-016, INT-017), zobrazitAktivneCenniky (INT-016, INT-018) → AS-RESTAPISluzba, AC-IntegracnaBrana. Testy a code neexistujú. traceability.yaml operácie contractu neobsahuje (v tomto režime sa nemení).

## Decision required / ADR
Žiadne DECISION REQUIRED. Na ľudské potvrdenie: N1..N6 a schválenie verzie 0.1.0. ADR nevzniká.

# DRAFT – R-CentralizovanyMonitorovaciATicketSystem

> ZAPRACOVANÉ do specification na pokyn používateľa (2026-12-14) podľa kap. 0. Nepoužíva sa ako vstup.

Stav: **DRAFT / Proposed**. Mode: PREPARE_SPEC, specification baseline 0.12.0, architektonický baseline B-02.
Autor: AI. Nič tu nie je schválené; do autoritatívnych súborov sa zapracuje až po rozhodnutí človeka.
Navrhnuté nové ID: US-026, US-027, BR-066 až BR-073, QR-026 až QR-029, SC-232 až SC-247, LC-DO-ITTicket, DO-ITTicket, ADR-012. ROLE-DevOpsCloudInzinier už existuje v architecture-context.yaml (Organization view), v actors-processes.yaml zatiaľ nie je.

## 0. Navrhnuté rozhodnutia bez zmeny modelu (čakajú na potvrdenie)

Obmedzenie od používateľa: požiadavku treba naprogramovať, gap analýza, harmonogram, Enterprise Continuum a finančná analýza sa nesmú meniť. **Kde sa líši od kap. 1 až 8, platí táto kapitola**; kap. 3 až 8 sa prepíšu po potvrdení.

1. Model sa nemení. Requirement realizuje priamo TS-MonitoringSystemu; candidate code zastupuje SSW-MonitorovaciSystem.
2. Business Process, Business Service, Application Service, Application Component, Application Usage a Service Realization sú not applicable. Ide o výnimku z mappingu podľa AGENTS.md kap. 9, ktorú musí potvrdiť človek.
3. Iba existujúca rola ROLE-DevOpsCloudInzinier pracuje s IT ticketmi (X-Role, doplnenie project policy).
4. Operácie: kontrola dostupnosti, zoznam ticketov, ručné založenie, vyriešenie.
5. Kontrola sleduje iba dostupnosť Hotelovej aplikácie a Integračnej brány; nedostupný cieľ dostane najviac jeden otvorený automatický ticket. Obnovenie ticket neuzavrie.
6. Stavy Otvoreny → Vyrieseny. Údaje: idTicketu, cieľ, popis, stav, rola a čas vytvorenia a vyriešenia. Dáta sú iba v specification.
7. Bez notifikácií a SLA; pri chybe ručné zopakovanie; Python, in-memory (ADR-004); bez deployable Artifactu a reuse; ADR-09 ostáva Navrhnuté.

## 1. Stav specification

Už zapísané (commit cb66e50): Requirement s DEC-1 a DEC-2 (`draft`), prázdny záznam v service realization, glossary, technology context, poznámky k chýbajúcim prvkom.

Chýba: actor, správanie, dáta, user stories, scenarios, business rules, lifecycle, quality requirements, interakcie, traceability a ADR.

Na upratanie pred schválením:
- AC-IntegracnaBrana (`approved`) dostala v components.yaml novú neschválenú poznámku.
- Manifest má verziu 0.12.0 so stavom `approved`, hoci Requirement je `draft`.
- Vzťah „TS-MonitoringSystemu realizuje Requirement“ má v architecture-context.yaml stále otvorenú otázku na potvrdenie (rieši D-1).

## 2. Použité podklady

Obrázky (manifest: `approved`, `reviewed_by: Adriana`):

| Obrázok | Čo zobrazuje k Requirementu |
|---|---|
| B-01-motivation | IT support — Stabilita systému — Časté výpadky — Integrovaná nonstop podpora ← Requirement |
| B-01-requirements-realization | Monitoring systému (Technology Service) realizuje Requirement priamo |
| B-01-technology-usage | Monitorovací systém realizuje Monitoring systému; ten obsluhuje Hotelovú aplikáciu a Integračnú bránu |
| B-01-technology | Monitorovací systém je na Aplikačnom serveri |
| B-01-organization | Rola DevOps / Cloud inžinier v oddelení Vývoj a technológie; bez väzby na monitoring |
| B-02-solution-concept | Monitoring ani IT ticket nezobrazuje |

Zo Sparx EA modelu (kópia `spec/architecture/model/Hotelovy_system.qea`, iba čítanie; manifest má `architecture_model: null`, údaje preto potvrdzuje človek):
- ADR-09 „Monitorovací nástroj“ je Navrhnuté; možnosti, rozhodnutie aj dôsledky sú UNKNOWN.
- EC: TS-MonitoringSystemu = ABB-04 „Nový ABB“, SSW-MonitorovaciSystem = SBB-09 „Produkt UNKNOWN“; owner, verzia a maturity UNKNOWN.
- DevOps / Cloud inžinier je priradený iba k WP „Príprava cloudovej infraštruktúry“ a „Migrácia dát“.
- G-IntegrovanaNonstopPodpora realizuje aj Outcome „Vysoká dostupnosť bez prevádzkových výdavkov“ (bez merateľnej hodnoty).

Ďalšie dôkazy zo Sparx EA modelu (views mimo manifestu):
- Strategy view: Capability „IT infraštruktúra“ (s Resource „IT administrátori“) realizuje „Implementáciu pravidelného zálohovania a monitorovania“, ktorá ovplyvňuje Outcome „Vysoká dostupnosť bez prevádzkových výdavkov“.
- Product Viewpoint TO-BE: Multi-Hotel SaaS obsahuje Contract „SLA“ bez akýchkoľvek hodnôt.
- ADR-06 (Navrhnuté): jediná možnosť uvedená v modeli je vlastný vývoj.

Gap analýza: monitoring patrí do G1 (WP-CloudovaInfrastruktura). Z nej sa neodvodzuje žiadne správanie.

## 3. DECISION REQUIRED

Spoločný kontext: R-CentralizovanyMonitorovaciATicketSystem, baseline 0.12.0 / B-02, TS-MonitoringSystemu, SSW-MonitorovaciSystem, AC-HotelovaAplikacia, AC-IntegracnaBrana.
D-1 až D-6 blokujú contract.

### D-1 Spôsob realizácie
**Neurčuje:** či sa Requirement rieši hotovým nástrojom alebo vlastným kódom; model nemá Application Service, Component, Process ani Data Object.
**Možnosti:**
- A. Hotový nástroj ako SSW-MonitorovaciSystem. Zodpovedá modelu, ale treba vybrať produkt (ADR-09) a tickety závisia od jeho schopností; nevznikne vlastný contract ani testy správania.
- B. Candidate code, ktorý zastupuje SSW-MonitorovaciSystem (monitoring aj IT tickety), mimo Application Components. Model sa nemení; Service Realization a Application Usage sa označia not applicable. Produkt ostáva UNKNOWN.
- C. Doplniť do modelu službu, komponent, dáta a proces (baseline B-03). Úplný mapping podľa AGENTS.md, ale najprv treba zmeniť model a views.

**Odporúčanie AI:** B. Drží sa views a nevyberá produkt. Výnimku z mappingu na Application Service a Component (AGENTS.md kap. 9) musí potvrdiť človek.
**Otázka:** A, B alebo C, a potvrdzujete, že Requirement realizuje priamo TS-MonitoringSystemu?
**Kam:** ADR-012, Requirement, service-realization.yaml.

### D-2 Rola, oprávnenia a prihlásenie
**Neurčuje:** kto tickety číta a rieši a ako sa preukáže. STK-ITSupport je iba Stakeholder. Profil pozná prihlásenie iba cez AC-HotelovaAplikacia, teda cez monitorovanú aplikáciu, ktorá môže byť práve nedostupná.
**Možnosti:**
- A. Rola DevOps / Cloud inžinier z Organization view; hlavička X-Role nezávisle od dostupnosti Hotelovej aplikácie (skutočné prihlásenie monitorovacieho systému sa neurčuje). Treba doplniť project policy.
- B. Nová rola „IT support“. Názov zodpovedá Stakeholderovi, ale rola v modeli nie je.
- C. Rola A a navyše zamestnanci hotela smú ručne nahlásiť problém. Širší rozsah a ďalšie práva.

**Odporúčanie AI:** A.
**Otázka:** Platí A vrátane úpravy contract-design-profile.yaml?
**Kam:** actors-processes.yaml, contract-design-profile.yaml, BR-066.

### D-3 Čo je výpadok a ako sa zisťuje
**Neurčuje:** sledované vlastnosti, smer volania, protokol ani interval.
**Možnosti:**
- A. Iba dostupnosť: monitorovací systém sa pri každej kontrole spýta oboch cieľov; chýbajúca odpoveď je výpadok. Protokol a interval sa neurčujú, v testoch cieľ nahrádza náhrada. Approved contracts sa nemenia.
- B. Komponenty samy hlásia chyby. Vyžaduje zmenu AC-HotelovaAplikacia a AC-IntegracnaBrana a nezachytí úplný výpadok.
- C. Dostupnosť aj výkon s prahmi. Prahy treba určiť; v podkladoch nie sú.

**Odporúčanie AI:** A.
**Otázka:** Platí A?
**Kam:** BR-067, ADR-012, interactions.yaml.

### D-4 Vznik ticketu
**Neurčuje:** či ticket vzniká automaticky alebo ručne, či sa opakuje a čo sa stane po obnovení.
**Možnosti:**
- A. Automaticky pri výpadku (najviac jeden neuzavretý automatický ticket na cieľ) aj ručne pri inom probléme; obnovenie ticket neuzavrie.
- B. Ako A, ale obnovenie ticket automaticky vyrieši. Menej práce, ale krátke výpadky ostanú bez preverenia.
- C. Iba ručne. Jednoduchšie, ale monitoring s ticketmi neprepojí.

**Odporúčanie AI:** A.
**Otázka:** Platí A?
**Kam:** BR-068 až BR-070, scenarios.

### D-5 Údaje, lifecycle a audit
**Neurčuje:** údaje ticketu, vlastníka údajov, stavy, súbeh a audit.
**Možnosti:**
- A. Údaje vlastní SSW-MonitorovaciSystem (DO-ITTicket iba v specification, v modeli nie je): idTicketu, cieľ, popis, zdroj (automaticky / ručne), stav, história (kto, kedy). Stavy Novy → VRieseni → Vyrieseny bez návratu; prevziať ho úspešne smie iba jeden.
- B. Ako A, ale Data Object sa doplní do modelu (B-03).
- C. Iba dva stavy (Otvoreny, Vyrieseny). Jednoduchšie, ale nevidno, kto problém rieši.

**Odporúčanie AI:** A. Popis nesmie obsahovať osobné údaje; samotný systém to nekontroluje.
**Otázka:** Platí A?
**Kam:** data-objects.yaml, lifecycles.yaml, BR-071 až BR-073.

### D-6 Prevádzka a technológia
**Neurčuje:** notifikácie, SLA, správanie pri nedostupnosti, technológiu, deployment a reuse.
**Možnosti:**
- A. Bez notifikácií a SLA; pri chybe ručné zopakovanie; technológia ako ADR-004 (Python, štandardná knižnica, in-memory, po reštarte sa tickety stratia); deployable Artifact not applicable; SBB-09 sa nepreberá.
- B. Doplniť notifikácie, cieľovú dostupnosť alebo trvalé uloženie. Treba určiť hodnoty, kanál a DBMS.

**Odporúčanie AI:** A pre candidate code; pre prevádzku nepostačuje.
**Otázka:** Platí A?
**Kam:** quality-requirements.yaml, technology-context.yaml, deployment.yaml, ADR-012.

## 4. Draft user stories

Závisia od odporúčaných možností D-1 až D-6.

### US-026 Zistenie výpadku
Ako DevOps / Cloud inžinier chcem, aby systém zistil nedostupnosť Hotelovej aplikácie alebo Integračnej brány a založil IT ticket, aby som sa o výpadku dozvedel z jedného miesta.

### US-027 Riešenie IT ticketu
Ako DevOps / Cloud inžinier chcem IT tickety zakladať, čítať, preberať a uzatvárať, aby bolo vidno, kto čo rieši a kedy sa to vyriešilo.

## 5. Draft rules a quality requirements (proposed)

| ID | Druh | Znenie | Závisí od |
|---|---|---|---|
| BR-066 | rule | IT tickety zakladá, číta a mení iba DevOps / Cloud inžinier. | D-2 |
| BR-067 | rule | Sleduje sa iba dostupnosť Hotelovej aplikácie a Integračnej brány; cieľ, ktorý na kontrolu neodpovie, je nedostupný. | D-3 |
| BR-068 | rule | Pri zistenej nedostupnosti vznikne IT ticket, ak pre daný cieľ neexistuje neuzavretý automaticky vytvorený ticket. | D-4 |
| BR-069 | rule | Obnovenie dostupnosti nemení stav ticketu. | D-4 |
| BR-070 | rule | Ručný ticket musí mať cieľ a neprázdny popis. | D-4, D-5 |
| BR-071 | invariant | Ticket prechádza iba Novy → VRieseni → Vyrieseny. | D-5 |
| BR-072 | invariant | Súbežné prevzatie toho istého ticketu uspeje iba raz. | D-5 |
| BR-073 | rule | Pri vzniku a každej zmene stavu sa zaznamená, kto a kedy (pri automatickom vzniku „monitoring“). | D-5 |
| QR-026 | security | Bez roly 401, iná rola 403. | D-2 |
| QR-027 | reliability | Práca s ticketmi nezávisí od dostupnosti sledovaných cieľov. | D-1, D-2 |
| QR-028 | reliability | Pri chybe služby sa nič neuloží a akcia sa zopakuje ručne; bez automatického retry a idempotency key. | D-6 |
| QR-029 | privacy | IT ticket nemá polia pre osobné údaje hosťa. | D-5 |

Lifecycle LC-DO-ITTicket (D-5): Novy —prevzatie→ VRieseni —vyriešenie→ Vyrieseny (konečný).

## 6. Draft scenarios

```gherkin
Feature: Zistenie výpadku (US-026)

  @SC-232 @BR-068
  Scenario: Nedostupný cieľ vytvorí IT ticket
    Given pre Integračnú bránu neexistuje neuzavretý IT ticket
    When kontrola zistí, že Integračná brána neodpovedá
    Then vznikne IT ticket v stave "Novy" pre Integračnú bránu

  @SC-233 @BR-067
  Scenario: Dostupný cieľ nevytvorí ticket
    Given Hotelová aplikácia odpovedá
    When prebehne kontrola
    Then nevznikne žiadny IT ticket

  @SC-234 @BR-068
  Scenario: Pokračujúci výpadok nevytvorí ďalší ticket
    Given pre Hotelovú aplikáciu existuje neuzavretý automaticky vytvorený ticket
    When kontrola zistí, že Hotelová aplikácia neodpovedá
    Then nevznikne ďalší IT ticket

  @SC-235 @BR-068
  Scenario: Nový výpadok po vyriešení
    Given posledný ticket o výpadku Integračnej brány je v stave "Vyrieseny"
    When kontrola zistí, že Integračná brána neodpovedá
    Then vznikne nový IT ticket

  @SC-236 @BR-069
  Scenario: Obnovenie ticket neuzavrie
    Given pre Integračnú bránu existuje ticket v stave "Novy"
    When kontrola zistí, že Integračná brána odpovedá
    Then ticket ostane v stave "Novy"

Feature: Riešenie IT ticketu (US-027)

  @SC-237 @BR-070 @BR-073
  Scenario: Ručné založenie ticketu o probléme
    Given DevOps inžinier je prihlásený
    When založí IT ticket pre Hotelovú aplikáciu s popisom problému
    Then vznikne ticket v stave "Novy" so záznamom, kto a kedy ho založil

  @SC-238 @BR-070
  Scenario: Ticket bez popisu nevznikne
    Given DevOps inžinier je prihlásený
    When založí IT ticket bez popisu
    Then ticket nevznikne

  @SC-239 @BR-066
  Scenario: Zobrazenie zoznamu ticketov
    Given existuje automaticky aj ručne vytvorený IT ticket
    When DevOps inžinier zobrazí tickety
    Then vidí oba s cieľom, popisom, zdrojom a stavom

  @SC-240 @BR-071 @BR-073
  Scenario: Prevzatie ticketu
    Given IT ticket je v stave "Novy"
    When DevOps inžinier ticket prevezme
    Then ticket je v stave "VRieseni" so záznamom, kto a kedy

  @SC-241 @BR-071
  Scenario: Vyriešenie ticketu
    Given IT ticket je v stave "VRieseni"
    When DevOps inžinier ho označí za vyriešený
    Then ticket je v stave "Vyrieseny"

  @SC-242 @BR-071
  Scenario: Neplatný prechod sa zamietne
    Given IT ticket je v stave "Vyrieseny"
    When DevOps inžinier sa ho pokúsi prevziať
    Then ticket ostane v stave "Vyrieseny"

  @SC-243 @BR-072
  Scenario: Súbežné prevzatie
    Given IT ticket je v stave "Novy"
    When ho súčasne prevezmú dvaja DevOps inžinieri
    Then uspeje iba jeden a druhý je informovaný o zamietnutí

  @SC-244 @QR-026
  Scenario: Neprihlásený používateľ
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť IT tickety
    Then prístup je zamietnutý

  @SC-245 @BR-066 @QR-026
  Scenario: Iná rola
    Given recepčný je prihlásený
    When sa pokúsi prevziať IT ticket
    Then stav ticketu sa nezmení a recepčný je informovaný o chýbajúcom oprávnení

  @SC-246 @QR-027
  Scenario: Tickety sú dostupné počas výpadku
    Given Hotelová aplikácia neodpovedá
    When DevOps inžinier zobrazí tickety
    Then tickety sa zobrazia

  @SC-247 @QR-028
  Scenario: Nedostupná služba ticketov
    Given služba IT ticketov je dočasne nedostupná
    When DevOps inžinier prevezme ticket
    Then je informovaný o chybe a stav ticketu sa nezmení
```

## 7. Draft ADR-012 (Proposed)

**Realizácia monitoringu a IT ticketov.** Kontext: model určuje TS-MonitoringSystemu a SSW-MonitorovaciSystem, produkt je nevybratý (ADR-09 Navrhnuté). Navrhované rozhodnutie: možnosti D-1 B, D-3 A a D-6 A. Dôsledky: views sa nemenia; vlastný kód nie je prevádzkové monitorovacie riešenie; výber produktu ostáva otvorený. Alternatívy: D-1 A a C. Súbor v `spec/architecture/decisions/` sa vytvorí po odpovediach.

## 8. Traceability návrhu

G-IntegrovanaNonstopPodpora ← R-CentralizovanyMonitorovaciATicketSystem ← TS-MonitoringSystemu ← SSW-MonitorovaciSystem (na NODE-AplikacnyServer); TS → AC-HotelovaAplikacia, AC-IntegracnaBrana.

| Story | Rules / QR | Scenarios |
|---|---|---|
| US-026 | BR-067 až BR-069 | SC-232 až SC-236 |
| US-027 | BR-066, BR-070 až BR-073, QR-026 až QR-029 | SC-237 až SC-247 |

QR-029 nemá scenár; overí sa kontrolou údajov v contracte.

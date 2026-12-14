# DRAFT – R-PrepojenieSoStatnymPortalomEFaktur

> ZAPRACOVANÉ do specification na pokyn používateľa (2026-12-14): D-1 až D-6 prijaté podľa odporúčaní (DEC-5 až DEC-10). Nepoužíva sa ako vstup.

Stav: **DRAFT / Proposed**. Mode: PREPARE_SPEC, specification baseline 0.11.0, architektonický baseline B-02.
Autor: AI. Nič tu nie je schválené; zapracovanie do autoritatívnych súborov vykoná človek alebo AI na jeho pokyn.
Navrhnuté nové ID: US-024, US-025, BR-060 až BR-063, QR-024, QR-025, SC-219 až SC-228, ADR-011.

## 1. Stav specification

Už zapísané (commit 463f968): Requirement s DEC-1 až DEC-4 (`draft`), ACT-StatnaSpravaActor, rozšírenie BP-VyuctovanieAFakturacia, service realization, komponenty, INT-019 až INT-021, DO-DanovyVykaz, glossary, technology context.

Chýba: user stories, scenarios, business rules, quality requirements, traceability, ADR a lifecycle odoslania.

Stavy sú nekonzistentné: AC-IntegracnaBrana, BP-VyuctovanieAFakturacia, DO-UctovnyDoklad a ACT-StatnaSpravaActor nesú nové neschválené texty v položkách so stavom `approved` alebo bez stavu. Manifest má verziu 0.11.0 so stavom `approved`, hoci Requirement je `draft`.

## 2. Použité obrázky

Manifest ich vedie ako `approved`, `reviewed_by: Adriana`.

| Obrázok | Čo zobrazuje k Requirementu |
|---|---|
| B-01-motivation | Štátna správa → Daňová evidencia → Riziko neplnenia legislatívy → Evidencia faktúr s FS ← Requirement |
| B-01-requirements-realization | Integračná brána realizuje Requirement priamo, bez Application Service |
| B-02-solution-concept | Fakturácia obsluhuje Bránu („bankové výpisy, e-faktúry“); Brána obsluhuje Štátny portál a realizuje Evidenciu faktúr s FS |
| B-02-service-realization | Vyúčtovanie a fakturácia realizuje Synchronizáciu s externými systémami; tá obsluhuje Štátnu správu; Účtovník je priradený k procesu |
| B-02-business-process-cooperation-01 | To isté; proces číta Rezerváciu, číta a zapisuje Faktúru |
| B-02-application-usage | Žiadna služba pre e-faktúry; na Rozhraní terminálu je iba Párovanie platieb |
| B-01-application-structure | Štátny portál pristupuje k Daňovému výkazu; Administratíva agreguje portál |
| B-01-application-cooperation | Flow Platobný terminál → Štátny portál (lokalita Kancelária) |
| B-01-information-structure | Výnosový report **skladá** Daňový výkaz (Composition); Účtovný doklad agreguje Výnosový report |
| B-01-technology, B-01-technology-usage | Server portálu e-faktúr na Internete; Bránu obsluhuje API komunikácia (NGINX) |

Vzťahy zo Sparx EA modelu, ktoré views nezobrazujú, sú uvedené v kap. 3. Protokol portálu ani polia e-faktúry model neurčuje.

## 3. DECISION REQUIRED

Spoločný kontext: R-PrepojenieSoStatnymPortalomEFaktur, baseline 0.11.0 / B-02.
D-1 až D-6 blokujú contract. Odporúčania vychádzajú z views, architecture context a vzťahov v `.qea`.

### Čo model hovorí navyše oproti views
- Konektor bez diagramu: Fakturácia a zúčtovanie (business služba) realizuje Requirement.
- Service Realization reťaz je úplná: AS-AutomatickaFakturacia obsluhuje BP-VyuctovanieAFakturacia → proces realizuje Synchronizáciu s externými systémami → tá obsluhuje Štátnu správu.
- Model nemá žiadnu Application Service pre e-faktúry.
- ADR-05 (Navrhnuté) uvádza ako TO-BE možnosť „Integračná brána + REST API cez NGINX“.
- Daňový výkaz je jediný Data Object, ku ktorému portál pristupuje; polia nemá.
- Outcome „Automatizované evidované finančné zúčtovanie“ realizuje G-EvidenciaFakturSFS.

### D-1 Application Service pre odoslanie
**Dotknuté:** AS-AutomatickaFakturacia, AC-FakturaciaAUctovnictvo, AC-IntegracnaBrana, INT-019.
**Problém:** AGENTS.md (kap. 9) žiada mapping na Application Service; REQ view realizuje Requirement priamo bránou.
**Možnosti:**
- A. Operácie mapovať na AS-AutomatickaFakturacia (poskytuje ju fakturácia, v SR obsluhuje Vyúčtovanie a fakturáciu); Requirement naďalej realizuje brána. Model sa nemení. Rozširuje sa význam služby o odoslanie na vyžiadanie.
- B. Doplniť do modelu novú službu. Presnejší názov, ale pridáva element, ktorý model nemá.
- C. Mapovať iba na Requirement a bránu. Presne ako REQ view, ale výnimka z AGENTS.md.
- AS-RESTAPISluzba sa nehodí: obsluhuje iba Prijatie rezervácie a Zverejnenie cien.

**Odporúčanie AI:** A. Actor používa AI-RozhranieTerminalu (DEC-4; ACO ukazuje Flow z terminálu k portálu). AU view túto službu na žiadnom rozhraní nezobrazuje, ide o textové priradenie.
**Otázka:** Platí A?
**Kam:** Requirement (DEC-1), service-realization.yaml, interactions.yaml.

### D-2 Daňový výkaz a Information Structure view
**Dotknuté:** DO-DanovyVykaz, DO-VynosovyReport, DO-UctovnyDoklad.
**Neurčené:** IS zobrazuje Účtovný doklad → (Aggregation) Výnosový report → (Composition) Daňový výkaz. DEC-2 odosiela jednu faktúru a report je mimo rozsahu.
**Možnosti:**
- A. DEC-2 platí. Daňový výkaz (e-faktúra) sa odvodí z jedného Účtovného dokladu; IS sa číta ako informačná štruktúra, nie ako povinný krok. Model ani správanie sa nemení.
- B. Najprv vznikne Výnosový report a výkaz je jeho časť. Vernejšie IS, ale pribudne report manažmentu (AST) a závislosť fakturácie na ňom.

**Odporúčanie AI:** A. SC nazýva prenášaný obsah „e-faktúry“ a žiadny proces nevytvára report pri odosielaní. Moje predošlé odporúčanie opraviť view ruším.
**Otázka:** Platí A?
**Kam:** data-objects.yaml (poznámka k DO-DanovyVykaz).

### D-3 Obsah a formát e-faktúry
**Dotknuté:** DO-DanovyVykaz, DO-UctovnyDoklad.
**Neurčené:** Model polia ani formát neurčuje. Faktúra nemá rozpis DPH (fakturácia DEC-4) ani daňové údaje hotela či odberateľa; skutočný portál ich pravdepodobne vyžaduje (v podkladoch neoverené).
**Možnosti:**
- A. Iba polia Účtovného dokladu: cisloFaktury, vystavene_kedy, menoHosta, od, do, položky ubytovania a spotreby, sumaSpolu. Bez izby, idRezervacie a roly vystaviteľa. Nie je to tvrdenie o súlade s legislatívou.
- B. Legislatívny formát: treba jeho specification a rozšírenie fakturácie.

**Odporúčanie AI:** A (výkaz tak vychádza len z Účtovného dokladu).
**Otázka:** Platí A?
**Kam:** data-objects.yaml, Contract.

### D-4 Komunikácia s portálom
**Dotknuté:** INT-021, AC-IntegracnaBrana, TS-APIKomunikacia.
**Možnosti:**
- A. Synchrónne REST cez HTTPS s odpoveďou prijaté / odmietnuté; v testoch náhrada portálu, prístupové údaje z konfigurácie.
- B. Asynchrónne s neskorším zistením výsledku. Model nezobrazuje event, broker ani spätný tok.

**Odporúčanie AI:** A. Zodpovedá ADR-05, TI REST API (HTTPS), TS-APIKomunikacia a jednosmernej väzbe brána → portál.
**Otázka:** Platí A?
**Kam:** ADR-011, interactions.yaml.

### D-5 Evidencia odoslania
**Dotknuté:** AC-FakturaciaAUctovnictvo, DO-UctovnyDoklad, BR-038.
**Neurčené:** Či a kde sa eviduje odoslanie. AST: portál pristupuje k Daňovému výkazu, fakturácia k Účtovnému dokladu, brána k ničomu.
**Možnosti:**
- A. Fakturácia eviduje pri Účtovnom doklade stav odoslania, rolu a čas; prijatú faktúru nemožno poslať znova. Obsah faktúry sa nemení (BR-038 ostáva pre obsah), správa Daňový výkaz sa v hoteli neukladá. Model sa nemení.
- B. Neeviduje sa nič. Duplicitu nezistíme a cieľ „Evidencia faktúr s FS“ sa nedá preukázať.
- C. Ukladá sa celý Daňový výkaz vo fakturácii. Treba doplniť Access do AST.

**Odporúčanie AI:** A.
**Otázka:** Platí A?
**Kam:** Rule, data-objects.yaml, lifecycles.yaml.

### D-6 Chyby
**Dotknuté:** INT-019 až INT-021. Model chybové správanie neurčuje; návrh vychádza z QR-001.
**Možnosti:**
- A. Odmietnutie: stav „Odmietnuta“ s dôvodom, možno opakovať. Nedostupnosť aj neznámy výsledok: nič sa neuloží, actor opakuje ručne. Portál môže faktúru dostať dvakrát; náhrada portálu ju rozpozná podľa čísla faktúry.
- B. Neznámy výsledok je samostatný stav a opakuje sa až po ručnom overení; treba ďalšiu operáciu.

**Odporúčanie AI:** A.
**Otázka:** Platí A?
**Kam:** Rule, quality-requirements.yaml.

## 4. Neblokujúce potvrdenia

| Č. | Doplnenie (proposed) | Kto |
|---|---|---|
| N-1 | Priorita Requirementu: navrhujem `must` (riziko neplnenia legislatívy). | človek |
| N-2 | Prístup (z contract-design-profile.yaml a DEC-3): iba prihlásený ROLE-UctovnikFinancnyPracovnik; bez roly 401, iná rola 403. Tá istá rola číta stav odoslania. | človek |
| N-3 | `deployment.yaml`: `not applicable` doplniť o tento Requirement. | človek |
| N-4 | Technológia ako ADR-004, portál v testoch ako náhrada. Text pridaný do technology-context.yaml je pod starým `reviewed_by`; treba ho potvrdiť. | človek |
| N-5 | EC značí server portálu (SBB-16) ako reuse, owner, verzia a maturity sú UNKNOWN. Návrh: nepreberá sa nič (ako banka, DEC-20 párovania). Bez potvrdenia je to DECISION REQUIRED. | človek |
| N-6 | implementation-context.yaml: do `realizes_requirements` pri WP-IntegraciaFakturacie doplniť Requirement. | človek |
| N-7 | BP-VyuctovanieAFakturacia `outcome` doplniť o „na vyžiadanie je faktúra odoslaná na štátny portál“. | vlastník Requirementu |
| N-8 | DEC-4: ACO Flow Platobný terminál → portál je výklad ako logický tok; potvrdiť, inak opraviť view (Brána → portál). | vlastník modelu |
| N-9 | Pri D-5 A netreba nový Access; INT-020 odovzdáva výkaz ako správu, brána ho neukladá. | človek |

## 5. User stories (proposed)

### US-024 Odoslanie e-faktúry
Ako účtovník / finančný pracovník chcem odoslať vystavenú faktúru na štátny portál, aby hotel splnil povinnú evidenciu.
- Requirement: R-PrepojenieSoStatnymPortalomEFaktur; Goal: G-EvidenciaFakturSFS
- Business Role: ROLE-UctovnikFinancnyPracovnik; Process: BP-VyuctovanieAFakturacia; Business Service: BS-SynchronizaciaSExternymiSystemami
- Application Service: AS-AutomatickaFakturacia (návrh, D-1); Interakcie: INT-019, INT-020, INT-021
- Data Objects: DO-UctovnyDoklad, DO-DanovyVykaz

### US-025 Prehľad o odoslaní (iba pri D-5 A)
Ako účtovník / finančný pracovník chcem vidieť, či bola faktúra odoslaná, aby som ju neposlal dvakrát ani nevynechal.
- Väzby ako US-024.

## 6. Rules a quality requirements (proposed)

Nezávislé od otvorených otázok:
- **BR-060** (rule): Odoslať e-faktúru môže iba ROLE-UctovnikFinancnyPracovnik, a to iba na svoje vyžiadanie (DEC-3).
- **BR-061** (invariant): Odoslanie sa týka práve jednej existujúcej vystavenej faktúry (DEC-2); neexistujúca faktúra sa neodošle.
- **BR-062** (invariant): Odoslanie faktúru nemení (BR-038) a jej údaje sa odosielajú tak, ako sú na nej.
- **QR-024** (security): Operácie vykonáva iba autentifikovaný používateľ s uvedenou rolou; prístupové údaje k portálu nie sú v repozitári ani v odpovediach.

Závislé od rozhodnutia:
- **BR-063** (D-5 A): Faktúru prijatú portálom nemožno odoslať znova.
- **QR-025** (D-4 A, D-6 A): Pri nedostupnosti služby alebo portálu sa zobrazí chyba, nič sa neuloží a actor akciu zopakuje ručne; bez automatického retry (QR-001).

Lifecycle odoslania pri DO-UctovnyDoklad (iba pri D-5 A a D-6 A): Neodoslana → Prijata; Neodoslana → Odmietnuta → Prijata alebo Odmietnuta. Prijata je koncový stav.

## 7. Scenarios (proposed)

SC-224 až SC-228 predpokladajú odporúčané možnosti D-4 až D-6; pri inom rozhodnutí sa prepíšu.

```gherkin
Feature: Odoslanie e-faktúry (US-024)

  @SC-219 @BR-060 @BR-061
  Scenario: Účtovník odošle vystavenú faktúru
    Given existuje vystavená faktúra
    When účtovník vyžiada jej odoslanie na štátny portál
    Then portál dostane e-faktúru s číslom tejto faktúry
    And účtovník dostane informáciu, že bola prijatá

  @SC-220 @BR-061
  Scenario: Neexistujúca faktúra
    Given faktúra s daným číslom neexistuje
    When účtovník vyžiada jej odoslanie
    Then dostane informáciu, že faktúra neexistuje
    And portál nedostane nič

  @SC-221 @BR-060 @QR-024
  Scenario Outline: Odoslanie bez oprávnenia
    Given používateľ <prihlasenie>
    When sa pokúsi odoslať faktúru na portál
    Then akcia sa zamietne
    And portál nedostane nič

    Examples:
      | prihlasenie                    |
      | nie je prihlásený              |
      | je prihlásený ako recepčný     |
      | je prihlásený ako hotelový manažér |

  @SC-222 @BR-062
  Scenario: Odoslanie faktúru nemení
    Given existuje vystavená faktúra
    When ju účtovník odošle na portál
    Then faktúra má rovnaké údaje ako pred odoslaním

  @SC-223 @BR-060
  Scenario: Vystavenie faktúry nič neodosiela
    Given existuje odhlásená rezervácia bez faktúry
    When účtovník vystaví faktúru
    Then portál nedostane nič

  @SC-224 @BR-063
  Scenario: Opakované odoslanie prijatej faktúry
    Given portál už faktúru prijal
    When účtovník ju odošle znova
    Then akcia sa zamietne
    And portál nedostane ďalšiu e-faktúru

  @SC-225 @QR-025
  Scenario: Portál je nedostupný
    Given štátny portál je dočasne nedostupný
    When účtovník odošle faktúru
    Then dostane informáciu, že služba je nedostupná
    And faktúra ostane neodoslaná

  @SC-226 @QR-025
  Scenario: Zopakovanie po výpadku
    Given predchádzajúce odoslanie zlyhalo pre nedostupnosť portálu
    When ho účtovník po obnovení zopakuje
    Then portál faktúru prijme

  @SC-227
  Scenario: Portál faktúru odmietne
    Given portál e-faktúru odmietne
    When účtovník ju odošle
    Then dostane informáciu o odmietnutí a jeho dôvod
    And faktúru môže odoslať znova

Feature: Prehľad o odoslaní (US-025)

  @SC-228
  Scenario: Zistenie stavu odoslania
    Given portál faktúru prijal
    When účtovník zobrazí stav jej odoslania
    Then vidí, že je prijatá, kedy a ktorou rolou bola odoslaná
```

## 8. ADR-011 (návrh, stav Proposed)

**E-faktúry cez Integračnú bránu.**
- Context: SC zobrazuje Fakturácia → Brána → Štátny portál; ADR-05 v modeli je iba Navrhnuté.
- Options: (1) fakturácia má port, ktorý implementuje brána; (2) fakturácia volá portál priamo – odporuje SC.
- Navrhované rozhodnutie: možnosť 1 ako v ADR-009 (zodpovedá DEC-4); štýl komunikácie doplniť po D-4.
- Consequences: nová zodpovednosť brány, náhrada portálu v testoch, brána neukladá dáta.

## 9. Traceability (proposed)

G-EvidenciaFakturSFS → R-PrepojenieSoStatnymPortalomEFaktur → AC-IntegracnaBrana; AS-AutomatickaFakturacia (D-1)

| Story | Process | Interakcie | Rules / QR | Scenarios |
|---|---|---|---|---|
| US-024 | BP-VyuctovanieAFakturacia | INT-019, 020, 021 | BR-060 až 063; QR-024, 025 | SC-219 až SC-227 |
| US-025 | BP-VyuctovanieAFakturacia | INT-019 | BR-060, 063; QR-024 | SC-228 |

Contract a testy neexistujú.

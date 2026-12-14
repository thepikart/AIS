> ZAPRACOVANÉ do autoritatívnych súborov na pokyn používateľa (2026-12-14): D-1 až D-6b, N-2 až N-6, S-1 (DEC-20..25, US-021..023, SC-180..213, traceability). N-1 (doplnenie modelu) vykoná človek. Nepoužíva sa ako vstup.

# DRAFT – R-RESTAPIRozhranie

Stav: **DRAFT / Proposed**. Mode: PREPARE_SPEC, specification baseline 0.10.0, architektonický baseline B-02.
Autor: AI. Zapracovanie do autoritatívnych súborov vykoná človek. Nové ID (US-021 až US-023, SC-180 až SC-205) sú navrhnuté.

## 1. Čo už v specification je a čo chýba

Už zapísané so stavom `approved` (commit 4a3e84d): Requirement (DEC-1 až DEC-19), ACT-OTA, BP-PrijatieRezervacie, BP-ZverejnenieCien, service realization, komponenty, INT-016 až INT-018, Data Objects, lifecycle, BR-054 až BR-059, QR-021 až QR-023, glossary, security policy, technology context.

Chýba: user stories, scenarios, `acceptance_scenarios` Requirementu, `scenarios` pri BR-054..059 a QR-021..023, traceability. Tento draft ich navrhuje.

## 2. Použité obrázky

Všetky sú v manifeste `approved`, `reviewed_by: Adriana`. Číta sa iba to, čo zobrazujú.

| Obrázok | Čo je zobrazené k Requirementu |
|---|---|
| B-01-requirements-realization | REST API služba realizuje REST API rozhranie; Integračná brána realizuje službu |
| B-02-service-realization | REST API služba obsluhuje Prijatie rezervácie; Zverejnenie cien realizuje Synchronizáciu s externými systémami, bez väzby na REST API službu |
| B-02-business-process-cooperation-01 | Prijatie rezervácie pristupuje k Rezervácii a Stavu izby; Synchronizácia obsluhuje OTA |
| B-02-business-process-cooperation-03 | Zverejnenie cien číta Cenník |
| B-02-application-usage | REST API služba, Integračná brána ani OTA nie sú zobrazené |
| B-01-application-structure | OTA kanály → Externá objednávka; Integračná brána nie je zobrazená |
| B-01-application-cooperation | Brána → OTA kanály; Flow z Brány do Hotelovej aplikácie |
| B-01-solution-concept | Recepcia a rezervácie obsluhuje Bránu („OTA synchronizácia“); Brána realizuje REST API službu; väzba na Manažment a cenotvorbu nie je zobrazená |

## 3. DECISION REQUIRED

Kontext spoločný pre všetky: R-RESTAPIRozhranie, baseline 0.10.0 / B-02.

### D-1 Stav ADR-010
**Dotknuté:** ADR-010, INT-017, INT-018.
**Rozpor:** ADR-010 má stav `Accepted`, ale jeho text hovorí „Navrhnutá je možnosť 1“, INT-017 a INT-018 ho uvádzajú ako `Proposed` a chýba záznam, kto a kedy ho prijal (ADR-009 ho má).
**Možnosti:** A. ADR je prijaté: doplniť „Prijaté: meno, dátum“, zmeniť text na „Prijatá je možnosť 1“ a opraviť INT-017/018. B. ADR nie je prijaté: vrátiť stav na `Proposed`; contract sa potom nepripraví.
**Odporúčanie AI:** A, ak ste ADR naozaj prijali.
**Otázka:** Je ADR-010 prijaté?
**Kam:** ADR, interactions.yaml.

### D-2 Obsah odpovede na odoslanie rezervácie
**Dotknuté:** AS-RESTAPISluzba, BR-057, QR-023.
**Neurčené:** Ktoré údaje OTA kanál dostane po vytvorení alebo pri opakovanom doručení.
**Možnosti:** A. iba idRezervacie a stav rezervácie. B. idRezervacie, stav, izba, typ izby, od, do (bez mena hosťa).
**Odporúčanie AI:** A, menej údajov a kanál ostatné pozná.
**Otázka:** Čo má odpoveď obsahovať?
**Kam:** Requirement, Contract.

### D-3 Porovnávanie a orezávanie textov objednávky
**Dotknuté:** BR-055, BR-056, BR-057, DO-ExternaObjednavka.
**Neurčené:** Či sa orezávajú medzery, či je text iba z medzier chýbajúci údaj a či sa rozlišuje veľkosť písmen. Ovplyvňuje to, či izba „101 “ a „101“ kolidujú a či je opakované doručenie „rovnaký obsah“.
**Možnosti:** A. Orezať okraje všetkých textov; prázdny po orezaní je neplatný; limity po orezaní; typ izby sa porovnáva bez ohľadu na veľkosť písmen (ako BR-026), ostatné presne. B. Porovnávať presne tak, ako prišli; neplatný je iba prázdny reťazec.
**Odporúčanie AI:** A.
**Otázka:** Platí A alebo B?
**Kam:** Rule (BR-055 až BR-057).

### D-4 Profil hosťa pri rezervácii z OTA
**Dotknuté:** DO-ProfilHosta, DO-ZaznamRezervacie (pole `host`).
**Neurčené:** Či z mena v objednávke vzniká nový profil hosťa, alebo sa použije existujúci.
**Možnosti:** A. Každá nová rezervácia vytvorí nový profil s menom. B. Profil s rovnakým menom sa použije znova (môže spojiť dve rôzne osoby).
**Odporúčanie AI:** A.
**Otázka:** Platí A alebo B?
**Kam:** Rule, data-objects.yaml.

### D-5 Deň prijatia
**Dotknuté:** BR-055, DEC-19.
**Neurčené:** V akom časovom pásme sa určuje „deň prijatia“.
**Možnosti:** A. UTC (ako rok čísla faktúry, DEC-18 fakturácie). Krátko po polnoci miestneho času prejde aj včerajší začiatok. B. Miestny čas hotela; treba určiť pásmo.
**Odporúčanie AI:** A.
**Otázka:** Platí A alebo B?
**Kam:** Rule (BR-055).

## 4. Neblokujúce potvrdenia a doplnenia

| Č. | Doplnenie (proposed) | Kto rozhodne |
|---|---|---|
| N-1 | Do modelu doplniť: REST API služba obsluhuje Zverejnenie cien (DEC-15) a väzbu Brána – Manažment a cenotvorba (ADR-010). Views ich nezobrazujú. | vlastník modelu |
| N-2 | `deployment.yaml`: `not applicable` doplniť o R-RESTAPIRozhranie (DEC-14). | človek |
| N-3 | `implementation-context.yaml`: do `realizes_requirements` pri WP-IntegraciaOTA doplniť R-RESTAPIRozhranie (väzbu gap G5 na WP ukazuje gap-analysis; väzbu Requirementu na WP treba potvrdiť). | človek |
| N-4 | API kľúče sa nastavujú konfiguráciou pri spustení a neukladajú sa do repozitára; správa kľúčov nie je funkciou systému. | človek |
| N-5 | BPC01 ukazuje prístup Prijatia rezervácie k Stavu izby; príjem z OTA ho nečíta (DEC-5, DEC-17). Potvrdiť, že prístup patrí ručnej práci recepčného. | vlastník Requirementu |
| N-6 | BP-PrijatieRezervacie: `outcome` doplniť o „z objednávky OTA vznikla rezervácia v stave Rezervovana“. | vlastník Requirementu |

Dôsledky schváleného rozsahu, ktoré má poznať contract (nie sú otázky):
- `do` je posledný deň obsadenia, nie deň odchodu (DO-ZaznamRezervacie). Rezervácia začínajúca v deň `do` inej rezervácie tej istej izby sa zamietne (BR-056).
- Zrušenie sa neposkytuje (DEC-4), rezervácia z OTA teda cez toto rozhranie izbu neuvoľní.

Audit: ukladá sa kanál, číslo objednávky a čas prijatia (QR-023). Ďalší audit ani log zamietnutých volaní specification neurčuje.
Reuse: nič sa nepreberá; ABB-07 a SBB-08 sú iba kandidáti, owner, verzia a maturity sú UNKNOWN.

## 5. User stories (proposed)

### US-021 Odoslanie rezervácie
Ako OTA kanál chcem odoslať rezerváciu hotelu, aby ju nebolo treba prepisovať ručne.
- Business Actor: ACT-OTA; Process: BP-PrijatieRezervacie; Service: AS-RESTAPISluzba; Interakcie: INT-016, INT-017
- Data Objects: DO-ExternaObjednavka, DO-ZaznamRezervacie, DO-ProfilHosta
- Rules: BR-054, BR-055, BR-056, BR-058; QR-021, QR-023

### US-022 Opakované doručenie a nedostupnosť
Ako OTA kanál chcem bezpečne zopakovať odoslanie, aby nevznikla duplicitná rezervácia.
- Business Actor: ACT-OTA; Process: BP-PrijatieRezervacie; Service: AS-RESTAPISluzba; Interakcie: INT-016, INT-017
- Data Objects: DO-ExternaObjednavka, DO-ZaznamRezervacie
- Rules: BR-057, BR-058; QR-022

### US-023 Čítanie aktívnych cenníkov
Ako OTA kanál chcem prečítať aktívne cenníky, aby som ponúkal platné ceny.
- Business Actor: ACT-OTA; Process: BP-ZverejnenieCien; Service: AS-RESTAPISluzba; Interakcie: INT-016, INT-018
- Data Objects: DO-CennikATarify
- Rules: BR-054, BR-059; QR-021

## 6. Scenarios (proposed)

Scenáre závislé od D-2 až D-5 tu nie sú; doplnia sa po rozhodnutí.

```gherkin
Feature: Odoslanie rezervácie (US-021)

  @SC-180 @BR-055
  Scenario: Objednávka vytvorí rezerváciu
    Given izba 101 nemá rezerváciu od 10. do 12. júna budúceho roka
    When OTA kanál s platným kľúčom odošle úplnú objednávku na toto obdobie
    Then vznikne rezervácia v stave "Rezervovana"
    And kanál dostane jej identifikátor
    And recepčný ju vyhľadá podľa mena hosťa

  @SC-181 @BR-055 @QR-023
  Scenario: Rezervácia eviduje pôvod a odpoveď neobsahuje osobné údaje
    When OTA kanál odošle platnú objednávku
    Then rezervácia eviduje kanál, číslo objednávky a čas prijatia
    And odpoveď neobsahuje meno hosťa

  @SC-182 @BR-054 @QR-021
  Scenario Outline: Volanie bez platného kľúča
    Given volajúci <kluc>
    When odošle objednávku
    Then objednávka sa zamietne ako neoprávnená
    And žiadna rezervácia nevznikne

    Examples:
      | kluc                  |
      | nepredloží kľúč       |
      | predloží cudzí reťazec |

  @SC-183 @BR-055
  Scenario Outline: Neúplná alebo neplatná objednávka
    Given objednávka <chyba>
    When OTA kanál ju odošle
    Then objednávka sa zamietne ako neplatná
    And žiadna rezervácia nevznikne

    Examples:
      | chyba                                   |
      | nemá číslo objednávky                   |
      | nemá izbu                               |
      | nemá typ izby                           |
      | nemá dátum od                           |
      | nemá dátum do                           |
      | nemá meno hosťa                         |
      | má dátum do skorší ako od               |
      | začína v deň dávno pred prijatím        |
      | má číslo objednávky dlhšie ako 100 znakov |
      | má typ izby dlhší ako 100 znakov        |
      | má meno hosťa dlhšie ako 200 znakov     |
      | má izbu dlhšiu ako 10 znakov            |

  @SC-184 @BR-055
  Scenario: Jednodňová rezervácia
    When OTA kanál odošle objednávku, ktorej dátum od aj do je ten istý budúci deň
    Then vznikne rezervácia v stave "Rezervovana"

  @SC-185 @BR-056
  Scenario Outline: Prekrytie s existujúcou rezerváciou
    Given izba 101 má rezerváciu od 10. do 12. v stave <stav>
    When OTA kanál odošle inú objednávku na izbu 101 od 12. do 14.
    Then objednávka sa zamietne ako konflikt
    And žiadna rezervácia nevznikne

    Examples:
      | stav          |
      | "Rezervovana" |
      | "Ubytovana"   |

  @SC-186 @BR-056
  Scenario: Nadväzujúce obdobie
    Given izba 101 má rezerváciu od 10. do 12. v stave "Rezervovana"
    When OTA kanál odošle objednávku na izbu 101 od 13. do 14.
    Then vznikne rezervácia

  @SC-187 @BR-056
  Scenario: Odhlásená rezervácia izbu neblokuje
    Given izba 101 má na budúce dni rezerváciu v stave "Odhlasena"
    When OTA kanál odošle objednávku na izbu 101 na tie isté dni
    Then vznikne rezervácia

  @SC-188 @BR-055
  Scenario: Izba v údržbe príjem neblokuje
    Given izba 104 je v stave "VUdrzbe"
    When OTA kanál odošle platnú objednávku na izbu 104
    Then vznikne rezervácia v stave "Rezervovana"

  @SC-189 @BR-056
  Scenario: Súbežné objednávky na tú istú izbu
    Given izba 101 je v požadovanom období voľná
    When dva kanály súčasne odošlú objednávky na prekrývajúce sa obdobie
    Then uspeje práve jedna
    And druhá sa zamietne ako konflikt

  @SC-190 @BR-058
  Scenario: Kľúč sa kontroluje pred údajmi
    When volajúci bez platného kľúča odošle neúplnú objednávku
    Then objednávka sa zamietne ako neoprávnená

  @SC-191 @BR-058
  Scenario: Údaje sa kontrolujú pred prekrytím
    Given izba 101 je v požadovanom období obsadená
    When OTA kanál odošle na toto obdobie objednávku bez mena hosťa
    Then objednávka sa zamietne ako neplatná

Feature: Opakované doručenie a nedostupnosť (US-022)

  @SC-192 @BR-057 @QR-022
  Scenario: Rovnaká objednávka znova
    Given kanál už odoslal objednávku "A-1" a vznikla rezervácia
    When odošle objednávku "A-1" s rovnakým obsahom
    Then dostane tú istú rezerváciu
    And ďalšia rezervácia nevznikne

  @SC-193 @BR-057
  Scenario: Rovnaké číslo s iným obsahom
    Given kanál už odoslal objednávku "A-1"
    When odošle objednávku "A-1" s iným dátumom do
    Then objednávka sa zamietne ako konflikt
    And pôvodná rezervácia sa nezmení

  @SC-194 @BR-057
  Scenario: Rovnaké číslo objednávky od iného kanála
    Given prvý kanál odoslal objednávku "A-1"
    When druhý kanál odošle objednávku "A-1" na voľnú izbu
    Then vznikne samostatná rezervácia

  @SC-195 @BR-057 @BR-058
  Scenario: Opakované doručenie po začiatku pobytu
    Given kanál odoslal objednávku a jej dátum od je už v minulosti
    When odošle ju znova s rovnakým obsahom
    Then dostane existujúcu rezerváciu

  @SC-196 @BR-058 @QR-022
  Scenario: Nedostupná služba
    Given evidencia rezervácií je dočasne nedostupná
    When OTA kanál odošle platnú objednávku
    Then dostane informáciu, že služba je nedostupná
    And nič sa neuloží

  @SC-197 @QR-022
  Scenario: Zopakovanie po výpadku
    Given predchádzajúce odoslanie zlyhalo pre nedostupnosť služby
    When OTA kanál odošle tú istú objednávku po obnovení služby
    Then vznikne práve jedna rezervácia

Feature: Čítanie aktívnych cenníkov (US-023)

  @SC-198 @BR-059
  Scenario: Kanál číta aktívne cenníky
    Given existuje cenník v stave "Aktivny"
    When OTA kanál s platným kľúčom prečíta cenníky
    Then dostane jeho názov, obdobie a tarify
    And nedostane údaje o poslednej zmene

  @SC-199 @BR-059
  Scenario: Koncept sa neposkytuje
    Given existuje jeden cenník v stave "Aktivny" a jeden v stave "Koncept"
    When OTA kanál prečíta cenníky
    Then dostane iba aktívny cenník

  @SC-200 @BR-059
  Scenario: Žiadny aktívny cenník
    Given neexistuje cenník v stave "Aktivny"
    When OTA kanál prečíta cenníky
    Then dostane prázdny zoznam

  @SC-201 @BR-059
  Scenario: Čítanie nič nemení
    Given existuje cenník v stave "Aktivny"
    When OTA kanál ho prečíta
    Then cenník ani údaje o jeho poslednej zmene sa nezmenia

  @SC-202 @BR-054 @QR-021
  Scenario Outline: Cenníky bez platného kľúča
    Given volajúci <kluc>
    When sa pokúsi prečítať cenníky
    Then dostane informáciu, že nemá oprávnenie
    And nedostane žiadne ceny

    Examples:
      | kluc                   |
      | nepredloží kľúč        |
      | predloží cudzí reťazec |

  @SC-203 @QR-022
  Scenario: Nedostupné cenníky
    Given evidencia cenníkov je dočasne nedostupná
    When OTA kanál prečíta cenníky
    Then dostane informáciu, že služba je nedostupná

  @SC-204 @QR-021
  Scenario: Kľúč sa neposkytuje
    When OTA kanál dostane ľubovoľnú odpoveď
    Then odpoveď neobsahuje žiadny API kľúč

  @SC-205 @BR-054
  Scenario: Prihlásený pracovník hotela bez kľúča
    Given používateľ je prihlásený ako recepčný
    When sa pokúsi odoslať objednávku cez rozhranie pre OTA bez kľúča
    Then objednávka sa zamietne ako neoprávnená
```

## 7. Traceability (proposed)

G-IntegraciaSExternymiRozhraniami → R-RESTAPIRozhranie → AS-RESTAPISluzba → AC-IntegracnaBrana

| Story | Process | Interakcie | Rules / QR | Scenarios |
|---|---|---|---|---|
| US-021 | BP-PrijatieRezervacie | INT-016, INT-017 | BR-054, 055, 056, 058; QR-021, 023 | SC-180 až SC-191 |
| US-022 | BP-PrijatieRezervacie | INT-016, INT-017 | BR-057, 058; QR-022 | SC-192 až SC-197 |
| US-023 | BP-ZverejnenieCien | INT-016, INT-018 | BR-054, 059; QR-021, 022 | SC-198 až SC-205 |

Contract a testy: zatiaľ neexistujú.

| Rule / QR | Scenarios |
|---|---|
| BR-054 | SC-182, 202, 205 |
| BR-055 | SC-180, 181, 183, 184, 188 |
| BR-056 | SC-185, 186, 187, 189 |
| BR-057 | SC-192 až 195 |
| BR-058 | SC-190, 191, 195, 196 |
| BR-059 | SC-198 až 201 |
| QR-021 | SC-182, 202, 204 |
| QR-022 | SC-192, 196, 197, 203 |
| QR-023 | SC-181 |

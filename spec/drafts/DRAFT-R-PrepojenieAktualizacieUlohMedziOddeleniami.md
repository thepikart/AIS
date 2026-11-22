> ZAPRACOVANÉ: DEC-1 (A) a DEC-2 (A) sú rozhodnuté v requirements.yaml; glossary (Oddelenie), traceability, interakcie, BP a technology-context sú v spec. Nahrádza ho DRAFT-R-PrepojenieAktualizacieUlohMedziOddeleniami-v2.md. Nepoužíva sa ako vstup.

# DRAFT – R-PrepojenieAktualizacieUlohMedziOddeleniami

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.4.0 (manifest `status: draft`), architektonický baseline B-01.
Autor: AI. Zapracovanie do autoritatívnych súborov a manifestu vykoná človek.

## 1. Pochopenie úlohy
Skontrolovať, čo pre R-PrepojenieAktualizacieUlohMedziOddeleniami v spec chýba, a pripraviť iba draft chýbajúcich textových doplnení, zoznam otázok a DECISION REQUIRED pre časti, ktoré nemožno určiť bez človeka.

## 2. Použité vstupy a ich stav
- `spec/manifest.yaml` – spec 0.4.0, `status: draft`, baseline B-01; views `approved` (Adriana).
- Textové podklady so zápisom `approved` (schválenie som neoverovala): requirements.yaml (R-PrepojenieAktualizacieUlohMedziOddeleniami: `approved`, `reviewed_by: Flóra`; DEC-1..5 pri R-RealTimeAktualizaciaUloh), components.yaml, service-realization.yaml, actors-processes.yaml, interactions.yaml, data-objects.yaml, lifecycles.yaml, business-rules.yaml, quality-requirements.yaml, glossary.md, stories US-001..US-006, technology-context.yaml, traceability.yaml, ADR-002..005, approved contract `servisne-tickety` 0.1.1 a `stav-izby` 0.1.0, architecture-context.yaml (ručný súhrn, nie export).
- **Obrázky otvorené v tejto session (B-01):** MOT, REQ, SC, ORG; skôr aj SR, AU, AST, ACO, BPC02 (rovnaký baseline). **Neotvorené – UNKNOWN:** BPC01/03/04, IS, TU, TECH.
- Pracovné návrhy a neoverené údaje nepovažujem za schválené.

## 3. Overené voči obrázkom
| # | Tvrdenie | Obrázok | Výsledok |
|---|---|---|---|
| P1 | Requirement realizuje Principle „Automatizované procesy a úlohy“, ktoré ovplyvňuje Goals Automatizácia hotelových procesov, Centralizácia údajov a úloh, Digitálny zoznam úloh a požiadaviek, Priame prepojenie oddelení | MOT | PASS (priama väzba Requirement → Goal v modeli nie je) |
| P2 | AS „Správa úloh a požiadaviek údržby“ realizuje R-PrepojenieAktualizacieUlohMedziOddeleniami, R-RealTimeAktualizaciaUloh aj R-EvidenciaServisnychTicketov | REQ | PASS |
| P3 | Údržba a servis poskytuje AS Správa úloh a požiadaviek údržby a Servisné tickety; Hotelová aplikácia realizuje Goals Digitálny zoznam úloh a Centralizácia údajov a úloh; **Goal Priame prepojenie oddelení realizuje kolaborácia Aktuálny stav izieb** (nie AS Správa úloh) | SC | PASS; nález G4 |
| P4 | Pod driverom „Stav izieb“ je Assessment „Zlá komunikácia s recepciou“, ktorý vedie ku Goalu Priame prepojenie oddelení (rationale Requirementu ho cituje) | MOT | PASS; nález G4 |
| P5 | Organization view neobsahuje oddelenia Recepcia ani Údržba (iba Vývoj a technológie, Predaj a marketing, Financie); Recepcia a Údržba sú v MOT iba Stakeholders | ORG, MOT | PASS; nález G2 |
| P6 | Recepčný je priradený k Zaevidovaniu požiadavky, Pracovník údržby k Vykonaniu údržby a Aktualizácii stavu izby | BPC02 | PASS |

## 4. Kontrola povinného kontextu
| Položka | Stav |
|---|---|
| Goal | nepriamo cez Principle, 4 Goals v `source_goals` (P1) |
| Requirement | je, `approved`; text: „Systém musí zabezpečiť prepojenie aktualizácie úloh medzi oddeleniami.“ (jedna veta, bez významu „prepojenie“, „aktualizácia úloh“, „oddelenia“) |
| Actor / Role | owner ACT-PracovnikUdrzby; ďalšie actors nie sú určení |
| Business Process / Service | BP-VykonanieUdrzby a BS-ServisAUdrzbaIzieb existujú; k tomuto Requirementu nie sú viazané (`actors-processes.yaml` ho neuvádza) |
| Service Realization | riadok BS-ServisAUdrzbaIzieb uvádza Requirement (service-realization.yaml); AS-SpravaUlohAPoziadaviekUdrzby poskytuje AC-UdrzbaAServis |
| Application Structure | AC-UdrzbaAServis: `allowed_dependencies: []`; components.yaml uvádza Requirement |
| Integrácia | INT-001, INT-002 (synchronous REST); Requirement v nich uvedený nie je |
| Data Objects | DO-UdrzbovaPoziadavka, DO-StavIzby; nový Data Object nie je navrhnutý |
| Rules / lifecycle | BR-001..BR-011, LC-DO-UdrzbovaPoziadavka, LC-DO-StavIzby; žiadne pravidlo nie je viazané na tento Requirement |
| Quality / security | QR-001, QR-002 (tickety), QR-003, QR-004 (stav izby), QR-005 (viditeľnosť zmeny ticketu); žiadny QR pre tento Requirement |
| Scenarios | `acceptance_scenarios: []`; žiadna story |
| ADR | ADR-002/003/004 (tickety), ADR-005 (stav izby); pre tento Requirement žiadny |
| Technology / deployment | not applicable pre tento Requirement nie je zapísané |
| Traceability | `R-PrepojenieAktualizacieUlohMedziOddeleniami` nie je v traceability.yaml (okrem zmienky v DEC-3 pri R-RealTimeAktualizaciaUloh v requirements.yaml) |
| Reuse catalog / GAP Analysis | reuse-catalog bez kandidátov, GAP Analysis NOT YET PERFORMED; Requirement sa na ne neodvoláva |

## 5. Existujúce pokrytie možných významov
| Možný význam „prepojenie aktualizácie úloh medzi oddeleniami“ | Už pokrýva | Scenarios |
|---|---|---|
| Recepcia zaeviduje požiadavku a údržba ju vidí | R-EvidenciaServisnychTicketov, R-RealTimeAktualizaciaUloh (QR-005) | SC-001, SC-014, SC-034 |
| Údržba zmení stav ticketu a recepcia ho vidí | R-EvidenciaServisnychTicketov, R-RealTimeAktualizaciaUloh | SC-007, SC-033, SC-035 |
| Údržba zaznamená stav izby a recepcia ho vidí | R-AutomatickaAktualizaciaStavuIzby (QR-003) | SC-020, SC-021, SC-030 |
| Zmena stavu ticketu mení stav izby | rozhodnuté **nie** (BR-007, DEC-1 pri R-AutomatickaAktualizaciaStavuIzby) | SC-024 |
| Recepcia mení stav ticketu / úlohy | zakázané (BR-001) | SC-005 |
| Aktívne oznámenie zmeny druhému oddeleniu (push, notifikácia) | rozhodnuté **nie** pre tickety (DEC-2 pri R-RealTimeAktualizaciaUloh, QR-005) a stav izby (ADR-005) | – |
| Iné oddelenia než Recepcia a Údržba | nie je určené | – |

## 6. Chýbajúce informácie a rozpory
| # | Nález | Blokuje |
|---|---|---|
| G1 | „Prepojenie aktualizácie úloh medzi oddeleniami“ nemá význam. Všetky samoobslužné interpretácie (tabuľka v časti 5) pokrývajú už schválené Requirementy a scenáre; nie je jasné, čo tento Requirement pridáva. R-RealTimeAktualizaciaUloh (DEC-3) ho vyčlenil „riešiť samostatne“, ale bez určenia obsahu. | DEC-1: stories, rules, scenarios, QR, contract |
| G2 | „Oddelenia“ nie sú určené: Organization view ich nepozná (Recepcia, Údržba sú len Stakeholders v MOT), v spec sú iba actors ACT-Recepcny a ACT-PracovnikUdrzby. Nie je určené, ktoré oddelenia/actors sa prepájajú, ani smer (jedným smerom, alebo oboma). | DEC-2: actors, rights, scenarios |
| G3 | Ak je prepojenie obojsmerné (recepcia aktualizuje úlohy), kolidovalo by s BR-001 (recepčný nemení stav ticketu); nové právo by vyžadovalo rule, lifecycle a approved contract change. | DEC-2 |
| G4 | V modeli Goal Priame prepojenie oddelení realizuje Aktuálny stav izieb (SC) a Assessment „Zlá komunikácia s recepciou“ je pod driverom Stav izieb (MOT), no Requirement viaže iba AS-SpravaUlohAPoziadaviekUdrzby (úlohy). Rationale (komunikácia s recepciou) môže smerovať aj ku stavu izby, ktorý rieši R-AutomatickaAktualizaciaStavuIzby. Nepredpokladám, ktorý z nich je zámer. | DEC-1 |
| G5 | Requirement je realizovaný rovnakou AS a Principle ako R-RealTimeAktualizaciaUloh a R-EvidenciaServisnychTicketov; môže ísť o prekryv alebo o duplicitu v modeli. | DEC-1 |
| G6 | `acceptance_scenarios: []`, bez stories, pravidiel, QR a trás v traceability.yaml. | nič – drafty nižšie |
| G7 | BP-VykonanieUdrzby (`requirements`) a INT-001/INT-002 (`requirements`) neuvádzajú Requirement, hoci ho uvádzajú components.yaml a service-realization.yaml. | nič – na vedomie |
| G8 | `source_goals` majú 4 Goals, model realizuje Principle (v architecture-context.yaml otvorená otázka „potvrdiť zámer“). | nič – na vedomie majiteľa |
| G9 | Technology a deployable Artifact not applicable nie je zapísané; platí iba, ak nevznikne nové správanie mimo ADR-002/003/004. | závisí od DEC-1 |

## 7. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-PrepojenieAktualizacieUlohMedziOddeleniami"
  specification_baseline: "0.4.0"
  reason: "Doplniť chýbajúce stories, rules, scenarios a traceability a pripraviť otázky pred DESIGN_CONTRACT"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh", "G-PriamePrepojenieOddeleni"]
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]   # ďalšie podlieha DEC-2
    business_processes: ["BP-VykonanieUdrzby"]               # návrh na potvrdenie
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-SpravaUlohAPoziadaviekUdrzby"]
    application_components: ["AC-UdrzbaAServis"]
    interfaces_contracts: ["INT-001", "INT-002"]   # approved contracty sa nemenia; nový podlieha DEC-1
    data_objects: ["DO-UdrzbovaPoziadavka"]         # DO-StavIzby podlieha DEC-1 (G4)
    technology_elements: []                          # G9
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004"]
    scenarios: []                                    # žiadne nové; pozri 8.2
    tests: []
  open_questions: ["DEC-1", "DEC-2"]
```

## 8. Navrhovaný výstup (proposed)

### 8.1 Nezávislé drafty
**Návrh traceability (proposed riadky):**
- G-AutomatizaciaHotelovychProcesov, G-CentralizaciaUdajovAUloh, G-DigitalnyZoznamUloh, G-PriamePrepojenieOddeleni → R-PrepojenieAktualizacieUlohMedziOddeleniami („Goal spresnený Requirementom“, nepriamo cez PRC-AutomatizovaneProcesyAUlohy; MOT, overené).
- R-PrepojenieAktualizacieUlohMedziOddeleniami → AS-SpravaUlohAPoziadaviekUdrzby (REQ, overené).
- Väzby na BP, INT, DO, QR, scenarios, ADR až po DEC-1 a DEC-2.

**Doplnenie ostatných súborov (rozhodne človek):** `requirements` pri BP-VykonanieUdrzby a pri INT-001/INT-002 (G7). Žiadna zmena manifestu.

**Glossary (návrh):** po DEC-2 doplniť pojem „oddelenie“ (ktoré oddelenia a ktoré actors); bez DEC-2 sa neurčuje.

### 8.2 Nenavrhované
Stories, scenarios, rules, QR, lifecycle, Data Object, contract ani ADR sa nenavrhujú. Každý návrh by buď duplikoval schválené scenáre (tabuľka v časti 5), alebo vymýšľal správanie, ktoré spec neurčuje. Návrh akceptačných scenárov je možný až po DEC-1.

## 9. Validation results
- PASS: ID R-PrepojenieAktualizacieUlohMedziOddeleniami, AS-SpravaUlohAPoziadaviekUdrzby, AC-UdrzbaAServis, INT-001, INT-002, DO-UdrzbovaPoziadavka, DO-StavIzby, BP-VykonanieUdrzby, BS-ServisAUdrzbaIzieb, BR-001..011, QR-001..005, SC-001, 005, 007, 014, 020, 021, 024, 030, 033..035 existujú; P1–P6 voči obrázkom.
- Zaznamenané, nie opravené: G1 (nejasný obsah, možný prekryv), G4 (Goal realizuje v SC Aktuálny stav izieb), G2 (oddelenia nie sú v ORG).
- UNKNOWN: BPC01/03/04, IS, TU, TECH neotvorené.
- Otvorené: DEC-1, DEC-2.
- Not applicable (navrhujem, potvrdí človek): reuse catalog a GAP Analysis; technológia a deployable Artifact iba ak nevznikne nové správanie (G9).

## 10. Traceability summary
G-AutomatizaciaHotelovychProcesov / G-CentralizaciaUdajovAUloh / G-DigitalnyZoznamUloh / G-PriamePrepojenieOddeleni ← (Influence) PRC-AutomatizovaneProcesyAUlohy ← (Realization) R-PrepojenieAktualizacieUlohMedziOddeleniami ← (Realization) AS-SpravaUlohAPoziadaviekUdrzby ← AC-UdrzbaAServis. Vetva Requirement → Rule → Scenario → test chýba; všetky možné významy sú už pokryté inými Requirementmi (časť 5).

## 11. DECISION REQUIRED

DECISION REQUIRED

**DEC-1 – Čo Requirement pridáva (G1, G4, G5)**
Kontext: R-PrepojenieAktualizacieUlohMedziOddeleniami, baseline 0.4.0; R-EvidenciaServisnychTicketov, R-RealTimeAktualizaciaUloh (DEC-3), R-AutomatickaAktualizaciaStavuIzby; MOT, SC.
Čo specification neurčuje: aké nové správanie, nad rámec už schválených Requirementov, Requirement požaduje.
Možnosti:
A. Requirement je už splnený existujúcimi Requirementmi (tickety, viditeľnosť zmien, stav izby); pridajú sa iba traceability väzby a prípadne poznámka v requirements.yaml, bez nových scenárov, rules a contractu.
B. Requirement žiada nové správanie; človek ho opíše (napr. iný druh oznámenia druhému oddeleniu, väzba na stav izby, iný obsah „aktualizácie úlohy“). Dôsledok: nový PREPARE_SPEC pre stories, rules, scenarios; potom DESIGN_CONTRACT, prípadne ADR.
C. Requirement sa zlúči s iným, alebo zruší (zmenu Requirementov rozhoduje človek).
Odporúčanie AI: žiadne – ide o business význam.
Otázka pre človeka: Čo presne pridáva R-PrepojenieAktualizacieUlohMedziOddeleniami k už schváleným Requirementom?
Kam zapísať rozhodnutie: Requirement.

DECISION REQUIRED

**DEC-2 – Oddelenia, actors a smer prepojenia (G2, G3)**
Kontext: ACT-Recepcny, ACT-PracovnikUdrzby, BR-001, BR-002, ORG, MOT; závisí od DEC-1 B alebo C.
Čo specification neurčuje: ktoré oddelenia sa prepájajú (Recepcia a Údržba, alebo aj iné), ktorí Business Actors ich zastupujú a či je prepojenie jednosmerné, alebo obojsmerné (recepčný by mohol aktualizovať úlohu).
Možnosti:
A. Recepcia a Údržba (ACT-Recepcny, ACT-PracovnikUdrzby), práva podľa BR-001/BR-002 bez zmeny. Dôsledok: žiadne nové oprávnenia.
B. Obojsmerné prepojenie s novými právami recepčného. Dôsledok: nové rules, zmena lifecycle a approved contractu (compatibility = ľudské rozhodnutie).
C. Aj iné oddelenia (špecifikuje človek).
Odporúčanie AI: žiadne.
Otázka pre človeka: Ktoré oddelenia a actors prepája tento Requirement a akým smerom?
Kam zapísať rozhodnutie: Requirement + Rule (a Glossary pre „oddelenie“).

Po položení otázok nevytváram contract ani code závislý od odpovedí.

## 12. ADR
Žiadny nový ADR sa nepripravuje. Pri DEC-1 B alebo DEC-2 B/C môže byť potrebný draft ADR (hranica, komunikačný štýl, compatibility). ADR-002..005 nemením. Návrh zmeny manifestu: žiadny (draft je v `spec/drafts/` ako working).

# DRAFT v2 – R-PrepojenieAktualizacieUlohMedziOddeleniami

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.4.0 (manifest `status: draft`), architektonický baseline B-01.
Autor: AI. Zapracovanie vykoná človek. Nahrádza v1 (`DRAFT-R-PrepojenieAktualizacieUlohMedziOddeleniami.md`), ktorého DEC-1 a DEC-2 sú už rozhodnuté (requirements.yaml, variant A oboch).

## 1. Pochopenie úlohy
Skontrolovať, čo pre R-PrepojenieAktualizacieUlohMedziOddeleniami zostáva po DEC-1 (A) a DEC-2 (A), a pripraviť iba draft chýbajúcich textových doplnení a otázky.

## 2. Použité vstupy a ich stav
`spec/manifest.yaml` (0.4.0, `draft`, B-01; views `approved`, Adriana); requirements.yaml (Requirement `approved`, `reviewed_by: Flóra`, DEC-1/DEC-2, scope_notes), glossary.md (Oddelenie), actors-processes.yaml, interactions.yaml, service-realization.yaml, components.yaml, technology-context.yaml, traceability.yaml, business-rules.yaml, quality-requirements.yaml, stories US-001..US-006 a features, tests (iba na overenie existencie testov scenárov), ADR-002..005. Schválenie textov som neoverovala, preberám zápis. Obrázky otvorené v tejto session (B-01): MOT, REQ, SC, ORG, SR, AU, AST, ACO, BPC02; **neotvorené – UNKNOWN:** BPC01/03/04, IS, TU, TECH. Pracovné návrhy a neoverené údaje nepovažujem za schválené.

## 3. Overené voči obrázkom a textu
| # | Tvrdenie | Zdroj | Výsledok |
|---|---|---|---|
| P1 | Requirement realizuje Principle, ktoré ovplyvňuje 4 Goals v `source_goals`; priama väzba na Goal v modeli nie je | MOT | PASS |
| P2 | AS Správa úloh a požiadaviek údržby realizuje Requirement; AS Servisné tickety ani AS Real-time stav izieb ho v REQ nerealizuje | REQ | PASS (nález N1) |
| P3 | V SC realizuje Goal Priame prepojenie oddelení kolaborácia Aktuálny stav izieb | SC | PASS; zaznamenané v scope_notes |
| P4 | Recepcia a Údržba nie sú v ORG oddeleniami; „Oddelenie“ určuje glossary (Recepcia = ACT-Recepcny, Údržba = ACT-PracovnikUdrzby) | ORG, glossary.md | PASS; význam je textový (DEC-2), nie z modelu |
| P5 | Všetkých 9 scenárov z `acceptance_scenarios` existuje vo features a má acceptance test | features, tests | PASS: SC-001, 007 (US-001) a 014 (US-002) → `test_akceptacia.py`; SC-020, 021, 030 (US-003/004) → `test_stav_izby_akceptacia.py`; SC-033..035 (US-005/006) → `test_real_time_uloh_akceptacia.py` |

## 4. Kontrola povinného kontextu po DEC-1, DEC-2
| Položka | Stav |
|---|---|
| Goal, Requirement | rozsah určený: prepojenie Recepcia ↔ Údržba cez existujúce Requirementy; nové správanie nevzniká |
| Actors, process, service | ACT-Recepcny, ACT-PracovnikUdrzby; BP-VykonanieUdrzby (`requirements` doplnené); BS-ServisAUdrzbaIzieb |
| Service Realization, Application Structure | AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis; `allowed_dependencies: []` bez zmeny |
| Integrácia | INT-001, INT-002 (`requirements` doplnené); synchronous REST |
| Data Objects, rules, lifecycle | DO-UdrzbovaPoziadavka; BR-001, BR-002 bez zmeny; nové rules sa nepridávajú (scope_notes) |
| Quality | QR-003, QR-005 viazané v traceability |
| Scenarios | 9 existujúcich scenárov uvedených v `acceptance_scenarios`; nové sa nevytvárajú (DEC-1) |
| Contract / code | bez zmeny (DEC-1); approved `servisne-tickety` aj `stav-izby` ostávajú |
| ADR, technology | nový ADR nevzniká; technológia ako ADR-004 (technology-context.yaml) |
| Traceability | Goals, AS, BP, INT-001/002, DO, QR-003, QR-005 a 9 scenárov → Requirement doplnené |

## 5. Nálezy
| # | Nález | Blokuje |
|---|---|---|
| N1 | `acceptance_scenarios` obsahuje SC-020, SC-021, SC-030 (stav izby; INT-003/INT-004, AS-RealTimeStavIzieb, BP-AktualizaciaStavuIzby, DO-StavIzby, QR-003), ale Requirement ani traceability tento reťazec nevedie: `realized_by` je iba AS-SpravaUlohAPoziadaviekUdrzby, INT-003/INT-004, BP-AktualizaciaStavuIzby a `requirements` pri nich Requirement neuvádzajú. Pri R-RealTimeAktualizaciaUloh sa obdobný rozdiel zapísal ako DEC-4 (A). | nič – DEC-3 |
| N2 | Tickety scenáre SC-001, SC-007 používajú INT-001 / AS-ServisneTickety, no `realized_by` ho neobsahuje (pri R-RealTimeAktualizaciaUloh bol AS-ServisneTickety doplnený). | nič – DEC-3 |
| N3 | traceability.yaml nemá riadky Requirement → BR-001, BR-002, ADR-002/003/004 (R-EvidenciaServisnychTicketov a R-RealTimeAktualizaciaUloh ich majú). | nič |
| N4 | Pri DEC-1 (A) nie sú nové scenáre: pozitívne a negatívne príklady pre prepojenie sú už v SC-005, SC-009, SC-016, SC-017, SC-022, SC-029, SC-031, SC-032 (iné Requirementy). Požiadavka „relevantný negatívny príklad“ (AGENTS §12) je tak pokrytá cudzími scenármi. | nič, na vedomie |
| N5 | Technology/deployable Artifact not applicable je zapísané (technology-context.yaml, scope_notes). | – |
| N6 | `source_goals` sú nepriame cez Principle (MOT; otvorená otázka „potvrdiť zámer“ v architecture-context.yaml). | nič, na vedomie |

## 6. Navrhovaný výstup (proposed)
**Návrh traceability (riadky na zápis človekom):** R-PrepojenieAktualizacieUlohMedziOddeleniami → BR-001, BR-002 („Requirement je spresnený business rule“); → ADR-002, ADR-003, ADR-004 (podľa vzoru R-EvidenciaServisnychTicketov); pri DEC-3 (A) ďalej → AS-ServisneTickety, AS-RealTimeStavIzieb, INT-003, INT-004, BP-AktualizaciaStavuIzby, DO-StavIzby, QR-004, SC-024 (iba po rozhodnutí).
**Nové stories, scenarios, rules, QR, lifecycle, Data Object, contract, ADR:** nenavrhujú sa (DEC-1 A, scope_notes).

## 7. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-PrepojenieAktualizacieUlohMedziOddeleniami"
  specification_baseline: "0.4.0"
  reason: "Skontrolovať konzistenciu po DEC-1/DEC-2 a pripraviť otázku k traceability"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh", "G-PriamePrepojenieOddeleni"]
    actors_roles: ["ACT-Recepcny", "ACT-PracovnikUdrzby"]
    business_processes: ["BP-VykonanieUdrzby", "BP-AktualizaciaStavuIzby (N1)"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-SpravaUlohAPoziadaviekUdrzby", "AS-ServisneTickety (N2)", "AS-RealTimeStavIzieb (N1)"]
    application_components: ["AC-UdrzbaAServis"]
    interfaces_contracts: ["INT-001", "INT-002", "INT-003 (N1)", "INT-004 (N1)"]   # approved contracty sa nemenia
    data_objects: ["DO-UdrzbovaPoziadavka", "DO-StavIzby (N1)"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004", "ADR-005"]
    scenarios: ["SC-001", "SC-007", "SC-014", "SC-020", "SC-021", "SC-030", "SC-033", "SC-034", "SC-035"]
    tests: ["tests/test_akceptacia.py", "tests/test_stav_izby_akceptacia.py", "tests/test_real_time_uloh_akceptacia.py"]
  open_questions: ["DEC-3"]
```

## 8. Validation results
- PASS: všetky ID z `acceptance_scenarios` existujú vo features; každý scenár má acceptance test (P5); väzby Requirementu na AS, BP, INT-001/002, DO, QR-003, QR-005 sú v traceability a zhodujú sa s requirements.yaml, components.yaml, service-realization.yaml, interactions.yaml a actors-processes.yaml; P1–P4 voči obrázkom a textu.
- Zaznamenané, nie opravené: N1, N2 (nesúlad `realized_by` a traceability s `acceptance_scenarios`), P3 (SC pripisuje Goal inej kolaborácii).
- UNKNOWN: BPC01/03/04, IS, TU, TECH neotvorené.
- Otvorené: DEC-3.
- Not applicable (zapísané): technológia, deployable Artifact, nový ADR; reuse catalog a GAP Analysis – potvrdí človek.

## 9. Traceability summary
Goals ← (cez PRC) R-PrepojenieAktualizacieUlohMedziOddeleniami → AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis; → BP-VykonanieUdrzby; → INT-001, INT-002; → DO-UdrzbovaPoziadavka; → QR-003, QR-005; → 9 existujúcich scenárov → existujúce acceptance testy. Reťazec cez stav izby (AS-RealTimeStavIzieb, INT-003/004, BP-AktualizaciaStavuIzby, DO-StavIzby) chýba (N1); BR-001/BR-002 a ADR väzby chýbajú (N3).

## 10. DECISION REQUIRED

DECISION REQUIRED

**DEC-3 – Reťazec cez stav izby a AS-ServisneTickety v traceability a `realized_by` (N1, N2)**
Kontext: R-PrepojenieAktualizacieUlohMedziOddeleniami, baseline 0.4.0, DEC-1 (A), DEC-2 (A); `acceptance_scenarios` SC-020, 021, 030 (stav izby) a SC-001, 007 (INT-001).
Čo specification neurčuje: či sa prvky stavu izby (AS-RealTimeStavIzieb, INT-003, INT-004, BP-AktualizaciaStavuIzby, DO-StavIzby, QR-004) a AS-ServisneTickety zapíšu k Requirementu, alebo sa scenáre stavu izby považujú za pokrytie nepriamo cez R-AutomatickaAktualizaciaStavuIzby.
Možnosti:
A. Doplniť do `realized_by`, traceability a `requirements` pri BP-AktualizaciaStavuIzby, INT-003, INT-004 a DO-StavIzby (vrátane AS-ServisneTickety). Dôsledok: konzistentné s `acceptance_scenarios`; model REQ tieto väzby nezobrazuje, ide o prijatý rozdiel ako pri DEC-4 v R-RealTimeAktualizaciaUloh.
B. Ponechať `realized_by` bez zmeny a scenáre stavu izby uviesť iba ako pokrytie cez R-AutomatickaAktualizaciaStavuIzby (poznámka). Dôsledok: kratší reťazec, scenáre bez priamej väzby na AS.
Odporúčanie AI: žiadne.
Otázka pre človeka: Majú sa prvky stavu izby a AS-ServisneTickety zapísať k tomuto Requirementu?
Kam zapísať rozhodnutie: Requirement (`realized_by`, DEC) + traceability.

Neblokuje contract ani code: DEC-1 (A) ich nevyžaduje.

## 11. ADR
Žiadny nový ADR; ADR-002..005 nemením. Návrh zmeny manifestu: žiadny (draft je v `spec/drafts/` ako working).

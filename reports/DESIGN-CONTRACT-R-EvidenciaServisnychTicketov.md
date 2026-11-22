> ZASTARANÉ: otvorené body v tomto dokumente uzavreli ADR-003, ADR-004, contract-design-profile.yaml a data-objects.yaml. Nepoužíva sa ako vstup.

# DESIGN_CONTRACT report – R-EvidenciaServisnychTicketov (v2)

Stav: **PROPOSED – čaká na ľudské schválenie.** Nič som neschválil ani nepresunul do `approved/`.
Mode: DESIGN_CONTRACT, spec baseline 0.1.0, architektonický baseline B-01.
Nahrádza v1 tohto reportu (zastavenie kvôli prázdnemu profilu a otvoreným DEC; ten stav je prekonaný).

## 1. Čo sa oproti v1 zmenilo (zdroj odblokovania)

- `contract-design-profile.yaml`: approved (OpenAPI 3.1, kebab-case plural nouns, lowerCamelCase operationId, RFC 3339 UTC, problem-details, bez retry a idempotency key, autorizácia per operation).
- ADR-003 (Accepted): AI-RecepcneRozhranie v AC-HotelovaAplikacia pre INT-001 aj INT-002 bez API Gateway; izba sa neoveruje; `DO-StavIzby.stav` = Pripravena/VUdrzbe; audit zaznamenáva rolu; bez SLA a retencie; INT-002 pri nedostupnosti ako INT-001; AS-ServisneTickety podporuje BS-ServisAUdrzbaIzieb iba odvodene.
- QR-001 (aj pre INT-002) a QR-002 majú `status: approved`; BR a lifecycle už nemajú `status: proposed`.
- Requirement je realizovaný oboma AS (REQ view aj requirements.yaml); SC-014..017 pribudli.

## 2. Výstupy

- `spec/contracts/proposed/servisne-tickety.openapi.yaml` – 4 operácie, bez eventov (ADR-002).
- `spec/contracts/proposed/servisne-tickety.mapping.yaml` – mapovanie operácií a pokrytie scenárov a rules.

| operationId | HTTP | Role | INT / AS | Rules | DO | Scenarios |
|---|---|---|---|---|---|---|
| vytvoritServisnyTicket | POST /servisne-tickety | ACT-Recepcny | INT-001 / AS-ServisneTickety | BR-001, 003, 004 | DO-UdrzbovaPoziadavka | SC-001, 002, 008, 009, 011 |
| zobrazitServisneTickety | GET /servisne-tickety | obe | INT-001, INT-002 / obe AS | BR-001, 002 | rovnaký | SC-001, 014, 017 |
| zobrazitServisnyTicket | GET /servisne-tickety/{idTicketu} | obe | INT-001, INT-002 / obe AS | BR-001, 002 | rovnaký | SC-007 |
| zmenitStavServisnehoTicketu | POST /servisne-tickety/{idTicketu}/zmeny-stavu | ACT-PracovnikUdrzby | INT-002 / AS-SpravaUlohAPoziadaviekUdrzby | BR-001, 002, 003, 005 | rovnaký | SC-003, 004, 005, 006, 010, 012, 013, 015, 016 |

Všetky: Requirement R-EvidenciaServisnychTicketov, Component AC-UdrzbaAServis, QR-001, QR-002. Všetkých 17 SC a všetkých 5 BR je pokrytých.

## 3. Impact analysis

```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-EvidenciaServisnychTicketov"
  specification_baseline: "0.1.0"
  reason: "Navrhnúť proposed HTTP contract pre INT-001 a INT-002"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh"]
    actors_roles: ["ACT-Recepcny", "ACT-PracovnikUdrzby"]
    business_processes: ["BP-ZaevidovaniePoziadavky", "BP-VykonanieUdrzby"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-ServisneTickety", "AS-SpravaUlohAPoziadaviekUdrzby"]
    application_components: ["AC-UdrzbaAServis", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["INT-001", "INT-002", "spec/contracts/proposed/servisne-tickety.openapi.yaml"]
    data_objects: ["DO-UdrzbovaPoziadavka"]   # DO-StavIzby: žiadna operácia
    technology_elements: []                    # pozri O7
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003"]
    scenarios: ["SC-001..SC-017"]
    tests: []
  open_questions: ["O1..O7"]
```

## 4. Otvorené body pre ľudskú kontrolu (nič som nedomýšľal; nie sú blokujúce, ale musia sa uzavrieť pri schvaľovaní)

- **O1 – identifikátor ticketu.** `DO-UdrzbovaPoziadavka` nemá pole identifikátora, no operácie ho potrebujú. V contracte je `idTicketu` (read-only, generuje systém) ako **navrhnuté doplnenie**. Treba rozhodnúť o doplnení do data-objects.yaml (alebo inom spôsobe identifikácie).
- **O2 – zoznam.** Spec ani profil neurčujú filtrovanie, poradie ani stránkovanie; `zobrazitServisneTickety` ich nemá. Pri väčšom počte ticketov je odpoveď neohraničená.
- **O3 – HTTP schéma autentifikácie.** Profil hovorí iba „prihlásenie používateľa do AC-HotelovaAplikacia"; v contracte nie je definovaný `securitySchemes` (typ by bol domýšľanie). Oprávnenia sú v `x-authorization-roles` a v chybách 401/403.
- **O4 – Application Usage pre INT-001.** AU view zobrazuje AI-RecepcneRozhranie iba pri AS-SpravaUlohAPoziadaviekUdrzby; AS-ServisneTickety ↔ AI-RecepcneRozhranie v obrázku nie je a AST view nespája AC-UdrzbaAServis priamo s rozhraním (iba cez ACOL-AktualnyStavIzieb). Základom je ADR-003 (Accepted); **model nepotvrdzuje tento vzťah (UNKNOWN)**. Zmena modelu je mimo AI.
- **O5 – stav potvrdenia vstupov.** BR a lifecycle už nenesú `status`; nie je zaznamenané, kto ich potvrdil (UNKNOWN). Schválením contractu ich vlastník potvrdí.
- **O6 – návrhové konvencie mimo profilu.** Slovenské názvy (glossary) pre cesty, operationId a polia (cisloIzby, popis, nahlasil, vytvoreneKedy, stav, historiaStavov); `info.version` = `0.1.0-proposed`; zmena stavu ako POST na `…/zmeny-stavu` s `201`; jediná chyba `409` pre neplatný prechod aj prehratý súbeh (spec ich rozlišuje iba ako „zamietnutie"); položka histórie obsahuje iba `doStavu`, `kym` (rola), `kedy` (DO už neuvádza `z_stavu`); `nahlasil` je konštanta ACT-Recepcny. Profil tieto veci neurčuje.
- **O7 – technologická cesta.** Technology view zobrazuje TI-HTTPSWebRozhranie na NODE-AplikacnyServer a REST API (HTTPS) pod NGINX; ADR-003 hovorí „bez API Gateway". Base URL v spec nie je, `servers` v contracte nie je uvedené. Technology Usage view som neotvoril (UNKNOWN).
- **O8 – chýbajúce scenáre pre prvky contractu** (návrhy, nepridal som ich do .feature): 404 neexistujúci ticket; chýbajúci popis (400); neplatná hodnota `cielovyStav` (400); 503 a 401 pre čítanie (QR-001/002 sa vzťahuje na všetky volania); 403 pre rolu mimo dvoch actorov.

## 5. Approval checklist (§9)

| Podmienka | Výsledok |
|---|---|
| Operation má business dôvod a Requirement ID | PASS |
| Mapovanie na Application Service a Component | PASS (cez INT-001/002; viď O4 pre rozhranie) |
| Názvy podľa glossary | PASS (servisný ticket, stav izby, recepčný, pracovník údržby); O6 na potvrdenie |
| Pozitívne aj relevantné negatívne scenarios s pozorovateľným výsledkom | PASS pre SC-001..017; O8 pre okrajové prípady |
| Rules, invariants, lifecycle vynútiteľné/overiteľné | PASS (4 prechody, BR-005 ako 409, BR-003 histórie); O5 |
| Authentication, authorization, audit, citlivé údaje explicitné | PASS (QR-002, ADR-003 rola v audite, `sensitive_data: false`); O3 |
| Error behavior, retry/idempotency | PASS (problem-details, bez retry a idempotency key, QR-001) |
| Project policy dodržaná | PASS (OpenAPI 3.1, kebab-case plural, lowerCamelCase, RFC 3339, problem-details) |
| Breaking changes | Not applicable (nový contract; profil: zmena = ľudské rozhodnutie) |
| DECISION REQUIRED uzavreté | PASS pre blokujúce (ADR-003, profil); zostáva O1–O8 |

## 6. Validation results

- PASS: YAML syntax oboch súborov; všetkých 13 `$ref` sa rozrieši; operationId sú unikátne a lowerCamelCase; cesty sú kebab-case; mapovanie operácií je zhodné s contractom; všetky použité SC a BR existujú; pokrytie 17/17 SC a 5/5 BR.
- UNKNOWN: formálna validácia voči OpenAPI 3.1 schéme (validátor nie je k dispozícii, spustil som iba vlastné kontroly); O4, O5, O7.
- FAIL: žiadny.

## 7. DECISION REQUIRED / ADR

DECISION REQUIRED (nie blokujúce, na schválení): O1 (identifikátor ticketu → data-objects.yaml), O2 (zoznam → Contract), O3 (schéma autentifikácie → Project policy), O4 (potvrdenie vzťahu v modeli).
Nový ADR draft nepripravujem: rozhodnutia o rozhraní, identite a stave izby pokrýva Accepted ADR-003. Ak sa O3 alebo O4 rozhodne inak než ADR-003, bude vhodný nový ADR.

## 8. Traceability summary

R-EvidenciaServisnychTicketov → AS-ServisneTickety / AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis → DO-UdrzbovaPoziadavka; INT-001/INT-002 → operácie → BR-001..005, QR-001/002, SC-001..017 (podrobne v mapping.yaml). Návrh zmeny manifestu: žiadny (approved_contracts už odkazuje na `spec/contracts/approved/`).

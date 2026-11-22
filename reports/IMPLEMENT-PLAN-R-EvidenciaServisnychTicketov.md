# IMPLEMENT_CHANGE – impact analysis a generation plan (R-EvidenciaServisnychTicketov)

Stav: **PLÁN / Proposed – kód ani testy NEBOLI vytvorené** (DECISION REQUIRED, sekcia 5).
Mode: IMPLEMENT_CHANGE, spec baseline 0.1.0, architektonický baseline B-01, approved contract `servisne-tickety` 0.1.0.

## 1. Overenie vstupov

| Kontrola | Výsledok |
|---|---|
| Approved contract | PASS: `spec/contracts/approved/servisne-tickety.openapi.yaml` + `approval.yaml` (`status: approved`, version 0.1.0, spec 0.1.0, `unresolved_decisions: []`) + mapping.yaml; `proposed/` je prázdny |
| Profil | PASS: approved; `X-Role` (ACT-Recepcny / ACT-PracovnikUdrzby), chýbajúca rola 401, rola bez oprávnenia 403, testy posielajú `X-Role` |
| Component boundaries | PASS: `AC-UdrzbaAServis` – `uses_services: []`, `allowed_dependencies: []`; poskytuje AS-ServisneTickety a AS-SpravaUlohAPoziadaviekUdrzby; vlastní DO-UdrzbovaPoziadavka a DO-StavIzby; sprístupnený cez `AI-RecepcneRozhranie` v `AC-HotelovaAplikacia` (ADR-003) |
| Data Objects | PASS: `idTicketu` je už v DO (O1 uzavreté); `DO-StavIzby` sa v tejto zmene nemení |
| Application Usage / Service Realization | PASS pre SR, REQ; UNKNOWN: AU view nespája AS-ServisneTickety ↔ AI-RecepcneRozhranie (základom je ADR-003; známy bod O4) |
| Technology context | `applicable`: NODE-AplikacnyServer, NODE-DatabazovyServer, SSW-PostgreSQL, TS-HostingAplikacie, TS-DatabazovaSluzba. **Chýba:** programovací jazyk/runtime a jeho verzia, framework, spôsob uloženia (pozri DEC-I1, DEC-I2) |
| Deployment / Artifact | `deployment.yaml` prázdny; zadanie deployable Artifact nežiada (D-HotelovaAplikaciaVPrevadzke je v WP, ale nie v zadaní) – not applicable potvrdí človek |
| GAP Analysis | NOT YET PERFORMED; Requirement je approved a gap ho nezdôvodňuje → neblokuje |
| ADR | ADR-002, ADR-003 Accepted |

Poznámky k approved contractu (nemením ho): popisy `IdTicketu` a `ServisnyTicket.idTicketu` ešte odkazujú na „otvorený bod O1 v reporte" (O1 je medzitým uzavreté v data-objects.yaml); contract nedeklaruje hlavičku `X-Role` (riadi ju profil). Je to kozmetické a prípadná úprava je nová verzia contractu, ktorú rozhoduje človek.

## 2. Impact analysis

```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-EvidenciaServisnychTicketov"
  specification_baseline: "0.1.0"
  reason: "Candidate implementácia approved contractu servisne-tickety 0.1.0"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh"]
    actors_roles: ["ACT-Recepcny", "ACT-PracovnikUdrzby"]
    business_processes: ["BP-ZaevidovaniePoziadavky", "BP-VykonanieUdrzby"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-ServisneTickety", "AS-SpravaUlohAPoziadaviekUdrzby"]
    application_components: ["AC-UdrzbaAServis", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["servisne-tickety 0.1.0", "INT-001", "INT-002", "AI-RecepcneRozhranie"]
    data_objects: ["DO-UdrzbovaPoziadavka"]
    technology_elements: ["NODE-AplikacnyServer", "TS-HostingAplikacie"]   # SSW-PostgreSQL / TS-DatabazovaSluzba podľa DEC-I2
    work_packages_deliverables: ["WP-NasadenieHotelovejAplikacie", "D-ApiServisneTickety"]
    decisions: ["ADR-002", "ADR-003"]
    scenarios: ["SC-001..SC-017"]
    tests: ["viď sekcia 4"]
  open_questions: ["DEC-I1", "DEC-I2", "DEC-I3"]
```

## 3. Generation plan po súboroch

Názvy a prípony sú orientačné; konečné závisia od DEC-I1. Pri generovaní vznikne iba toto, nič navyše.

| # | Súbor (src/) | Zodpovednosť | Mapovanie |
|---|---|---|---|
| 1 | `udrzba-a-servis/domena/servisny-ticket` | Entita DO-UdrzbovaPoziadavka, stavy a povolené prechody (Nahlasena→Prijata→Vykonavana→Vyriesena), záznam `historiaStavov` (len pridávanie), tvorba v stave Nahlasena | LC-DO-UdrzbovaPoziadavka, BR-003, BR-004 |
| 2 | `udrzba-a-servis/aplikacia/servisne-tickety` | Use cases: vytvoriť, zobraziť, zoznam, zmeniť stav; autorizácia podľa role; atomický prechod (prvý uspeje) | AS-ServisneTickety, AS-SpravaUlohAPoziadaviekUdrzby, BR-001, BR-002, BR-005, QR-002 |
| 3 | `udrzba-a-servis/port/uloziste-ticketov` + adaptér | Rozhranie úložiska (podľa DEC-I2) | DO-UdrzbovaPoziadavka, QR-001 (zlyhanie → 503) |
| 4 | `hotelova-aplikacia/recepcne-rozhranie` | HTTP vrstva: 4 operácie z contractu, čítanie `X-Role`, problem-details, mapovanie chýb na 400/401/403/404/409/503 | AI-RecepcneRozhranie, INT-001, INT-002, ADR-002/003 |
| 5 | `config/` | Iba ak je potrebná (port, adresa); spec ich neurčuje → bez konfigurácie, kým nebude potreba | – |

Pravidlá: `udrzba-a-servis` nesmie importovať z `hotelova-aplikacia` ani z iných komponentov (allowed_dependencies = []); `hotelova-aplikacia` volá iba aplikačné API `udrzba-a-servis` (zloženie AC-HotelovaAplikacia ⊃ AC-UdrzbaAServis). Žiadne UML ani DB návrh (AGENTS §10). Žiadna tretia strana bez schválenia.

## 4. Plán testov (tests/) – mapovanie na scenarios

- **Contract testy** (podľa openapi, `X-Role` v každom volaní): operácie × odpovede 200/201/400/401/403/404/409/503; tvar `ServisnyTicket`, RFC 3339 UTC, `application/problem+json`.
- **Acceptance testy** (1 test = 1 scenár):

| Scenár | Test |
|---|---|
| SC-001 | vytvorenie → 201, stav Nahlasena, ticket je v zozname |
| SC-002 | bez `cisloIzby` → 400, ticket nevznikol |
| SC-003, 006, 013 | prechody Nahlasena→Prijata, Prijata→Vykonavana, Vykonavana→Vyriesena |
| SC-004 | Nahlasena→Vyriesena → 409, stav nezmenený |
| SC-005 | recepčný mení stav → 403 |
| SC-007 | recepčný číta ticket |
| SC-008 | dva rovnaké tickety (BR-004) |
| SC-009 | pracovník údržby vytvára → 403 |
| SC-010 | `historiaStavov` obsahuje `doStavu`, `kym`, `kedy` (a záznam o vzniku) |
| SC-011, 016 | zlyhanie úložiska → 503, stav nezmenený |
| SC-012 | súbežné prevzatie → práve jeden uspeje, druhý 409 |
| SC-014 | zoznam pre pracovníka údržby |
| SC-015 | zmena z Vyriesena → 409 |
| SC-017 | chýba `X-Role` → 401 |

- **Unit testy**: lifecycle (všetky neplatné prechody), neupraviteľnosť histórie (BR-003).
- **Quality gates**: všetky testy, kontrola zhody s approved contractom, kontrola importov komponentov, traceability summary.

## 5. DECISION REQUIRED

**DEC-I1 – Implementačná technológia**
Kontext: R-EvidenciaServisnychTicketov, B-01, TECH/TU view (NODE-AplikacnyServer: Linux, Docker, NGINX; ART-HotelDb v PostgreSQL), technology-context.yaml, approved contract servisne-tickety 0.1.0.
Spec neurčuje programovací jazyk/runtime, jeho verziu, framework ani nástroj na testy.
A. Jazyk X so štandardnou knižnicou (bez tretích strán) – najmenej schvaľovaných dependency; vy určíte jazyk a minimálnu verziu.
B. Jazyk X s frameworkom – rýchlejšie, ale pridáva dependency (vyžaduje schválenie a pravdepodobne ADR).
Odporúčanie AI (nezáväzné): A. Na tomto stroji je dostupný Python 3.14 a Node 24; ide o stav prostredia, nie schválený constraint.
Otázka: Aký jazyk, minimálna verzia a prípadný framework platia pre candidate code a testy?
Zapísať: Project policy | ADR (technologická dependency, §13).

**DEC-I2 – Úložisko ticketov**
Kontext: DO-UdrzbovaPoziadavka sa podľa IS/TECH spája s ART-HotelDb (SSW-PostgreSQL), no AI nesmie navrhovať databázovú schému (AGENTS §10).
A. Úložisko za portom, v candidate zmene iba in-memory; PostgreSQL adaptér a schéma neskôr podľa vašej schémy (dáta sa po reštarte stratia).
B. PostgreSQL adaptér hneď – treba od vás schému/migráciu, pripojenie a ovládač (dependency).
Odporúčanie AI (nezáväzné): A.
Otázka: Má candidate zmena zahŕňať trvalé úložisko v PostgreSQL, alebo stačí port s in-memory implementáciou?
Zapísať: Requirement/Contract | ADR | Project policy.

**DEC-I3 – Potvrdenie interpretácie (návrh predvolenej hodnoty, bez blokovania po odpovedi)**
Contract a profil neurčujú: (a) neznáma hodnota `X-Role` – navrhujem 403 (rola bez oprávnenia); (b) poradie kontrol – 401 → 403 → 400 → 404 → 409; (c) `idTicketu` ako neprehľadný reťazec generovaný systémom.
Otázka: Potvrdzujete a)–c), alebo majú byť iné?
Zapísať: Project policy | Contract (nová verzia, ak sa mení správanie).

## 6. Traceability summary (plán)

R-EvidenciaServisnychTicketov → AS-ServisneTickety / AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis (súbory 1–3) a AC-HotelovaAplikacia (súbor 4) → servisne-tickety 0.1.0 → SC-001..017 → testy (sekcia 4). ADR draft pripravím po odpovedi na DEC-I1 a DEC-I2 (technologická dependency a voľba úložiska).

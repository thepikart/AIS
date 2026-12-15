# DRAFT: Webové rozhranie a spustenie aplikácie v kontajneroch

Stav: **schválené (Adriana, 2026-12-15)**, vrátane návrhov k OQ-1 (HTTPS), OQ-2 (kontrola každých 30 sekúnd) a OQ-3 (iba vlastný počítač). Implementované. Režim: PREPARE_SPEC. Baseline: specification 0.12.0, model B-02.

## 1. Rozsah

- Webové rozhranie nad existujúcimi approved contractmi. Žiadna nová operácia, pole, rola ani business pravidlo.
- Spustenie celej aplikácie jedným príkazom `docker compose up --build`.
- Seeder ukážkových údajov a náhrady banky a portálu e-faktúr.

Mimo rozsahu, hoci to model zobrazuje (chýba Requirement alebo contract, prípadne D-2):

- databázy (PostgreSQL, hotel.db, guests.db, financial.db) a zálohovanie dát s úložiskom záloh a dokumentov,
- evidovanie spotreby a Rozhranie reštauračného systému (rola Obsluha reštaurácie; údaje vytvorí iba seeder),
- vyhodnotenie obsadenosti a výnosov (výnosový report, report.pdf, daňový výkaz) a hlásenie pobytu,
- spracovanie kartových platieb na POS termináli,
- skutočné prihlásenie a nasadenie do cloudu.

### Pokrytie Requirementov

| Requirement | Pokrytie |
|---|---|
| R-EvidenciaServisnychTicketov | UI-01, UI-02 |
| R-AutomatickaAktualizaciaStavuIzby | UI-03 |
| R-RealTimeAktualizaciaUloh | UI-01, UI-02 |
| R-PrepojenieAktualizacieUlohMedziOddeleniami | UI-01, UI-02 |
| R-InteraktivnyKalendarObsadenosti | UI-04 |
| R-KomplexneVyhladavacieMoznosti | UI-05 |
| R-NastrojNaFlexibilnuSpravuCennikov | UI-06 |
| R-AutomatickeVystavovanieFaktur | UI-07 |
| R-PrepojenieSoStatnymPortalomEFaktur | UI-08 |
| R-IntegraciaBankovychVypisov | UI-09 |
| R-RESTAPIRozhranie | bez obrazovky; API dostupné cez NGINX |
| R-CentralizovanyMonitorovaciATicketSystem | UI-10 a pravidelná kontrola dostupnosti v kontajneri monitorovanie |

## 2. Potvrdené rozhodnutia (Adriana, 2026-12-14)

| ID | Rozhodnutie |
|---|---|
| D-1 | Najprv PREPARE_SPEC, potom implementácia. |
| D-2 | Bez databázy; ukážkové údaje vytvára seeder. In-memory úložisko ostáva (ADR-004). |
| D-3 | Rola sa vyberá v zozname, iba na ukážku. |
| D-4 | Ukážkové údaje a jasne označené náhrady banky a portálu e-faktúr. |

## 3. Obrazovky

| ID | Obrazovka | Rola (X-Role) | Contract | Application Interface |
|---|---|---|---|---|
| UI-01 | Servisné tickety: zoznam, detail, nahlásenie | ACT-Recepcny | servisne-tickety | AI-RecepcneRozhranie |
| UI-02 | Servisné tickety: zoznam, detail, zmena stavu | ACT-PracovnikUdrzby | servisne-tickety | AI-RecepcneRozhranie |
| UI-03 | Stavy izieb: čítanie (obe roly), zaznamenanie (iba údržba) | ACT-Recepcny, ACT-PracovnikUdrzby | stav-izby | AI-RecepcneRozhranie |
| UI-04 | Kalendár obsadenosti, detail dňa, check-in, check-out | ACT-Recepcny | kalendar-obsadenosti | AI-RecepcneRozhranie |
| UI-05 | Vyhľadávanie rezervácií | ACT-Recepcny | vyhladavanie-rezervacii | AI-RecepcneRozhranie |
| UI-06 | Cenníky: správa (manažér), čítanie (účtovník) | ROLE-HotelovyManazer, ROLE-UctovnikFinancnyPracovnik | sprava-cennikov | AI-RecepcneRozhranie |
| UI-07 | Faktúry: zoznam, detail, vystavenie | ROLE-UctovnikFinancnyPracovnik | fakturacia | AI-RecepcneRozhranie |
| UI-08 | Odoslanie e-faktúry a stav odoslania | ROLE-UctovnikFinancnyPracovnik | e-faktury | AI-RozhranieTerminalu |
| UI-09 | Bankové transakcie: načítanie, párovanie, zrušenie párovania | ROLE-UctovnikFinancnyPracovnik | parovanie-platieb | AI-RozhranieTerminalu |
| UI-10 | IT tickety: zoznam, vytvorenie, vyriešenie | ROLE-DevOpsCloudInzinier | it-tickety | rozhranie z contractu it-tickety |

REST API pre OTA kanály (ota-rozhranie) nemá obrazovku; je dostupné cez NGINX s ukážkovým API kľúčom.

Správanie rozhrania:
- Zobrazuje iba obrazovky a akcie povolené zvolenej role. O oprávnení naďalej rozhoduje backend.
- Chybu (problem-details) zobrazí používateľovi. Bez automatického retry, push a periodického obnovovania; nový stav sa načíta pri otvorení obrazovky alebo tlačidlom Obnoviť (QR-001, QR-005).
- Texty sú po slovensky podľa glosára.

### Ukážkové údaje

Dátumy sa počítajú od dňa spustenia. Seeder vytvorí aspoň:

- servisné tickety v každom stave a izby v stave Pripravena aj VUdrzbe,
- rezerváciu pripravenú na check-in, ubytovanú na check-out a odhlásenú s konzumnými lístkami na fakturáciu,
- aktívny a neaktívny cenník s typmi izieb, ktoré zodpovedajú rezerváciám,
- vystavenú a ešte neodoslanú faktúru,
- v náhrade banky platbu, ktorá sa spáruje, aj platbu, ktorá ostane nespárovaná,
- ručný IT ticket.

## 4. User stories a scenarios (draft)

- **US-D1**: Ako člen tímu chcem spustiť aplikáciu jedným príkazom, aby som ju mohol ukázať bez ďalšej inštalácie okrem Dockera.
- **US-D2**: Ako používateľ chcem pracovať so svojimi funkciami v prehliadači.

```gherkin
Scenario: SC-D1 Spustenie s ukážkovými údajmi
  Given aplikácia ešte nebeží
  When ju člen tímu spustí jedným príkazom
  Then každá obrazovka obsahuje ukážkové údaje

Scenario: SC-D2 Funkcie podľa roly
  Given je zvolená rola pracovníka údržby
  When používateľ otvorí aplikáciu
  Then má k dispozícii servisné tickety a stavy izieb
  And nemá k dispozícii faktúry

Scenario: SC-D3 Nedostupná služba
  Given služba faktúr je nedostupná
  When účtovník otvorí faktúry
  Then dostane informáciu, že služba je dočasne nedostupná

Scenario: SC-D4 Údaje po reštarte
  Given používateľ nahlásil nový servisný ticket
  When sa aplikácia reštartuje
  Then nový ticket neexistuje
  And ukážkové údaje sú znova k dispozícii

Scenario: SC-D5 Výpadok aplikácie
  Given aplikácia neodpovedá
  When prebehne kontrola dostupnosti
  Then DevOps / Cloud inžinier vidí otvorený IT ticket o výpadku
```

## 5. Návrh ADR-013: Webové rozhranie a ukážkové nasadenie

Status: **Proposed**

**Context.** deployment.yaml uvádza deployable Artifact ako not applicable a ADR-004 ho nevytvára. Technology view zobrazuje na NODE-AplikacnyServer: Linux OS, Docker (kontajnery), NGINX (API Gateway), Monitorovací systém, HTTPS webové rozhranie a REST API (HTTPS).

**Decision (navrhované).**

| Kontajner | Obsah | Prvky modelu |
|---|---|---|
| nginx | statické webové súbory, HTTPS, presmerovanie na backend | SSW-NGINX, HTTPS webové rozhranie, TI-RESTAPIHTTPS |
| aplikacia | jeden Python proces: Recepčné rozhranie, Rozhranie terminálu, Integračná brána, seeder, náhrady | AC-HotelovaAplikacia, AC-IntegracnaBrana |
| monitorovanie | rozhranie IT ticketov a pravidelná kontrola dostupnosti | SSW-MonitorovaciSystem, TS-MonitoringSystemu |

- Monitorovanie je čo najjednoduchšie: kontajner používa rovnaký image ako aplikácia a k existujúcemu kódu pridáva iba slučku, ktorá každých 30 sekúnd pošle jednu HTTP požiadavku na každý cieľ. Ak cieľ neodpovie, vznikne IT ticket (BR-067, BR-068). Bez konfigurácie, nových operácií, health endpointov, notifikácií a histórie kontrol. Interval a protokol platia iba pre ukážku; ADR-012 ich neurčuje.

- Webové rozhranie: HTML, CSS a JavaScript bez frameworku a bez build kroku. Backend ostáva v štandardnej knižnici (ADR-004).
- HTTPS s certifikátom podpísaným samým sebou, vytvoreným pri štarte; prehliadač zobrazí upozornenie.
- Port je dostupný iba z počítača, na ktorom aplikácia beží (127.0.0.1), pretože výber roly nie je autentifikácia.
- NGINX nezapisuje parametre požiadaviek ani hlavičky do logov (QR-011: vyhľadávanie sa nezaznamenáva; QR-021: API kľúč).
- Seeder beží pri štarte v procese aplikácie (inak by in-memory údaje neboli viditeľné). Údaje sú vymyslené.
- Kód seedera, náhrad a spúšťania je oddelený od doménových komponentov a nepridáva medzi nimi závislosti.

**Consequences.**
- Po reštarte sa údaje vrátia do stavu seedera.
- Výnimka z contract-design-profile: namiesto prihlásenia používateľa sa rola vyberá v zozname (D-3). Platí iba pre ukážku.
- Odchýlky od modelu: chýba PostgreSQL, hotel.db, guests.db, financial.db (D-2); Integračná brána beží v jednom procese s aplikáciou, hoci Technology Usage view ju v Hotelovej aplikácii nezobrazuje (dôvod: spoločné in-memory údaje).
- AC-PlatobnyTerminal ani POS zariadenie sa nerealizujú; prehliadač volá Rozhranie terminálu.
- NGINX poskytuje aj webové rozhranie, hoci Technology Usage view ho zobrazuje iba pri API komunikácii Integračnej brány.
- Zariadenia hotela (PC recepcie, tablet údržby, PC kancelárie) sa k ukážke cez hotelovú sieť nepripoja (port iba na 127.0.0.1), hoci ich Technology view zobrazuje.
- Aplikácia a Integračná brána bežia v jednom kontajneri, preto ich výpadok monitorovanie zistí naraz.

**Related elements.** AC-HotelovaAplikacia, AC-IntegracnaBrana, AI-RecepcneRozhranie, AI-RozhranieTerminalu, NODE-AplikacnyServer, SSW-NGINX, SSW-MonitorovaciSystem, TS-HostingAplikacie, TS-APIKomunikacia.

## 6. Traceability a chýbajúce podklady

- UI-01 až UI-10 zobrazujú existujúce Requirementy cez ich approved contracty; mapping na Requirement, službu a komponent preberajú z mapping súborov contractov.
- Pre webové rozhranie ako celok a pre spustenie v kontajneroch **neexistuje samostatný Requirement**. Opierajú sa o Solution Concept view (AC-HotelovaAplikacia realizuje G-CentralizaciaUdajovAUloh a G-DigitalnyZoznamUloh a obsluhuje Recepciu, Údržbu, Manažment a Finančné oddelenie), o Technology view (HTTPS webové rozhranie, Docker) a o ADR-013. Nové ID sa nenavrhuje.

## 7. Zmeny schválených súborov po prijatí (vykoná sa až po schválení)

- `spec/technology/deployment.yaml`: ukážkové nasadenie podľa ADR-013.
- `spec/policies/contract-design-profile.yaml`: ukážková výnimka pre výber roly.
- `spec/manifest.yaml`: nová verzia balíka.
- `spec/traceability/traceability.yaml`: UI-01 až UI-10.

## 8. Otvorené otázky

| ID | Otázka | Návrh AI |
|---|---|---|
| OQ-1 | HTTPS s vlastným certifikátom, alebo iba HTTP na localhost? | HTTPS (zodpovedá Technology view). |
| OQ-2 | Má monitorovanie v ukážke pravidelne kontrolovať dostupnosť? ADR-012 neurčuje protokol ani interval. | Áno, každých 30 sekúnd cez HTTP. Bez kontroly by ukážka nepokryla automatický ticket (DEC-6). |
| OQ-3 | Má byť ukážka dostupná aj z iných zariadení v sieti? | Nie. Iba z vlastného počítača, lebo výber roly nie je autentifikácia. |

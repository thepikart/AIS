# GAP Analysis

Status: APPROVED

Porovnávané Plateaus:

- AS-IS: PL-ASIS (Východiskový stav)
- TO-BE: PL-TOBE (Cieľový stav – jednotný SaaS systém)
- Prechodný Plateau: PL-PRECHODNY (Prechodný stav – cloudová platforma)

## 1. Zdroj

Model `Hotelovy_system.qea` (Sparx EA):

- diagramy „Gap Analysis – Biznis vrstva“, „Gap Analysis – Aplikačná vrstva“ a „Gap Analysis – Technologická vrstva“ (matice 1–6),
- Gap prvky G1–G8 v balíku Implementation/Gap a ich relationships,
- diagram „Implementation and migration Viewpoint“ (väzby gaps na Plateaus) a väzby gaps na Work Packages.

Gap prvky majú v modeli stav `Proposed`.

## 2. Spôsob zápisu

Riadky matíc sú prvky AS-IS, stĺpce prvky TO-BE.

| Kategória | Význam |
|---|---|
| Zachované | prvok pokračuje bez zmeny |
| Upravené | prvok pokračuje so zmenou |
| Nahradené | prvok AS-IS nahrádza prvok TO-BE |
| Zaniká | prvok nemá náhradu v TO-BE |
| Nové | prvok TO-BE nemá predchodcu v AS-IS |

Prvky TO-BE sú uvedené so stabilným ID z `spec/architecture/context/architecture-context.yaml`. Názov bez ID je pomocný text, ID pre neho nie je v textových podkladoch.

## 3. Prehľad gaps

| Gap | Názov | Rozdiel | Prechod | Work Package |
|---|---|---|---|---|
| G1 | Cloudová infraštruktúra, zálohovanie a monitoring | Chýba cloudová infraštruktúra; systém beží na jednom lokálnom serveri, zálohy sú ručné a výpadky sa nesledujú. | PL-ASIS → PL-PRECHODNY | WP-CloudovaInfrastruktura |
| G2 | Centrálna databáza | Dáta sú v troch oddelených lokálnych databázach (hotel, reštaurácia, fakturácia). | PL-ASIS → PL-PRECHODNY | WP-MigraciaDat |
| G3 | Jednotná aplikácia, real-time stav izieb a servisné tickety | Chýba jednotná aplikácia pre všetky oddelenia, real-time stav izieb a digitálna evidencia požiadaviek údržby. | PL-PRECHODNY → PL-TOBE | WP-NasadenieHotelovejAplikacie |
| G4 | Integrácia reštaurácie | Reštaurácia používa samostatný systém bez prepojenia na účet hosťa. | PL-PRECHODNY → PL-TOBE | WP-IntegraciaRestauracie |
| G5 | Integrácia s OTA kanálmi | Chýba rozhranie na OTA; rezervácie a ceny sa prepisujú ručne. | PL-PRECHODNY → PL-TOBE | WP-IntegraciaOTA |
| G6 | Automatická fakturácia, e-faktúry a banka | Faktúry, e-faktúry a párovanie platieb sa robia ručne. | PL-PRECHODNY → PL-TOBE | WP-IntegraciaFakturacie |
| G7 | Elektronické hlásenie pobytu | Hlásenie pobytu štátnej správe je manuálne. | PL-PRECHODNY → PL-TOBE | WP-IntegraciaOTA |
| G8 | Zaškolenie personálu a ukončenie licencií | Personál nepozná nový systém; staré systémy a licenčné zmluvy treba ukončiť. | PL-PRECHODNY → PL-TOBE | WP-SkolenieAOdstavenie |

Stĺpec Prechod vychádza z väzieb G1–G8 na Plateaus v diagrame „Implementation and migration Viewpoint“. Stĺpec Work Package vychádza z väzieb gaps na Work Packages.

V modeli sú G1–G8 zároveň agregované pod súhrnné gaps „lokálne systémy → cloud a centrálna DB“ (G1–G3) a „chýbajúce integrácie (OTA, e-faktúry, banka, reštaurácia)“ (G4–G8). Pri G3 sa agregácia nezhoduje s diagramom: súhrnný gap patrí k prechodu PL-ASIS → PL-PRECHODNY, diagram viaže G3 na PL-PRECHODNY → PL-TOBE.

## 4. Biznis vrstva

### Matica 1: Produkty, rozhrania, biznis služby a procesy

| AS-IS | TO-BE | Kategória | Gap |
|---|---|---|---|
| Hotelový systém (produkt) | Multi-Hotel SaaS | Nahradené | G3 |
| Reštauračný systém (produkt) | Multi-Hotel SaaS | Nahradené | G4 |
| Fakturačný systém (produkt) | Multi-Hotel SaaS | Nahradené | G6 |
| Licenčné zmluvy | SaaS zmluva, SLA | Nahradené | G8 |
| Webové rozhranie hotela | Web portál | Nahradené | G3 |
| Webové rozhranie reštaurácie | Web portál | Nahradené | G4 |
| Webové rozhranie fakturácie | Web portál | Nahradené | G6 |
| Manuálna synchronizácia s OTA | Synchronizácia s externými systémami (BS-SynchronizaciaSExternymiSystemami) | Nahradené | G5 |
| Manuálna synchronizácia so štátnou správou | Synchronizácia s externými systémami (BS-SynchronizaciaSExternymiSystemami) | Nahradené | G7 |
| Správa rezervácií | Správa rezervácií (BS-SpravaRezervacii) | Upravené | G5 |
| Servis a údržba izieb | Servis a údržba izieb (BS-ServisAUdrzbaIzieb) | Upravené | G3 |
| Správa cien | Správa cien (BS-SpravaCien) | Upravené | G5 |
| Fakturácia a zúčtovanie | Fakturácia a zúčtovanie (BS-FakturaciaAZuctovanie) | Upravené | G6 |
| Správa reštauračných služieb | Správa reštauračných služieb (BS-SpravaRestauracnychSluzieb) | Upravené | G4 |
| Administrácia (proces) | – | Zaniká | neuvedený |
| – | Aktualizácia stavu izby (BP-AktualizaciaStavuIzby) | Nové | G3 |
| – | Zverejnenie cien (BP-ZverejnenieCien) | Nové | G5 |
| – | Správa hotela (BP-SpravaHotela) | Nové | G3 |

## 5. Aplikačná vrstva

### Matica 2: Aplikačné komponenty a rozhrania

| AS-IS | TO-BE | Kategória | Gap |
|---|---|---|---|
| Hotelová aplikácia | AC-HotelovaAplikacia | Upravené | G3 |
| Recepcia a rezervácie | AC-RecepciaARezervacie | Upravené | G3 |
| Údržba a servis | AC-UdrzbaAServis | Upravené | G3 |
| Manažment a cenotvorba | AC-ManazmentACenotvorba | Upravené | G5 |
| Fakturácia a účtovníctvo | AC-FakturaciaAUctovnictvo | Upravené | G6 |
| Reštauračný systém | AC-EvidenciaSpotreby | Nahradené | G4 |
| Fakturácia Spotreby | AC-FakturaciaAUctovnictvo | Nahradené | G4 |
| Evidencia Spotreby | AC-EvidenciaSpotreby | Upravené | G4 |
| Booking aplikácia | AC-BookingAplikacia | Upravené | G5 |
| Platobný terminál | AC-PlatobnyTerminal | Zachované | – |
| Booking rozhranie | – | Zaniká | G5 |
| Recepčné rozhranie | AI-RecepcneRozhranie | Zachované | – |
| Rozhranie terminálu | AI-RozhranieTerminalu | Zachované | – |
| Rozhranie reštauračného systému | AI-RozhranieRestauracnehoSystemu | Upravené | G4 |
| – | AC-IntegracnaBrana | Nové | G5 |

### Matica 3: Aplikačné služby

| AS-IS | TO-BE | Kategória | Gap |
|---|---|---|---|
| Správa rezervácií a check-in | AS-SpravaRezervaciiACheckIn | Upravené | G3 |
| Vyhľadávanie rezervácií | AS-VyhladavanieRezervacii | Zachované | – |
| Správa úloh a požiadaviek údržby | AS-SpravaUlohAPoziadaviekUdrzby | Upravené | G3 |
| Párovanie platieb | AS-ParovaniePlatieb | Upravené | G6 |
| Správa cenníkov a optimalizácia cien | AS-SpravaCennikovAOptimalizaciaCien | Upravené | G5 |
| Správa spotreby | AS-SpravaSpotreby | Upravené | G4 |
| – | AS-RealTimeStavIzieb | Nové | G3 |
| – | AS-ServisneTickety | Nové | G3 |
| – | AS-AutomatickaFakturacia | Nové | G6 |
| – | AS-RESTAPISluzba | Nové | G5 |

## 6. Technologická vrstva

### Matica 4: Uzly a systémový softvér

| AS-IS | TO-BE | Kategória | Gap |
|---|---|---|---|
| Lokálny hotelový server | NODE-CloudPlatform, NODE-AplikacnyServer | Nahradené | G1 |
| Windows Server | SSW-LinuxOS | Nahradené | G1 |
| MS SQL Server (lokálna DB) | SSW-PostgreSQL | Nahradené | G2 |
| Externý zálohovací disk | NODE-UlozisteZalohADokumentov | Nahradené | G1 |
| – | NODE-DatabazovyServer | Nové | G2 |
| – | SSW-Docker | Nové | G1 |
| – | SSW-NGINX | Nové | G5 |
| – | SSW-MonitorovaciSystem | Nové | G1 |
| – | TI-HTTPSWebRozhranie | Nové | G3 |
| – | TI-RESTAPIHTTPS | Nové | G5 |

### Matica 5: Zariadenia, siete a artefakty

| AS-IS | TO-BE | Kategória | Gap |
|---|---|---|---|
| PC recepcie | DEV-PCRecepcie | Zachované | – |
| PC kancelárie | DEV-PCKancelarie | Zachované | – |
| POS platobný terminál | DEV-POSPlatobnyTerminal | Zachované | – |
| Pokladňa reštaurácie | DEV-PokladnaRestauracie | Zachované | – |
| Hotelová LAN / Wi-Fi | NET-HotelovaLanWifi | Zachované | – |
| Internet | NET-Internet | Upravené | G1 |
| hotel.db | ART-HotelDb | Upravené | G2 |
| guests.db | ART-GuestsDb | Upravené | G2 |
| financial.db | ART-FinancialDb | Upravené | G2 |
| restaurant.db | ART-HotelDb | Nahradené | G2 |
| Externé servery (OTA, e-faktúry, banka) | NODE-ServeryOTAKanalov, NODE-ServerPortaluEFaktur, NODE-BankovySystem | Upravené | G5 |
| – | DEV-TabletUdrzby | Nové | G3 |
| – | ART-ReportPdf | Nové | G1 |

### Matica 6: Technologické služby

| AS-IS | TO-BE | Kategória | Gap |
|---|---|---|---|
| Lokálna prevádzka hotelového systému | TS-HostingAplikacie | Nahradené | G1 |
| Prevádzka pokladničného systému | TS-HostingAplikacie | Nahradené | G4 |
| Prevádzka fakturačného softvéru | TS-HostingAplikacie | Nahradené | G6 |
| Lokálna databáza | TS-DatabazovaSluzba | Nahradené | G2 |
| Manuálne zálohovanie dát | TS-ZalohovanieDat | Nahradené | G1 |
| Spracovanie kartových platieb | TS-SpracovanieKartovychPlatieb | Zachované | – |
| – | TS-APIKomunikacia | Nové | G5 |
| – | TS-MonitoringSystemu | Nové | G1 |

## 7. Použitie v SDD

Gap nie je automaticky Requirement. AI z tejto analýzy neodvodzuje Requirements, Work Packages ani Deliverables bez schválenia človekom. Otvorená otázka blokuje iba zmenu, ktorá od jej vyriešenia závisí.

# Glossary

## Servisný ticket
Záznam o nahlásenej požiadavke na údržbu izby, s ktorým pracuje recepcia aj údržba.
- IDs: BO-ServisnyTicket, DO-UdrzbovaPoziadavka
- Synonymum: úloha údržby (DEC-1 pri R-RealTimeAktualizaciaUloh)
- Nepoužívať ako synonymum: tiket, objednávka, IT ticket

## Nahlásená požiadavka
Oznámenie, že v izbe treba vykonať údržbu alebo opravu. Je podnetom na vytvorenie servisného ticketu.
- IDs: BE-PoziadavkaNahlasena
- Nepoužívať ako synonymum: Requirement (požiadavka na systém), servisný ticket

## Stav izby
Informácia o tom, či je izba pripravená na ubytovanie, je v údržbe alebo čaká na upratanie.
- IDs: BO-StavIzby, DO-StavIzby
- Nepoužívať ako synonymum: obsadenosť izby

## Servis a údržba izieb
Služba hotela, ktorou sa nahlásená porucha alebo potreba údržby v izbe vyrieši a izba sa vráti do prevádzky.
- IDs: BS-ServisAUdrzbaIzieb
- Nepoužívať ako synonymum: upratovanie

## Recepčný
Zamestnanec recepcie, ktorý zaznamenáva nahlásené požiadavky na údržbu a sleduje stav izby.
- IDs: ROLE-Recepcny

## Pracovník údržby
Zamestnanec, ktorý údržbu vykoná a po jej dokončení aktualizuje stav izby.
- IDs: ROLE-PracovnikUdrzby

## Aktualizácia stavu izby
Proces, v ktorom sa po vykonaní údržby zmení stav izby.
- IDs: BP-AktualizaciaStavuIzby
- Nepoužívať ako synonymum: upratovanie izby

## Izba pripravená na ubytovanie
Udalosť, keď je izba po aktualizácii stavu opäť pripravená na ubytovanie hosťa.
- IDs: BE-IzbaPripravenaNaUbytovanie
- Nepoužívať ako synonymum: voľná izba, check-out

## Stav izby v reálnom čase
Stav izby, ktorý pracovník údržby zaznamenal a ktorý je viditeľný pri najbližšom čítaní bez ďalšieho ručného prenosu.
- IDs: AS-RealTimeStavIzieb, QR-003
- Nepoužívať ako synonymum: notifikácia, obsadenosť izby

## Aktualizácia úloh v reálnom čase
Zmena servisného ticketu (úlohy údržby), ktorá je bez ďalšieho ručného prenosu viditeľná recepčnému aj pracovníkovi údržby pri najbližšom čítaní.
- IDs: R-RealTimeAktualizaciaUloh, AS-SpravaUlohAPoziadaviekUdrzby, QR-005
- Nepoužívať ako synonymum: notifikácia, push

## Oddelenie
Organizačná jednotka hotela, medzi ktorou sa zmeny úloh a stavov prenášajú; v tomto rozsahu Recepcia (ROLE-Recepcny) a Údržba (ROLE-PracovnikUdrzby).
- IDs: R-PrepojenieAktualizacieUlohMedziOddeleniami, ROLE-Recepcny, ROLE-PracovnikUdrzby
- Nepoužívať ako synonymum: komponent, systém

## Rezervácia
Záznam o rezervácii izby hosťa na obdobie ubytovania, ktorý vzniká pri prijatí rezervácie.
- IDs: BO-Rezervacia, DO-ZaznamRezervacie, BP-PrijatieRezervacie
- Nepoužívať ako synonymum: pobyt, check-in

## Obsadenosť izby
Izba je v danom dni rezervovaná, ak má rezerváciu v stave Rezervovana, a obsadená, ak má rezerváciu v stave Ubytovana. Nie je to stav izby.
- IDs: R-InteraktivnyKalendarObsadenosti, G-PrehladBlokovanychAObsadenychIzieb, DO-ZaznamRezervacie
- Nepoužívať ako synonymum: stav izby (DO-StavIzby)

## Blokovaná izba
Izba, ktorá má aktuálny stav "VUdrzbe", a preto sa v kalendári obsadenosti zobrazuje ako blokovaná.
- IDs: DO-StavIzby, G-PrehladBlokovanychAObsadenychIzieb
- Nepoužívať ako synonymum: obsadená izba

## Check-in
Zápis recepčného, že hosť s rezerváciou sa ubytoval; rezervácia prechádza zo stavu Rezervovana do stavu Ubytovana a nemení stav izby; pri izbe v stave VUdrzbe alebo NaUpratanie sa zamietne.
- IDs: BP-CheckIn, DO-ZaznamRezervacie
- Nepoužívať ako synonymum: rezervácia, stav izby

## Check-out
Zápis recepčného, že hosť sa odhlásil; rezervácia prechádza zo stavu Ubytovana do stavu Odhlasena; izba sa zaznamená na upratanie (NaUpratanie).
- IDs: BP-CheckOut, DO-ZaznamRezervacie
- Nepoužívať ako synonymum: Izba pripravená na ubytovanie

## Kalendár obsadenosti
Interaktívny prehľad, v ktorom recepčný pre zvolené obdobie vidí rezervované, obsadené a blokované izby, pre izbu a deň zobrazí detail a zapíše check-in a check-out.
- IDs: R-InteraktivnyKalendarObsadenosti, AS-SpravaRezervaciiACheckIn, INT-005
- Nepoužívať ako synonymum: report obsadenosti a výnosov (BO-ReportObsadenostiAVynosov)

## Rezervovaná izba
Izba, ktorá má v danom dni rezerváciu v stave Rezervovana.
- IDs: BR-012, DO-ZaznamRezervacie
- Nepoužívať ako synonymum: obsadená izba

## Detail izby a dňa
Zobrazenie rezervácií jednej izby v jednom dni v kalendári obsadenosti (idRezervacie, od, do a stav, bez údajov hosťa).
- IDs: BR-017, INT-005
- Nepoužívať ako synonymum: profil hosťa

## Obdobie kalendára
Rozsah dní zvolený recepčným na zobrazenie kalendára; začiatok nie je po konci a dĺžka nie je obmedzená.
- IDs: BR-017
- Nepoužívať ako synonymum: trvanie rezervácie

## Vyhľadávanie rezervácií
Činnosť, pri ktorej recepčný nájde rezervácie podľa kombinácie kritérií a zobrazí ich; iba čítanie, rezerváciu nemení.
- IDs: R-KomplexneVyhladavacieMoznosti, AS-VyhladavanieRezervacii, INT-007
- Nepoužívať ako synonymum: kalendár obsadenosti, check-in

## Kritérium vyhľadávania
Údaj, podľa ktorého recepčný zužuje vyhľadávanie rezervácií: idRezervacie, izba, obdobie, stav rezervácie alebo meno hosťa; zadané kritériá platia súčasne; meno hosťa sa zhoduje čiastočne, bez ohľadu na veľkosť písmen a diakritiku (DEC-2, DEC-12).
- IDs: R-KomplexneVyhladavacieMoznosti, BR-019, BR-021
- Nepoužívať ako synonymum: filter kalendára, obdobie kalendára

## Profil hosťa
Informácia o hosťovi rezervácie; pre vyhľadávanie sa z nej používa meno hosťa. Je to osobný údaj.
- IDs: DO-ProfilHosta, DO-ZaznamRezervacie, R-KomplexneVyhladavacieMoznosti
- Nepoužívať ako synonymum: rezervácia

## Cenník
Pomenovaný zoznam taríf platný v určitom období, ktorý spravuje hotelový manažér.
- IDs: BO-Cennik, DO-CennikATarify
- Nepoužívať ako synonymum: faktúra, výnosový report

## Správa cien
Služba hotela, ktorou sa nastavuje cenník.
- IDs: BS-SpravaCien, BP-NastavenieCennika, AS-SpravaCennikovAOptimalizaciaCien
- Nepoužívať ako synonymum: fakturácia a zúčtovanie

## Hotelový manažér
Zamestnanec, ktorý riadi tvorbu cenníka.
- IDs: ROLE-HotelovyManazer
- Nepoužívať ako synonymum: finančný manažér

## Účtovník / finančný pracovník
Zamestnanec, ktorý číta cenníky pri vyhodnotení obsadenosti a výnosov (nemení ich) podieľa sa na vyúčtovaní a fakturácii, páruje bankové platby s faktúrami a odosiela e-faktúry na štátny portál.
- IDs: ROLE-UctovnikFinancnyPracovnik
- Nepoužívať ako synonymum: hotelový manažér

## Tarifa
Cena za noc v EUR pre jeden typ izby v cenníku.
- IDs: DO-CennikATarify
- Nepoužívať ako synonymum: cenník

## Aktivácia cenníka
Zmena cenníka zo stavu Koncept do stavu Aktivny; aktívny cenník môžu OTA kanály čítať cez REST API.
- IDs: R-NastrojNaFlexibilnuSpravuCennikov, DO-CennikATarify
- Nepoužívať ako synonymum: zverejnenie cien

## Zverejnenie cien
Proces, ktorý nasleduje po nastavení cenníka a sprístupňuje aktívne cenníky OTA kanálom cez REST API.
- IDs: BP-ZverejnenieCien, BE-NoveCeny
- Nepoužívať ako synonymum: nastavenie cenníka

## Koncept cenníka
Stav cenníka, v ktorom sa dá upraviť, zmazať a aktivovať.
- IDs: DO-CennikATarify, BR-027
- Nepoužívať ako synonymum: aktívny cenník

## Aktívny cenník
Cenník v stave Aktivny; iba taký cenník čítajú OTA kanály.
- IDs: DO-CennikATarify, BR-029
- Nepoužívať ako synonymum: zverejnený cenník

## Deaktivácia cenníka
Zmena cenníka zo stavu Aktivny do stavu Koncept.
- IDs: DO-CennikATarify, BR-027
- Nepoužívať ako synonymum: zmazanie cenníka

## Typ izby
Voľný text v tarife, pre ktorý platí cena za noc.
- IDs: DO-CennikATarify, BR-026
- Nepoužívať ako synonymum: izba, stav izby

## Faktúra
Doklad za ubytovanie a reštauračnú spotrebu jednej rezervácie, ktorý vzniká pri vyúčtovaní a fakturácii.
- IDs: BO-Faktura, DO-UctovnyDoklad
- Nepoužívať ako synonymum: cenník, daňový výkaz, výnosový report

## Automatická fakturácia
Aplikačná služba, ktorou sa faktúra vystaví z údajov evidovaných v systéme.
- IDs: AS-AutomatickaFakturacia, R-AutomatickeVystavovanieFaktur
- Nepoužívať ako synonymum: párovanie platieb, odoslanie e-faktúry na štátny portál

## Vyúčtovanie a fakturácia
Proces, v ktorom sa pobyt vyúčtuje a vystaví sa faktúra.
- IDs: BP-VyuctovanieAFakturacia
- Nepoužívať ako synonymum: check-out, párovanie platieb

## Fakturácia a zúčtovanie
Služba hotela, ktorú realizuje proces vyúčtovania a fakturácie.
- IDs: BS-FakturaciaAZuctovanie
- Nepoužívať ako synonymum: správa cien

## Spotreba
Reštauračná spotreba priradená k rezervácii, ktorá sa účtuje na faktúre.
- IDs: BO-Spotreba, DO-KonzumnyListok
- Nepoužívať ako synonymum: objednávka, tarifa

## Konzumný lístok
Záznam o jednej položke spotreby: názov, množstvo a jednotková cena pre rezerváciu.
- IDs: DO-KonzumnyListok
- Nepoužívať ako synonymum: faktúra

## Noc
Každý deň od prvého po posledný deň rezervácie vrátane; účtuje sa ako jedna noc.
- IDs: DO-ZaznamRezervacie, BR-035
- Nepoužívať ako synonymum: skutočný počet dní od check-inu po check-out

## Položka faktúry
Riadok ubytovania alebo spotreby so sumou na faktúre.
- IDs: DO-UctovnyDoklad, BR-042
- Nepoužívať ako synonymum: tarifa, konzumný lístok

## Bankový výpis
Zoznam platieb, ktoré eviduje bankový systém a z ktorých systém načítava bankové transakcie.
- IDs: R-IntegraciaBankovychVypisov, NODE-BankovySystem
- Nepoužívať ako synonymum: faktúra, výnosový report

## Banková transakcia
Jedna platba z bankového výpisu, ktorá je buď nespárovaná, alebo spárovaná s jednou faktúrou.
- IDs: DO-BankovaTransakcia
- Nepoužívať ako synonymum: kartová platba na platobnom termináli, faktúra

## Párovanie platieb
Priradenie bankovej transakcie k faktúre, ktorú uhrádza, automaticky alebo ručne.
- IDs: AS-ParovaniePlatieb, G-AutomatickeParovaniePlatieb, INT-014
- Nepoužívať ako synonymum: automatická fakturácia, spracovanie kartových platieb

## Variabilný symbol
Číselný údaj platby; pri automatickom párovaní sa rovná číslu faktúry bez pomlčky.
- IDs: DO-BankovaTransakcia
- Nepoužívať ako synonymum: číslo faktúry (má pomlčku), identifikátor transakcie

## Nespárovaná transakcia
Banková transakcia, ktorá nie je priradená k žiadnej faktúre.
- IDs: DO-BankovaTransakcia
- Nepoužívať ako synonymum: neuhradená faktúra

## Zrušenie párovania
Odstránenie priradenia medzi transakciou a faktúrou; transakcia ostáva evidovaná.
- IDs: DO-BankovaTransakcia, AS-ParovaniePlatieb
- Nepoužívať ako synonymum: storno faktúry, zmazanie transakcie

## Uhradená faktúra
Faktúra, ku ktorej je spárovaná banková transakcia; faktúra sa tým nemení.
- IDs: DO-UctovnyDoklad, DO-BankovaTransakcia
- Nepoužívať ako synonymum: vystavená faktúra

## REST API rozhranie
Rozhranie, cez ktoré externé systémy komunikujú s hotelovým systémom pomocou HTTP.
- IDs: R-RESTAPIRozhranie, AS-RESTAPISluzba, TI-RESTAPIHTTPS
- Nepoužívať ako synonymum: recepčné rozhranie, rozhranie terminálu

## Integračná brána
Komponent, cez ktorý hotelový systém komunikuje s externými systémami.
- IDs: AC-IntegracnaBrana
- Nepoužívať ako synonymum: NGINX (technológia), Hotelová aplikácia

## OTA / booking kanál
Externý rezervačný kanál, s ktorým sa hotelový systém integruje.
- IDs: ACT-OTA, AC-OTABookingKanaly
- Nepoužívať ako synonymum: Booking aplikácia (AC-BookingAplikacia), recepčný

## Externá objednávka
Objednávka, ktorá pochádza z OTA / booking kanála; obsahuje číslo objednávky, izbu, typ izby, obdobie a meno hosťa.
- IDs: DO-ExternaObjednavka
- Nepoužívať ako synonymum: rezervácia (DO-ZaznamRezervacie), objednávka v reštaurácii

## E-faktúra
Vystavená faktúra v podobe, v ktorej sa odosiela na štátny portál e-faktúr.
- IDs: R-PrepojenieSoStatnymPortalomEFaktur, DO-DanovyVykaz
- Synonymum: daňový výkaz (názov Data Objectu v modeli)
- Nepoužívať ako synonymum: faktúra (DO-UctovnyDoklad), výnosový report

## Štátny portál e-faktúr
Externý portál štátnej správy, ktorý prijíma e-faktúry.
- IDs: AC-StatnyPortalEFaktur, NODE-ServerPortaluEFaktur
- Nepoužívať ako synonymum: Integračná brána, OTA / booking kanál

## Štátna správa
Externý aktér, ktorému hotel odovzdáva e-faktúry.
- IDs: ACT-StatnaSpravaActor, STK-StatnaSprava
- Nepoužívať ako synonymum: účtovník / finančný pracovník

## Odoslanie e-faktúry
Odovzdanie jednej vystavenej faktúry štátnemu portálu na vyžiadanie účtovníka / finančného pracovníka.
- IDs: R-PrepojenieSoStatnymPortalomEFaktur, INT-019, INT-020, INT-021
- Nepoužívať ako synonymum: automatická fakturácia, vystavenie faktúry

## Centralizovaný monitorovací a ticket systém
Názov Requirementu na sledovanie prevádzky hotelového systému a evidenciu IT ticketov.
- IDs: R-CentralizovanyMonitorovaciATicketSystem, G-IntegrovanaNonstopPodpora
- Nepoužívať ako synonymum: evidencia servisných ticketov, Servisný ticket

## IT ticket
Záznam o výpadku alebo probléme hotelového systému (R-CentralizovanyMonitorovaciATicketSystem DEC-2).
- IDs: R-CentralizovanyMonitorovaciATicketSystem, DO-ITTicket
- Nepoužívať ako synonymum: servisný ticket, údržbová požiadavka, nahlásená požiadavka

## Monitoring systému
Technologická služba, ktorá sleduje Hotelovú aplikáciu a Integračnú bránu.
- IDs: TS-MonitoringSystemu, SSW-MonitorovaciSystem
- Nepoužívať ako synonymum: zálohovanie dát, audit

## IT support
Zainteresovaná strana, ktorej záleží na stabilite systému; nie je to rola so stanovenými oprávneniami.
- IDs: STK-ITSupport
- Nepoužívať ako synonymum: pracovník údržby

## DevOps / Cloud inžinier
Rola našej organizácie, ktorá pracuje s IT ticketmi; v scenároch aj „DevOps inžinier“.
- IDs: ROLE-DevOpsCloudInzinier
- Nepoužívať ako synonymum: IT support, pracovník údržby

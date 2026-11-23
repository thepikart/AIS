# Glossary

## Servisný ticket
Záznam o nahlásenej požiadavke na údržbu izby, s ktorým pracuje recepcia aj údržba.
- IDs: BO-ServisnyTicket, DO-UdrzbovaPoziadavka
- Synonymum: úloha údržby (DEC-1 pri R-RealTimeAktualizaciaUloh)
- Nepoužívať ako synonymum: tiket, objednávka

## Nahlásená požiadavka
Oznámenie, že v izbe treba vykonať údržbu alebo opravu. Je podnetom na vytvorenie servisného ticketu.
- IDs: BE-PoziadavkaNahlasena
- Nepoužívať ako synonymum: Requirement (požiadavka na systém), servisný ticket

## Stav izby
Informácia o tom, či je izba pripravená na ubytovanie alebo je v údržbe.
- IDs: BO-StavIzby, DO-StavIzby
- Nepoužívať ako synonymum: obsadenosť izby

## Servis a údržba izieb
Služba hotela, ktorou sa nahlásená porucha alebo potreba údržby v izbe vyrieši a izba sa vráti do prevádzky.
- IDs: BS-ServisAUdrzbaIzieb
- Nepoužívať ako synonymum: upratovanie

## Recepčný
Zamestnanec recepcie, ktorý zaznamenáva nahlásené požiadavky na údržbu a sleduje stav izby.
- IDs: ACT-Recepcny

## Pracovník údržby
Zamestnanec, ktorý údržbu vykoná a po jej dokončení aktualizuje stav izby.
- IDs: ACT-PracovnikUdrzby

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
Organizačná jednotka hotela, medzi ktorou sa zmeny úloh a stavov prenášajú; v tomto rozsahu Recepcia (ACT-Recepcny) a Údržba (ACT-PracovnikUdrzby).
- IDs: R-PrepojenieAktualizacieUlohMedziOddeleniami, ACT-Recepcny, ACT-PracovnikUdrzby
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
Zápis recepčného, že hosť s rezerváciou sa ubytoval; rezervácia prechádza zo stavu Rezervovana do stavu Ubytovana a nemení stav izby; pri izbe v stave VUdrzbe sa zamietne.
- IDs: BP-CheckIn, DO-ZaznamRezervacie
- Nepoužívať ako synonymum: rezervácia, stav izby

## Check-out
Zápis recepčného, že hosť sa odhlásil; rezervácia prechádza zo stavu Ubytovana do stavu Odhlasena a nemení stav izby.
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

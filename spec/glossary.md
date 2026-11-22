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

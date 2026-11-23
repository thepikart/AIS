# ADR-006 Čítanie stavu izby komponentom AC-RecepciaARezervacie (INT-006)
## Status
Accepted

## Context
R-InteraktivnyKalendarObsadenosti (DEC-5, DEC-12) vyžaduje, aby AC-RecepciaARezervacie pri skladaní kalendára a pri check-ine čítal stav izby od AC-UdrzbaAServis. ADR-005 uvádza „žiadna nová závislosť medzi komponentmi“; Application Cooperation ani Application Structure view túto väzbu nezobrazujú.

## Options
1. AC-RecepciaARezervacie používa existujúci approved contract stav-izby (zobrazitStavyIzieb, zobrazitStavIzby) pod rolou ACT-Recepcny.
2. Samostatné vnútorné rozhranie s novým contractom.

## Decision
Možnosť 1.
- Nová povolená závislosť AC-RecepciaARezervacie -> AC-UdrzbaAServis je iba čítanie stavu izby (INT-006, AS-RealTimeStavIzieb).
- DO-StavIzby ďalej mení iba AC-UdrzbaAServis (ADR-005); approved contract stav-izby sa nemení.
- INT-006 je synchronous HTTP REST ako INT-003 a INT-004 (ADR-005); pri nedostupnosti operácia zlyhá s chybou (DEC-15).
- ADR-006 dopĺňa ADR-005 pre čítanie stavu izby týmto komponentom; ADR-005 ostáva v platnosti.
- Technológia je rovnaká ako v ADR-004.

## Consequences
Žiadna nová technológia ani contract. Zoznam stavov izieb obsahuje iba izby so záznamom (BR-009), čo stačí na zobrazenie blokovaných izieb. Zápis stavu izby komponentom AC-RecepciaARezervacie by vyžadoval nové rozhodnutie.

## Related elements
R-InteraktivnyKalendarObsadenosti, AC-RecepciaARezervacie, AC-UdrzbaAServis, AS-RealTimeStavIzieb, INT-005, INT-006, DO-StavIzby, stav-izby, ADR-004, ADR-005

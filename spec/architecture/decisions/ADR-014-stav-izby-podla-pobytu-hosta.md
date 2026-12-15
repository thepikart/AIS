# ADR-014 Stav izby podľa pobytu hosťa

## Status
Proposed

Obsah a contracts schválila Adriana v rozhovore 2026-12-15. Stav na Accepted mení človek (AGENTS.md kap. 2 a 13).

## Context
BPC01 zobrazuje pri prijatí rezervácie, check-ine a check-oute prácu so stavom izby. Podľa ADR-005 a BR-015 ho check-in ani check-out nemenia a prijatie objednávky ho nečíta. Zadanie: Adriana, 2026-12-15.

## Options
1. Obsadenosť odvodiť z rezervácií, NaUpratanie ukladať cez AC-UdrzbaAServis.
2. AC-RecepciaARezervacie zapisuje DO-StavIzby priamo. Odporuje Application Structure view.
3. Správanie ponechať a zmeniť model.

## Decision
Navrhovaná možnosť 1.
- DO-StavIzby má hodnoty Pripravena, VUdrzbe, NaUpratanie a zapisuje ho iba AC-UdrzbaAServis.
- Check-out o zápis NaUpratanie požiada AC-UdrzbaAServis (INT-022); zapíše sa oboje alebo nič.
- Obsadenosť sa neukladá; pri čítaní stavu izieb ju doplní AC-HotelovaAplikacia z rezervácií (INT-023).
- Upratanie zaznamená pracovník údržby; check-in do izby NaUpratanie sa zamietne.
- Objednávka pre izbu VUdrzbe sa zamietne bez ohľadu na dátumy.

## Consequences
Nahrádza časť ADR-005 (check-in a check-out stav izby nemenia) a dopĺňa ADR-006 o zápis cez službu údržby. Check-out novo závisí od dostupnosti stavu izieb. Údržba sa dozvie, ktoré izby sú obsadené. Dnešná porucha zablokuje aj vzdialené rezervácie.

## Related elements
R-AutomatickaAktualizaciaStavuIzby, R-InteraktivnyKalendarObsadenosti, R-RESTAPIRozhranie, ACOL-AktualnyStavIzieb, AC-UdrzbaAServis, AC-RecepciaARezervacie, DO-StavIzby, DO-ZaznamRezervacie

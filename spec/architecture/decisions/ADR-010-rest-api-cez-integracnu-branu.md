# ADR-010 REST API pre OTA cez Integračnú bránu

## Status
Accepted

Prijaté: Adriana, 2026-12-14.

## Context
R-RESTAPIRozhranie. Model: AC-IntegracnaBrana realizuje AS-RESTAPISluzba a obsluhuje OTA kanály; AC-RecepciaARezervacie obsluhuje bránu (OTA synchronizácia). ADR-05 v modeli je iba Navrhnuté.

## Options
1. Brána volá služby komponentov priamo (synchrónne vnútorné volanie).
2. Komponenty definujú porty, ktoré implementuje brána (ako ADR-009). Pri prichádzajúcich volaniach by komponent bránu nevolal.

## Decision
Prijatá je možnosť 1 (DEC-11, DEC-15):
- AC-IntegracnaBrana volá AS-SpravaRezervaciiACheckIn (vytvorenie rezervácie) a AS-SpravaCennikovAOptimalizaciaCien (čítanie aktívnych cenníkov).
- Brána overuje API kľúč kanála a nič neukladá.
- Iba prichádzajúce HTTP REST volania; technológia ako ADR-004.

## Consequences
Nové závislosti AC-IntegracnaBrana -> AC-RecepciaARezervacie a -> AC-ManazmentACenotvorba. Väzbu na AC-ManazmentACenotvorba a obsluhu BP-ZverejnenieCien službou AS-RESTAPISluzba žiadny view nezobrazuje; model treba doplniť.

## Related elements
R-RESTAPIRozhranie, AS-RESTAPISluzba, AC-IntegracnaBrana, AC-RecepciaARezervacie, AC-ManazmentACenotvorba, AC-OTABookingKanaly, INT-016, INT-017, INT-018

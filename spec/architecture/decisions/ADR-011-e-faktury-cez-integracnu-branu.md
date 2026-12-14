# ADR-011 E-faktúry cez Integračnú bránu

## Status
Accepted

Prijaté: Adriana, 2026-12-14.

## Context
R-PrepojenieSoStatnymPortalomEFaktur. Solution Concept zobrazuje Fakturácia a účtovníctvo -> Integračná brána („bankové výpisy, e-faktúry“) a Integračná brána -> Štátny portál e-faktúr. Requirements Realization: brána realizuje Requirement. ADR-05 v modeli je iba Navrhnuté.

## Options
1. Fakturácia má port, ktorý implementuje brána; brána volá portál synchrónne cez REST/HTTPS.
2. Ako 1, ale asynchrónne s neskorším zistením výsledku. Model nezobrazuje event, broker ani spätný tok.
3. Fakturácia volá portál priamo. Odporuje Solution Concept.

## Decision
Prijatá je možnosť 1 (DEC-4, DEC-8), rovnaký vzor ako ADR-009.

## Consequences
Brána dostane ďalší port a náhradu portálu v testoch; dáta neukladá. Stav odoslania eviduje fakturácia (DEC-9). Protokol skutočného portálu sa neurčuje.

## Related elements
R-PrepojenieSoStatnymPortalomEFaktur, AC-FakturaciaAUctovnictvo, AC-IntegracnaBrana, AC-StatnyPortalEFaktur, AS-AutomatickaFakturacia, AI-RozhranieTerminalu, TS-APIKomunikacia, NODE-ServerPortaluEFaktur, INT-019, INT-020, INT-021

# ADR-003 Rozhrania, identita a stav izby pre INT-001 a INT-002
## Status
Accepted

## Context
Pre návrh contractu R-EvidenciaServisnychTicketov chýbali rozhodnutia o rozhraní, overovaní izby, identite a nedostupnosti.

## Options
1. Rozhranie AI-RecepcneRozhranie v AC-HotelovaAplikacia pre oboch actorov; jednoduchá identita podľa role.
2. Samostatné rozhranie pre údržbu a individuálna identita používateľa.

## Decision
Možnosť 1.
- INT-001 aj INT-002 sprístupňuje AI-RecepcneRozhranie v AC-HotelovaAplikacia; API Gateway sa nepoužíva.
- Existencia izby sa pri vytvorení ticketu neoveruje, vyžaduje sa iba číslo izby.
- DO-StavIzby.stav má hodnoty "Pripravena" a "VUdrzbe".
- Autentifikácia je prihlásenie do AC-HotelovaAplikacia; audit zaznamenáva rolu actora.
- Nestanovuje sa SLA ani retencia auditu.
- INT-002 sa pri nedostupnosti správa ako INT-001 (chyba, manuálne zopakovanie).
- AC-UdrzbaAServis vlastní DO-StavIzby a DO-UdrzbovaPoziadavka.
- DO-UdrzbovaPoziadavka má identifikátor idTicketu, ktorý generuje systém.
- Zoznam ticketov nemá filter, poradie ani stránkovanie.
- Typ HTTP schémy autentifikácie sa v contracte nedefinuje.
- AS-ServisneTickety podporuje BS-ServisAUdrzbaIzieb iba odvodene.

## Consequences
Jednoduchší návrh bez ďalších komponentov. Zmena na individuálnu identitu alebo samostatné rozhranie by vyžadovala nové rozhodnutie.

## Related elements
INT-001, INT-002, AS-ServisneTickety, AS-SpravaUlohAPoziadaviekUdrzby, AC-UdrzbaAServis, AC-HotelovaAplikacia, AI-RecepcneRozhranie, DO-StavIzby, R-EvidenciaServisnychTicketov

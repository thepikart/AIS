# ADR-004 Implementačná technológia pre servisne-tickety
## Status
Accepted

## Context
Pre IMPLEMENT_CHANGE spec neurčovala jazyk, framework, testovací nástroj ani úložisko.

## Options
1. Python so štandardnou knižnicou, bez tretích strán, úložisko in-memory.
2. Jazyk s frameworkom a PostgreSQL adaptér.

## Decision
Možnosť 1.
- Jazyk: Python 3.12 alebo novší, iba štandardná knižnica (http.server, unittest).
- Testy: unittest.
- Úložisko: port s in-memory implementáciou; PostgreSQL adaptér je mimo tohto rozsahu a dáta sa po reštarte stratia.
- Neznáma hodnota hlavičky X-Role vracia 403.
- Poradie kontrol: 401, 403, 400, 404, 409.
- idTicketu je neprehľadný reťazec generovaný systémom.
- Deployable Artifact sa nevytvára.

## Consequences
Žiadne nové dependency. Trvalé úložisko v PostgreSQL a nasadenie vyžadujú ďalšie rozhodnutie.

## Related elements
R-EvidenciaServisnychTicketov, servisne-tickety, AC-UdrzbaAServis, DO-UdrzbovaPoziadavka, ART-HotelDb

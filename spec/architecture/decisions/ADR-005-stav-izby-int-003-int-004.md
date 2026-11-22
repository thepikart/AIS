# ADR-005 Zodpovednosť a komunikačný štýl pre stav izby (INT-003, INT-004)
## Status
Accepted

## Context
PREPARE_SPEC pre R-AutomatickaAktualizaciaStavuIzby (spec 0.2.0, B-01) označil DEC-2 a DEC-3:
AS-RealTimeStavIzieb realizuje v modeli kolaborácia ACOL-AktualnyStavIzieb bez určeného
poskytujúceho komponentu a INT-003 mal `communication_style: undecided`.
Technology view B-01 neobsahuje message broker.

## Options
1. Stav izby mení iba AC-UdrzbaAServis; INT-003 a INT-004 sú synchronous HTTP REST.
2. Stav izby mení viac komponentov kolaborácie a zmena sa doručuje asynchrónne (vyžaduje broker).

## Decision
Možnosť 1.
- DO-StavIzby mení iba AC-UdrzbaAServis, ktorý ho vlastní (ADR-003). AC-RecepciaARezervacie a AC-ManazmentACenotvorba ho nemenia.
- AS-RealTimeStavIzieb pre R-AutomatickaAktualizaciaStavuIzby poskytuje AC-UdrzbaAServis.
- INT-003 (pracovník údržby) a INT-004 (recepčný) používajú synchronous HTTP REST ako INT-001 a INT-002 (ADR-002).
- INT-003 a INT-004 sprístupňuje AI-RecepcneRozhranie v AC-HotelovaAplikacia, rovnako ako INT-001 a INT-002 (ADR-003). Application Usage view túto väzbu nezobrazuje; opiera sa o Application Structure view (DEC-4).
- Implementačná technológia je rovnaká ako v ADR-004 (Python, štandardná knižnica, in-memory úložisko); deployable Artifact sa nevytvára.
- „V reálnom čase“ znamená, že zmena je viditeľná pri najbližšom čítaní; push notifikácie sa nepožadujú (QR-003).
- Pri nedostupnosti sa zobrazí chyba a actor akciu zopakuje manuálne.

## Consequences
Žiadna nová technológia ani závislosť medzi komponentmi. Zmena stavu servisného ticketu stav izby
nemení (DEC-1), approved contract servisne-tickety sa nemení. Ak by stav izby mali meniť aj check-in
alebo check-out, treba nové rozhodnutie.

## Related elements
R-AutomatickaAktualizaciaStavuIzby, AS-RealTimeStavIzieb, ACOL-AktualnyStavIzieb, AC-UdrzbaAServis, AI-RecepcneRozhranie, DO-StavIzby, INT-003, INT-004, QR-003, ADR-002, ADR-003, ADR-004

Rozhodla: Flóra, 2026-11-22

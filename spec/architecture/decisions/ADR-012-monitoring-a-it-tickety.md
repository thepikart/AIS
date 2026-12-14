# ADR-012 Realizácia monitoringu a IT ticketov

## Status
Accepted

Prijaté: Adriana, 2026-12-14.

## Context
R-CentralizovanyMonitorovaciATicketSystem. Requirements Realization: TS-MonitoringSystemu realizuje Requirement priamo. Technology Usage: realizuje ho SSW-MonitorovaciSystem a obsluhuje AC-HotelovaAplikacia a AC-IntegracnaBrana. Produkt nie je vybratý (ADR-09 v modeli je Navrhnuté). Model nesmie dostať zmeny, ktoré by vyžadovali úpravu gap analýzy, harmonogramu, Enterprise Continuum alebo finančnej analýzy.

## Options
1. Candidate code zastupuje SSW-MonitorovaciSystem; model sa nemení.
2. Hotový monitorovací nástroj. Vyžaduje výber produktu.
3. Doplniť do modelu aplikačnú službu, komponent, proces a dáta. Vyžaduje úpravu nadväzných dokumentov.

## Decision
Prijatá je možnosť 1 (DEC-3 až DEC-9). SSW-MonitorovaciSystem monitoruje aj eviduje IT tickety. Protokol kontroly dostupnosti ani interval sa neurčujú: candidate code končí na rozhraní, v testoch ciele nahrádza náhrada. Approved contracts sledovaných komponentov sa nemenia.

## Consequences
Pre Requirement nie je Application Service ani Application Component (schválená výnimka, DEC-4). Candidate code nie je prevádzkový monitorovací nástroj; po reštarte sa tickety stratia. Výber produktu (ADR-09) ostáva otvorený.

## Related elements
R-CentralizovanyMonitorovaciATicketSystem, G-IntegrovanaNonstopPodpora, TS-MonitoringSystemu, SSW-MonitorovaciSystem, NODE-AplikacnyServer, AC-HotelovaAplikacia, AC-IntegracnaBrana, DO-ITTicket, ROLE-DevOpsCloudInzinier

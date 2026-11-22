# ADR-002 Komunikačný štýl pre INT-001 (evidencia servisných ticketov)
## Status
Accepted

## Context
INT-001 (ACT-Recepcny → AC-UdrzbaAServis cez AS-ServisneTickety, R-EvidenciaServisnychTicketov)
malo `communication_style: undecided`. B-01 Technology view neobsahuje žiadnu
message-broker/queue infraštruktúru, iba NGINX (API Gateway) a REST API (HTTPS)
nad aplikačným serverom.

## Options
1. Synchronous HTTP REST API.
2. Asynchronous event (vyžadovalo by doplnenie message-broker technológie, ktorá v B-01 nie je k dispozícii).

## Decision
INT-001 používa synchronous HTTP REST API. Zaznamenané v `spec/application/interactions.yaml`
(`communication_style: "synchronous"`).

## Consequences
Recepčný dostáva okamžitú odpoveď pri zaevidovaní požiadavky (vrátane validačných chýb,
pozri SC-002). Nie je potrebná dodatočná infraštruktúra pre asynchrónne doručovanie správ.
Prípadná nedostupnosť AS-ServisneTickety sa rieši manuálnym opakovaním (QR-001), nie
automatickým retry mechanizmom.

## Related elements
INT-001, AS-ServisneTickety, AC-UdrzbaAServis, R-EvidenciaServisnychTicketov

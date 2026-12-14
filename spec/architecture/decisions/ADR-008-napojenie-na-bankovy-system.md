# ADR-008 Napojenie na bankový systém

## Status
Superseded

Nahradené ADR-009 (rozhodnutie: Adriana, 2026-12-14).

## Context
R-IntegraciaBankovychVypisov vyžaduje, aby AC-FakturaciaAUctovnictvo načítal transakcie z bankového systému. Technology view zobrazuje iba NODE-BankovySystem pripojený na NET-Internet; protokol, rozhranie ani banku neurčuje.

ADR-05 v modeli (integračný prístup k OTA, e-faktúram a banke) nemá rozhodnutie. Ako TO-BE možnosť uvádza Integračnú bránu a REST API cez NGINX, ako AS-IS manuálnu synchronizáciu.

## Options
1. Port priamo v AC-FakturaciaAUctovnictvo, bez konkrétnej banky.
2. Napojenie cez AC-IntegracnaBrana. Zodpovedá TO-BE možnosti z modelu, ale pridáva komponent, ktorý špecifikácia ani kód zatiaľ nemajú.

## Decision
- AC-FakturaciaAUctovnictvo číta transakcie cez port na bankový systém (INT-015), iba na čítanie.
- Volanie je synchronous, na vyžiadanie účtovníka, bez automatického retry (QR-001).
- Konkrétna banka a protokol sa neurčujú; v testoch bankový systém nahrádza náhrada.
- Integračná brána sa nepoužíva. Ide o odchýlku od TO-BE možnosti ADR-05 iba pre banku.
- Technológia je rovnaká ako v ADR-004.

## Consequences
Skutočné napojenie na banku vyžaduje adaptér a nové rozhodnutie, prípadne aj o Integračnej bráne.

## Related elements
R-IntegraciaBankovychVypisov, AC-FakturaciaAUctovnictvo, AS-ParovaniePlatieb, NODE-BankovySystem, INT-014, INT-015, DO-BankovaTransakcia, ADR-004

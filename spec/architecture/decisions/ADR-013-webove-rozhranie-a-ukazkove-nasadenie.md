# ADR-013 Webové rozhranie a ukážkové nasadenie

## Status
Proposed

Obsah schválila Adriana v rozhovore 2026-12-15 (spolu s návrhmi k OQ-1 až OQ-3). Stav na Accepted mení človek (AGENTS.md kap. 2 a 13).

## Context
 deployment.yaml uvádza deployable Artifact ako not applicable a ADR-004 ho nevytvára. Technology view zobrazuje na NODE-AplikacnyServer: Linux OS, Docker (kontajnery), NGINX (API Gateway), Monitorovací systém, HTTPS webové rozhranie a REST API (HTTPS).

## Decision


| Kontajner | Obsah | Prvky modelu |
|---|---|---|
| nginx | statické webové súbory, HTTPS, presmerovanie na backend | SSW-NGINX, HTTPS webové rozhranie, TI-RESTAPIHTTPS |
| aplikacia | jeden Python proces: Recepčné rozhranie, Rozhranie terminálu, Integračná brána, seeder, náhrady | AC-HotelovaAplikacia, AC-IntegracnaBrana |
| monitorovanie | rozhranie IT ticketov a pravidelná kontrola dostupnosti | SSW-MonitorovaciSystem, TS-MonitoringSystemu |

- Monitorovanie je čo najjednoduchšie: kontajner používa rovnaký image ako aplikácia a k existujúcemu kódu pridáva iba slučku, ktorá každých 30 sekúnd pošle jednu HTTP požiadavku na každý cieľ. Ak cieľ neodpovie, vznikne IT ticket (BR-067, BR-068). Bez konfigurácie, nových operácií, health endpointov, notifikácií a histórie kontrol. Interval a protokol platia iba pre ukážku; ADR-012 ich neurčuje.

- Webové rozhranie: HTML, CSS a JavaScript bez frameworku a bez build kroku. Backend ostáva v štandardnej knižnici (ADR-004).
- HTTPS s certifikátom podpísaným samým sebou, vytvoreným pri štarte; prehliadač zobrazí upozornenie.
- Port je dostupný iba z počítača, na ktorom aplikácia beží (127.0.0.1), pretože výber roly nie je autentifikácia.
- NGINX nezapisuje parametre požiadaviek ani hlavičky do logov (QR-011: vyhľadávanie sa nezaznamenáva; QR-021: API kľúč).
- Seeder beží pri štarte v procese aplikácie (inak by in-memory údaje neboli viditeľné). Údaje sú vymyslené.
- Kód seedera, náhrad a spúšťania je oddelený od doménových komponentov a nepridáva medzi nimi závislosti.

## Consequences

- Po reštarte sa údaje vrátia do stavu seedera.
- Výnimka z contract-design-profile: namiesto prihlásenia používateľa sa rola vyberá v zozname (D-3). Platí iba pre ukážku.
- Odchýlky od modelu: chýba PostgreSQL, hotel.db, guests.db, financial.db (D-2); Integračná brána beží v jednom procese s aplikáciou, hoci Technology Usage view ju v Hotelovej aplikácii nezobrazuje (dôvod: spoločné in-memory údaje).
- AC-PlatobnyTerminal ani POS zariadenie sa nerealizujú; prehliadač volá Rozhranie terminálu.
- NGINX poskytuje aj webové rozhranie, hoci Technology Usage view ho zobrazuje iba pri API komunikácii Integračnej brány.
- Zariadenia hotela (PC recepcie, tablet údržby, PC kancelárie) sa k ukážke cez hotelovú sieť nepripoja (port iba na 127.0.0.1), hoci ich Technology view zobrazuje.
- Aplikácia a Integračná brána bežia v jednom kontajneri, preto ich výpadok monitorovanie zistí naraz.

## Related elements
 AC-HotelovaAplikacia, AC-IntegracnaBrana, AI-RecepcneRozhranie, AI-RozhranieTerminalu, NODE-AplikacnyServer, SSW-NGINX, SSW-MonitorovaciSystem, TS-HostingAplikacie, TS-APIKomunikacia.

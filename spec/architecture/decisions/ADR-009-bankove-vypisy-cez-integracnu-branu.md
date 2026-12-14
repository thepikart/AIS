# ADR-009 Bankové výpisy cez Integračnú bránu a párovanie cez Rozhranie terminálu

## Status
Accepted

Prijaté: Adriana, 2026-12-14. Nahrádza ADR-008.

## Context
Pokyn používateľa (2026-12-14): riešenie má vždy zodpovedať modelu a jeho views.

Dve rozhodnutia pre R-IntegraciaBankovychVypisov sa od views odchyľujú (VERIFY, F-1):
- Solution Concept zobrazuje väzbu Fakturácia a účtovníctvo – Integračná brána s popisom „bankové výpisy, e-faktúry“. ADR-008 bránu nepoužíva.
- Application Usage pripája Párovanie platieb na Rozhranie terminálu, ktoré realizuje Platobný terminál. DEC-6 používa Recepčné rozhranie.

Žiadny view ani model nezobrazuje väzbu medzi Integračnou bránou a Bankovým systémom; Technology view zobrazuje bankový systém iba ako uzol na Internete.

## Options
1. Upraviť specification, contract a code podľa views.
2. Ponechať ADR-008 a DEC-6 ako vedomú odchýlku. Odporuje pokynu používateľa.

## Decision
Prijatá je možnosť 1:
- AC-FakturaciaAUctovnictvo získava bankové transakcie cez AC-IntegracnaBrana. Brána implementuje port komponentu (závisí od fakturácie, nie naopak) a sama číta z bankového systému, v testoch z náhrady.
- Načítanie ostáva synchrónne a na vyžiadanie účtovníka (DEC-2 sa nemení).
- AS-ParovaniePlatieb sa vystavuje cez AI-RozhranieTerminalu namiesto AI-RecepcneRozhranie.

Smer závislosti brány od fakturácie je výklad väzby v Solution Concept; schválením tohto ADR sa potvrdil. Väzbu brána – bankový systém model neurčuje.

## Consequences
Pribudne komponent AC-IntegracnaBrana v code. Mení sa DEC-6, DEC-19, INT-014, INT-015 a contract parovanie-platieb (nová verzia). Operácie, dáta a správanie sa nemenia.

Nahrádza ADR-008.

## Related elements
R-IntegraciaBankovychVypisov, AC-FakturaciaAUctovnictvo, AC-IntegracnaBrana, AC-PlatobnyTerminal, AI-RozhranieTerminalu, AS-ParovaniePlatieb, NODE-BankovySystem, INT-014, INT-015, ADR-008

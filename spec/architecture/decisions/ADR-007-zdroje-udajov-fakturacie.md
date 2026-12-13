# ADR-007 Zdroje údajov pre fakturáciu a modul Evidencia Spotreby

## Status
Accepted

## Context
R-AutomatickeVystavovanieFaktur (DEC-3, DEC-5, DEC-9) vyžaduje, aby AC-FakturaciaAUctovnictvo pri vystavení faktúry čítal cenníky, rezerváciu s menom hosťa a reštauračnú spotrebu. Tieto údaje vlastnia tri iné komponenty. Application Cooperation ani Application Structure view tieto závislosti nezobrazujú.

Gap G4 opisuje, že reštaurácia používa samostatný systém bez prepojenia na účet hosťa. ADR-07 v modeli (nahradiť reštauračný systém modulom alebo ho integrovať) nemá rozhodnutie. Faktúra so spotrebou od tejto voľby závisí.

## Options
Zdroj spotreby:
1. Vlastný modul AC-EvidenciaSpotreby s rozhraním iba na čítanie.
2. Integrácia existujúceho reštauračného systému. V repozitári nie je jeho rozhranie, proti ktorému by sa dalo implementovať a testovať.

Čítanie rezervácie:
1. Nové vnútorné rozhranie AC-RecepciaARezervacie iba na čítanie.
2. Rozšírenie approved contractu vyhladavanie-rezervacii o rolu účtovníka a typ izby. Mení schválený contract a práva.

## Decision
Navrhuje sa:
- Spotrebu vlastní AC-EvidenciaSpotreby (DO-KonzumnyListok) a poskytuje ju cez AS-SpravaSpotreby iba na čítanie (INT-013). Evidovanie spotreby sa v tomto Requiremente neimplementuje.
- Rezerváciu a meno hosťa poskytuje AC-RecepciaARezervacie cez nové vnútorné rozhranie iba na čítanie (INT-012).
- Cenníky sa čítajú cez existujúci approved contract sprava-cennikov pod rolou ROLE-UctovnikFinancnyPracovnik (INT-011); contract sa nemení.
- Nové povolené závislosti: AC-FakturaciaAUctovnictvo -> AC-ManazmentACenotvorba, AC-RecepciaARezervacie, AC-EvidenciaSpotreby, všetky iba na čítanie.
- Volania sú synchronous; pri nedostupnosti zdroja faktúra nevznikne a actor akciu zopakuje manuálne (QR-001).
- Technológia je rovnaká ako v ADR-004.

## Consequences
Vzniká nový komponent v kóde a dve nové vnútorné rozhrania. Konzumné lístky sú zatiaľ iba predpokladané dáta. Neskoršia integrácia externého reštauračného systému vyžaduje nové rozhodnutie. DO-ZaznamRezervacie dostáva pole typIzby, ktoré existujúce záznamy a testovacie dáta musia doplniť.

## Related elements
R-AutomatickeVystavovanieFaktur, AC-FakturaciaAUctovnictvo, AC-ManazmentACenotvorba, AC-RecepciaARezervacie, AC-EvidenciaSpotreby, AS-AutomatickaFakturacia, AS-SpravaSpotreby, INT-010, INT-011, INT-012, INT-013, DO-UctovnyDoklad, DO-KonzumnyListok, DO-ZaznamRezervacie, ADR-004

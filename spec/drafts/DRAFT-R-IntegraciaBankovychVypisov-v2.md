# DRAFT v2 – R-IntegraciaBankovychVypisov: zosúladenie s views

Stav: **ZAPRACOVANÉ** (schválil Adriana, 2026-12-14; ADR-009 Accepted, contract 0.2.0). Platia autoritatívne súbory. Baseline 0.9.0 / B-02. Podklad: VERIFY report (F-1..F-4).

## 1. Zmeny specification
| Kde | Teraz | Návrh |
|---|---|---|
| DEC-6 | služba cez AI-RecepcneRozhranie | služba cez AI-RozhranieTerminalu, podľa Application Usage |
| DEC-19 | port bez Integračnej brány (ADR-008) | port implementuje AC-IntegracnaBrana (ADR-009) |
| INT-014 decision | cez AI-RecepcneRozhranie | cez AI-RozhranieTerminalu |
| INT-015 | provider NODE-BankovySystem | provider AC-IntegracnaBrana; brána číta z NODE-BankovySystem |
| components.yaml | AC-IntegracnaBrana chýba | doplniť: číta bankové transakcie pre fakturáciu; allowed_dependencies: AC-FakturaciaAUctovnictvo (iba port) |
| service-realization, technology-context | poznámky o Recepčnom rozhraní a bez brány | upraviť podľa ADR-009 |

## 2. Zmeny contractu (verzia 0.2.0, operácie bez zmeny)
- `parovanie-platieb`: `x-exposed-by` a mapping `exposed_by` = AI-RozhranieTerminalu.
- `bankovy-system`: poskytovateľ portu = AC-IntegracnaBrana.

## 3. Zmeny code a testov po schválení contractu
- nový balík `src/integracna_brana/` implementuje port; bankový systém ostáva náhradou v testoch,
- operácie párovania sa presunú z recepčného rozhrania do rozhrania terminálu,
- `tests/test_hranice.py`: hranice brány,
- F-2: väzby interakcia → operácia v traceability,
- F-3: telo posielané po častiach vráti 400,
- F-4: testy poradia pri rovnakom dátume a času a roly po zrušení.

## 4. Mimo tohto draftu
E-faktúry z tej istej väzby patria k R-PrepojenieSoStatnymPortalomEFaktur. Ostatné Requirementy proti views v tomto kroku nekontrolované.

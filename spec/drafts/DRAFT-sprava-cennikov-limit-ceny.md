# DRAFT – horný limit ceny v cenníku (ZAPRACOVANÉ, nie je vstupom)

Mode: PREPARE_SPEC / DESIGN_CONTRACT. Baseline 0.8.0. Stav: schválené (Adriana, 2026-12-13) a zapracované; platí `spec/contracts/approved/`.

## Prečo
VERIFY_CHANGE R-AutomatickeVystavovanieFaktur, Z-1: cenník prijme ľubovoľne veľkú cenu (napr. `1e999999`).
Fakturácia ju už zamieta (DEC-19), ale cenník ju stále uloží a vráti klientom.

## Návrh
- BR-026, doplniť do zoznamu zamietaných údajov: „cena vyššia ako 100 000 EUR“; do `scenarios` pridať SC-156.
- R-NastrojNaFlexibilnuSpravuCennikov: SC-156 do `acceptance_scenarios`.
- US-013.feature:

```gherkin
  @SC-156 @BR-026
  Scenario: Cena nad limit sa zamietne
    Given hotelový manažér zadáva cenník s cenou za noc vyššou ako 100 000 EUR
    When cenník uloží
    Then cenník sa nevytvorí ani nezmení
    And je informovaný o neplatnom údaji
```

- Contract `sprava-cennikov` 0.2.0: `spec/contracts/proposed/sprava-cennikov.openapi.yaml` (iba `maximum: 100000` pri `cenaZaNoc`).

## Kompatibilita
Sprísnenie vstupu: požiadavka s cenou nad limit dnes dostane 201, po zmene 400. Migrácia údajov netreba
(úložisko je v pamäti, ADR-004). Contract `fakturacia` 0.1.0 sa nemení.

## Po schválení
IMPLEMENT_CHANGE: kontrola limitu v `manazment_a_cenotvorba`, test SC-156, mapping a approval 0.2.0, traceability.
Test SC-157 potom musí cenu nad limit vložiť priamo do úložiska, lebo API ju už neprijme.

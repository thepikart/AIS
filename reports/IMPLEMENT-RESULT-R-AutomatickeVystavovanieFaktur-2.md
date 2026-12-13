# IMPLEMENT_CHANGE – opravy po VERIFY_CHANGE, R-AutomatickeVystavovanieFaktur

Baseline 0.8.0, contract `fakturacia` 0.1.0 (nezmenený). Zadanie: „nastaviť rozumný limit a opraviť, čo treba“ (2026-12-13).
Zadanie spájalo viac režimov; postup bol PREPARE_SPEC → DESIGN_CONTRACT (iba návrh) → IMPLEMENT_CHANGE.

## Limit (DEC-19, hodnotu zvolila AI na pokyn používateľa)
Cena za noc a jednotková cena najviac 100 000 EUR, množstvo najviac 10 000. Vyššia hodnota: 409 `Neplatny`.

## Zistenia z VERIFY report
| Zistenie | Stav | Čo sa urobilo |
|---|---|---|
| Z-1 pád pri extrémnej cene | opravené vo fakturácii | limity v `domena.py`, BR-035, BR-041, SC-150, SC-157. Cenník cenu stále prijme (pozri Otvorené) |
| Z-2, Z-3, Z-4 slabé testy | opravené | nové a upravené testy; mutácie, ktoré predtým prežili, sú teraz zachytené |
| Z-5 SC-135 | opravené | `detail` uvádza typ izby |
| Z-6 QR-016 tagy | opravené | tagy pri SC-145 a SC-146 |
| Z-7 traceability | opravené | hrany scenár → test pre SC-129..155 a SC-157 |
| Z-8 `typIzby` | opravené | poznámka v data-objects.yaml; povinnosť poľa ostáva |

## Validation results
- 263 testov OK.
- Mutácie M03, M14, M16, M17, M24 (predtým prežili) a tri nové na limity: zachytené.
- Sonda s cenou `1e999999` a 30 nocami: 409, zoznam faktúr ostáva dostupný.
- YAML, Python a OpenAPI 3.1 bez chyby; žiadne nedefinované ID.

SC-157 nie je v `x-scenarios` approved contractu `fakturacia` 0.1.0 ani v jeho mappingu; správanie používa existujúcu odpoveď 409.

## Doplnenie: `sprava-cennikov` 0.2.0 (schválil používateľ, 2026-12-13)
Schválený návrh je v `spec/contracts/approved/`; cena za noc nad 100 000 EUR je pri vytvorení aj úprave cenníka 400.
Zapracované: BR-026, DEC-22, SC-156, US-013, data-objects, mapping, approval, traceability, `manazment_a_cenotvorba`.
Okrem `maximum` sa v contracte doplnilo SC-156 do `x-scenarios` operácií vytvoritCennik a upravitCennik.

- Test desiatkového posudzovania ceny používal cenu 12345678901234567.25; hodnoty sú teraz pod limitom.
- SC-157 vkladá cenu nad limit priamo do úložiska, lebo API ju už neprijme.
- 264 testov OK; OpenAPI 0.2.0 je platný.
- Vyššie uvedené sondy a mutácie prebehli pred touto zmenou.

## Doplnenie po VERIFY report 2 (Z-9, Z-10)
So súhlasom používateľa: SC-157 doplnené do contractu `fakturacia`, mappingu a traceability; consumed `sprava-cennikov` je 0.2.0.
Bod 2 nižšie je tým vyriešený.

## Otvorené (vyžaduje človeka)
1. Application Usage view v Sparx EA nezobrazuje `AS-AutomatickaFakturacia` pri Vyúčtovaní a fakturácii.
2. Approved mapping `fakturacia` 0.1.0 stále uvádza spotrebovaný contract `sprava-cennikov` 0.1.0. Zmena 0.2.0 sa týka
   iba vyššej hranice ceny a fakturácii nič nerozbije; odkaz sa bez schválenia nemenil.
3. Potvrdenie business významu zmeny.

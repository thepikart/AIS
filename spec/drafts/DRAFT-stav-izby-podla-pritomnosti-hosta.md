# DRAFT v2: Stav izby podľa pobytu hosťa

Stav: **schválené (Adriana, 2026-12-15)** vrátane návrhov k OQ-1 až OQ-3. Režim: PREPARE_SPEC. Baseline: specification 0.13.0, model B-02.

Zadanie (Adriana, 2026-12-15):
- stav izby ovplyvňuje, či je hosť na izbe (obsadená),
- pre izbu zaznamenanú v údržbe sa rezervácia nesmie prijať,
- po odchode hosťa sa zaznamená, že izba je pripravená na upratanie.

Spracované: contracts schválené a implementované 2026-12-15 (specification 0.14.0).

## 1. Návrh správania

| Udalosť | Výsledok |
|---|---|
| Prijatie rezervácie, izba je VUdrzbe | rezervácia sa zamietne, nič sa neuloží |
| Check-in | izba je obsadená |
| Check-out | izba nie je obsadená; zapíše sa stav `NaUpratanie` |
| Po uprataní | zapíše sa stav `Pripravena` |

- Stav izby (DO-StavIzby): `Pripravena`, `VUdrzbe`, `NaUpratanie`.
- Obsadenosť sa neukladá; odvodí sa z rezervácie v stave Ubytovana. Zobrazuje sa popri stave izby.
- DO-StavIzby zapisuje iba AC-UdrzbaAServis. Pri check-oute ho o zápis požiada AC-RecepciaARezervacie cez jeho službu.
- Ak je izba pri check-oute VUdrzbe, stav ostane VUdrzbe.
- Ak sa stav pri check-oute nedá zapísať, check-out sa nevykoná a zobrazí sa chyba.
- Už prijaté rezervácie sa pri zaznamenaní údržby nerušia; check-in pri VUdrzbe sa zamietne ako doteraz.

## 2. Scenáre (draft)

```gherkin
Scenario: SC-247 Check-in obsadí izbu
  Given rezervácia pre izbu 101 je v stave Rezervovana
  When recepčný zapíše check-in
  Then izba 101 je obsadená

Scenario: SC-248 Check-out
  Given hosť je ubytovaný na izbe 102
  When recepčný zapíše check-out
  Then izba 102 nie je obsadená
  And izba 102 je pripravená na upratanie

Scenario: SC-249 Rezervácia izby v údržbe
  Given izba 103 je v údržbe
  When booking kanál odošle rezerváciu pre izbu 103
  Then rezervácia je zamietnutá
  And žiadna rezervácia nevznikne

Scenario: SC-250 Check-in do neupratanej izby
  Given izba 102 je pripravená na upratanie
  When recepčný zapíše check-in
  Then check-in je zamietnutý

Scenario: SC-251 Upratanie
  Given izba 102 je pripravená na upratanie
  When pracovník údržby zaznamená, že izba je pripravená
  Then izba 102 má stav Pripravena
```

## 3. Otvorené otázky (scenáre SC-250 a SC-251 predpokladajú návrh)

| ID | Otázka | Návrh AI |
|---|---|---|
| OQ-1 | Kto zaznamená, že izba je upratená? Model nemá rolu pre upratovanie. | Pracovník údržby, jediný, kto dnes stav izby zapisuje. |
| OQ-2 | Smie sa urobiť check-in do izby na upratanie? | Nie. |
| OQ-3 | Stav údržby nemá dátumy. Zamietne sa aj rezervácia o niekoľko mesiacov, ak je izba dnes v údržbe? | Áno, podľa zadania. Ak nie, údržba musí evidovať obdobie. |

## 4. Dopad

| Oblasť | Zmena |
|---|---|
| Requirements | R-AutomatickaAktualizaciaStavuIzby, R-InteraktivnyKalendarObsadenosti, R-RESTAPIRozhranie |
| Pravidlá | BR-008, BR-009, BR-015, pravidlá prijatia objednávky, LC-DO-StavIzby, QR-006 |
| Contracts | stav-izby (nový stav, pole `obsadena`), ota-rozhranie (nový dôvod zamietnutia), kalendar-obsadenosti (zamietnutie check-inu, nedostupnosť pri check-oute), interný zápis stavu pri check-oute |
| ADR | ADR-014 (Proposed): nahrádza časť ADR-005 a ADR-006 |
| Kód | údržba, recepcia, Hotelová aplikácia, obrazovky Stavy izieb a Kalendár, seeder, testy |

## 5. Zmeny modelu (TO-BE, vykoná človek)

| View | Zmena |
|---|---|
| BPC01 | Prijatie rezervácie – Stav izby: iba čítanie. Check-in a Check-out ostávajú. |
| Application Usage | Správa pobytu hosťa – Stav izby: čítanie a zápis. |
| Application Structure | Recepcia a rezervácie – Stav izby: doplniť čítanie. |

BPC01 AS-IS a TO-BE zdieľajú konektory; v TO-BE treba konektor skryť, nie zmazať.

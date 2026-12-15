# DESIGN_CONTRACT: stav izby podľa pobytu hosťa

Baseline: specification 0.13.0, model B-02. Vstup: schválený DRAFT v2 (Adriana, 2026-12-15).

## Návrhy

| Súbor v spec/contracts/proposed/ | Zmena | Kompatibilita |
|---|---|---|
| stav-izby.openapi.yaml 0.2.0 | hodnota NaUpratanie, pole obsadena | nová hodnota enumu môže prekvapiť klienta |
| kalendar-obsadenosti.openapi.yaml 0.2.0 | dovod IzbaNaUpratanie, check-out môže vrátiť 503 | nové chybové prípady |
| ota-rozhranie.openapi.yaml 0.3.0 | dovod IzbaVUdrzbe, 503 pri nedostupnom stave izby | OTA kanál dostane nové zamietnutie |
| stav-izby-pobyt.interface.yaml 0.1.0 | nové vnútorné volania INT-022, INT-023 | nové |

## Návrhy nad rámec schváleného draftu (potvrdiť)

- N1: pracovník údržby smie ručne zaznamenať ktorúkoľvek z troch hodnôt inú ako aktuálnu, aj NaUpratanie (po oprave neupratanej izby).
- N2: opakované doručenie už prijatej objednávky vráti 200, aj keď je izba medzitým v údržbe.
- N3: kalendár obsadenosti stav NaUpratanie nezobrazuje; jeho príznaky sa nemenia.

## Nové IDs (návrh)

BR-074 zápis NaUpratanie pri check-oute; BR-075 obsadená izba; BR-076 zoznam izieb; BR-077 check-in do NaUpratanie; BR-078 objednávka pre izbu v údržbe. SC-247 až SC-251 sú v drafte; SC-252 check-out izby v údržbe ju nechá VUdrzbe; SC-253 check-out pri nedostupnom stave izby sa nevykoná; SC-254 nedostupné rezervácie pri čítaní stavu; SC-255 opakované doručenie (N2). INT-022, INT-023.

## Kontroly

| Kontrola | Výsledok |
|---|---|
| YAML syntax (PyYAML) | PASS |
| Mapping na Requirement, službu, komponent, pravidlá, dáta, scenáre | PASS (stav-izby-pobyt.mapping.yaml) |
| Úplná OpenAPI 3.1 validácia | UNKNOWN |

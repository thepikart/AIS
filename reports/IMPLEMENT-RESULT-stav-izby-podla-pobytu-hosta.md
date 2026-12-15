# IMPLEMENT_CHANGE: stav izby podľa pobytu hosťa

Baseline: specification 0.13.0 -> 0.14.0, model B-02. Rozhodnutie: ADR-014 (Proposed; obsah a contracts schválila Adriana 2026-12-15).

## Schválené contracts

| Contract | Verzia |
|---|---|
| stav-izby | 0.2.0 |
| kalendar-obsadenosti | 0.2.0 |
| ota-rozhranie | 0.3.0 |
| stav-izby-pobyt (vnútorný) | 0.1.0 |

## Správanie

- Stav izby: Pripravena, VUdrzbe, NaUpratanie. Zapisuje ho iba AC-UdrzbaAServis.
- Obsadenosť sa odvodzuje z rezervácií v stave Ubytovana a neukladá sa.
- Check-out zapíše NaUpratanie (izba v údržbe v nej ostane); ak sa zápis nedá vykonať, check-out sa nevykoná.
- Check-in do izby VUdrzbe alebo NaUpratanie sa zamietne.
- Objednávka z OTA pre izbu VUdrzbe sa zamietne (409).

## Zmenené súbory

| Oblasť | Obsah |
|---|---|
| src/udrzba_a_servis, src/recepcia_a_rezervacie, src/hotelova_aplikacia | pravidlá, INT-022, INT-023 |
| src/ukazka/, web/app.js | ukážkové údaje a obrazovka Stavy izieb |
| docker/nginx.conf | po reštarte backendu sa vracalo 502; adresa kontajnera sa teraz zisťuje priebežne |
| tests/ | upravené testy, nový tests/test_pobyt_stav_izby.py (SC-247 až SC-255) |
| spec/ | BR-008, 009, 015, 055 upravené; BR-074 až 078; DEC v troch Requirements; QR-006; lifecycles; data objects; interactions; components; service realization; actors-processes; glossary; features; traceability; manifest 0.14.0 |
| README.md | stavy izieb a zamietnutia |

## Kontroly

| Kontrola | Výsledok |
|---|---|
| Všetky unittest testy v python:3.12-slim | PASS (435) |
| Syntax YAML v spec/ a validácia OpenAPI (openapi-spec-validator) | PASS |
| HTTPS: check-in, check-out, stav izby, zamietnutie OTA objednávky pre izbu v údržbe | PASS |
| 200 po reštarte iba kontajnera aplikácie | PASS |
| Akcie v prehliadači (Edge headless), bez JavaScript chýb | PASS |
| Obrazovka Stavy izieb na šírke PC a mobilu | PASS |
| Zamietnutie check-inu do neupratanej izby | PASS v testoch; v prehliadači neklikané |
| Súlad s modelom | FAIL, kým sa nevykonajú zmeny TO-BE nižšie |
| Potvrdenie business významu po implementácii | UNKNOWN |

## Ostáva človeku

1. Model TO-BE: BPC01 Prijatie rezervácie – Stav izby iba čítanie; Application Usage Správa pobytu hosťa – Stav izby čítanie a zápis; Application Structure doplniť čítanie Recepcia a rezervácie – Stav izby.
2. Nastaviť stav ADR-013 a ADR-014.

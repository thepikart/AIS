# IMPLEMENT_CHANGE: webové rozhranie a ukážkové nasadenie

Baseline: specification 0.12.0 -> 0.13.0, model B-02. Rozhodnutie: ADR-013 (Proposed, obsah schválený Adrianou 2026-12-15).

## Zmenené súbory

| Súbor | Obsah |
|---|---|
| web/index.html, app.js, styles.css | UI-01 až UI-10 |
| src/ukazka/ | spustenie, seeder, náhrady banky a portálu, slučka monitorovania |
| docker/, docker-compose.yml, .dockerignore | tri kontajnery, HTTPS |
| tests/test_ukazka.py | seeder a kontrola dostupnosti |
| README.md | spustenie |
| spec/ | deployment.yaml, contract-design-profile.yaml, manifest.yaml, traceability.yaml, ADR-013, draft |

Domény, služby a approved contracts sa nemenili. Nové dependency v kóde nie sú; image používajú python:3.12-slim, nginx:1.27-alpine a openssl.

## Kontroly

| Kontrola | Výsledok |
|---|---|
| Všetky unittest testy v python:3.12-slim | PASS (425) |
| docker compose up --build, HTTPS odpovede, 403, 404, 401 pre API kľúč | PASS |
| Výpadok aplikácie vytvorí dva automatické IT tickety (SC-D5) | PASS |
| Akcie v prehliadači (Edge headless): tickety, stav izby, check-out, vyhľadávanie, cenník, faktúra, e-faktúra, banka, IT tickety | PASS, bez JavaScript chýb |
| Check-in cez HTTPS API | PASS; v prehliadači neklikaný |
| Úprava, aktivácia a deaktivácia cenníka v prehliadači | UNKNOWN (neklikané) |
| Vzhľad na tablete a v iných prehliadačoch | UNKNOWN |
| Potvrdenie business významu človekom | UNKNOWN |

## Pozorovania

- Dátumy sa počítajú v UTC; okolo polnoci sa ukážkové dni môžu líšiť od miestneho dátumu o jeden deň.
- Odchýlky od modelu sú v ADR-013.

## Úprava vzhľadu (2026-12-15)

Iba prezentácia vo web/: bočný panel, štítky stavov, dlaždice izieb, rozloženie pre tablet a telefón, tmavý režim. Žiadne nové operácie ani dependency.

| Kontrola | Výsledok |
|---|---|
| Akcie v prehliadači po úprave | PASS, bez JavaScript chýb |
| Šírky 1366, 800 a 375 px bez vodorovného pretečenia stránky (Edge) | PASS |
| Skutočný telefón, iné prehliadače, čítačka obrazovky | UNKNOWN |

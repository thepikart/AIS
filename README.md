# Hotelový systém – ukážka

Potrebný je iba Docker (Docker Desktop musí bežať).

```bash
docker compose up --build
```

Potom otvorte <https://localhost:8443>. Certifikát je podpísaný samým sebou, preto prehliadač zobrazí upozornenie; pokračujte na stránku.

Zastavenie: `Ctrl+C`, odstránenie kontajnerov: `docker compose down`.

## Čo je dobré vedieť

- **Rola** sa vyberá vpravo hore. Nie je to prihlásenie, preto je aplikácia dostupná iba z vlastného počítača.
- **Údaje** sú vymyslené a žijú iba v pamäti. Po reštarte sa vrátia do počiatočného stavu (`docker compose restart`).
- **Banka a portál e-faktúr** sú náhrady.
- **Faktúra na vystavenie:** rezervácia `REZ-0904`. **Ručné párovanie:** platbu `TX-UKAZKA-2` spárujte s faktúrou `2026-0002`.
- **Stavy izieb:** Pripravená, V údržbe, Na upratanie; obsadenosť sa odvodzuje z rezervácií. Check-out nastaví „Na upratanie“, upratanie zaznamená pracovník údržby (v ukážke je to izba `104`).
- **Zamietnutia:** check-in do izby v údržbe alebo na upratanie; objednávka z booking kanála na izbu v údržbe (v ukážke izba `103`).
- **Vyhľadávanie** potrebuje aspoň jedno kritérium, napríklad izbu `101`.
- **Výpadok:** po `docker compose stop aplikacia` vzniknú do 30 sekúnd dva IT tickety (rola DevOps / Cloud inžinier).
- **REST API pre booking kanály:** `curl -k -H "X-API-Key: ukazkovy-kluc-booking" https://localhost:8443/aktivne-cenniky`

## Testy

```bash
docker run --rm -v "${PWD}:/r" -w /r python:3.12-slim python -m unittest discover -s tests
```

Rozhodnutia: [ADR-013](spec/architecture/decisions/ADR-013-webove-rozhranie-a-ukazkove-nasadenie.md), [ADR-014](spec/architecture/decisions/ADR-014-stav-izby-podla-pobytu-hosta.md).

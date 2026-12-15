# Hotelový systém – ukážka

Potrebný je iba Docker (Docker Desktop musí bežať).

```bash
docker compose up --build
```

Potom otvorte <https://localhost:8443>. Certifikát je podpísaný samým sebou, preto prehliadač zobrazí upozornenie; pokračujte na stránku.

Zastavenie: `Ctrl+C`, odstránenie kontajnerov: `docker compose down`.

## Čo je dobré vedieť

- **Rola** sa vyberá vpravo hore. Nie je to prihlásenie, preto je aplikácia dostupná iba z vlastného počítača.
- **Údaje** sú vymyslené a žijú iba v pamäti. Po reštarte sa vrátia do počiatočného stavu (`docker compose restart`). Ak si pri testovaní „pokazíte“ údaje, reštart je najrýchlejší reset.
- **Banka a portál e-faktúr** sú náhrady (banka vráti pripravené platby, portál prijme každú e-faktúru).
- **Adresa si pamätá rolu aj obrazovku**: `https://localhost:8443/#ACT-Recepcny/kalendar`. Rolu aj obrazovku teda môžete prepnúť priamo cez adresu.
- **Oprávnenia vynucuje backend**, nie rozhranie. Rozhranie iba nezobrazuje, čo zvolená rola nesmie (pozri [Overenie oprávnení](#overenie-oprávnení-cez-api)).
- **Stavy izieb:** Pripravená, V údržbe, Na upratanie; obsadenosť sa odvodzuje z rezervácií. Check-out nastaví „Na upratanie“, upratanie zaznamená pracovník údržby (v ukážke je to izba `104`).
- **Zamietnutia:** check-in do izby v údržbe alebo na upratanie; objednávka z booking kanála na izbu v údržbe (v ukážke izba `103`).
- **Vyhľadávanie** potrebuje aspoň jedno kritérium, napríklad izbu `101`.
- **Výpadok:** po `docker compose stop aplikacia` vzniknú do 30 sekúnd dva IT tickety (rola DevOps / Cloud inžinier).

## Roly: čo kto vidí a môže

V rozhraní je päť rolí. Každá vidí iba svoje obrazovky v ľavom menu.

| Rola | Obrazovky | Môže meniť |
|---|---|---|
| Recepčný (`ACT-Recepcny`) | Servisné tickety, Stavy izieb, Kalendár obsadenosti, Vyhľadávanie rezervácií | nahlásiť servisný ticket, check-in a check-out |
| Pracovník údržby (`ACT-PracovnikUdrzby`) | Servisné tickety, Stavy izieb | stav servisného ticketu, stav izby |
| Hotelový manažér (`ROLE-HotelovyManazer`) | Cenníky | vytvoriť, upraviť, aktivovať, deaktivovať a zmazať cenník |
| Účtovník / finančný pracovník (`ROLE-UctovnikFinancnyPracovnik`) | Cenníky (len čítanie), Faktúry, Bankové transakcie | vystaviť faktúru, odoslať e-faktúru, načítať a párovať platby |
| DevOps / Cloud inžinier (`ROLE-DevOpsCloudInzinier`) | IT tickety | založiť a vyriešiť IT ticket |

Po každej zmene sa zobrazí zelené hlásenie; chyba (červené hlásenie) ostáva, kým na ňu nekliknete.

### Recepčný

**Servisné tickety** – nahlásenie poruchy:
1. Vyplňte *Číslo izby* (napr. `105`) a *Popis*, kliknite **Nahlásiť**. Ticket vznikne v stave Nahlásená.
2. V riadku ticketu rozbaľte **História** a uvidíte, kto a kedy zmenil stav. Stav ticketu recepčný meniť nemôže (tlačidlo sa nezobrazí).

**Stavy izieb** – iba prehľad: dlaždice zobrazujú izby so zaznamenaným stavom a obsadené izby. Ostatné izby sú pripravené a voľné. Stav tu recepčný nezapisuje.

**Kalendár obsadenosti** – check-in a check-out:
1. Zvoľte obdobie (*Od*, *Do*) a kliknite **Zobraziť**. Bunky: `rez.` rezervovaná, `obs.` obsadená, `blok.` blokovaná izba.
2. Kliknite na deň – zobrazí sa detail izby a rezervácie, ktoré ho zasahujú.
3. **Check-in** (rezervácia v stave Rezervovaná) a **Check-out** (Ubytovaná) sú tlačidlá v detaile dňa.

| Čo skúsiť | Očakávaný výsledok |
|---|---|
| Check-in `REZ-1001` (izba `101`) | prejde, rezervácia je Ubytovaná, izba obsadená |
| Check-out `REZ-1002` (izba `102`) | prejde, izba `102` je v Stavoch izieb „Na upratanie“ |
| Check-in `REZ-1003` (izba `103`) | zamietnutý, izba je v údržbe |
| Ako Pracovník údržby dajte izbu `201` na „Na upratanie“, potom ako Recepčný skúste check-in `REZ-1004` | zamietnutý, izba čaká na upratanie |
| Druhý check-in tej istej rezervácie | zamietnutý, rezervácia už nie je v stave Rezervovaná |

**Vyhľadávanie rezervácií** – zadajte aspoň jedno kritérium (rezervácia, izba, obdobie *Od*+*Do*, stav, meno hosťa). Bez kritéria uvidíte iba výzvu na zadanie. Skúste izbu `101`, stav „Odhlásená“ alebo meno hosťa `Anna` (hľadá sa bez ohľadu na diakritiku a veľkosť písmen).

### Pracovník údržby

**Servisné tickety** – posun stavu: v riadku ticketu je tlačidlo na nasledujúci stav. Povolené je iba poradie Nahlásená → Prijatá → Vykonávaná → Vyriešená; vrátiť sa ani preskočiť stav nejde. Ukážkové tickety sú v štyroch rôznych stavoch (izby `101`–`201`). História ticketu zobrazuje, kto stav zmenil.

**Stavy izieb** – zaznamenanie stavu:
1. Formulárom *Zaznamenať stav izby* (číslo izby + Pripravená / Na upratanie / V údržbe), alebo tlačidlami priamo na dlaždici izby.
2. Po check-oute recepčného (napr. `REZ-1002`) je izba `102` „Na upratanie“; pracovník údržby ju vráti na **Pripravená**. Rovnako izba `104`.
3. Ak dáte izbu `101` do **V údržbe**, check-in `REZ-1001` recepčného sa zamietne; po návrate na Pripravená už prejde.

Tip na test dvoch rolí: v jednom okne prepnite rolu na Recepčný, urobte check-out, potom prepnite na Pracovníka údržby a upratanie zaznamenajte.

### Hotelový manažér

**Cenníky** – jediná rola, ktorá cenníky mení. Ukážka obsahuje aktívny *Základný cenník* a koncept *Budúca sezóna (koncept)*.
1. **Nový cenník:** *Názov*, *Od*, *Do* a aspoň jedna tarifa (*Typ izby* + *Cena za noc*; **Pridať tarifu** pridá ďalší riadok). Vznikne ako Koncept.
2. Koncept možno **Upraviť**, **Aktivovať** alebo **Zmazať**. Aktívny cenník možno iba **Deaktivovať**.

| Čo skúsiť | Očakávaný výsledok |
|---|---|
| Aktivovať koncept *Budúca sezóna* | prejde, obdobie nadväzuje na základný cenník |
| Vytvoriť koncept s prekrývajúcim sa obdobím a aktivovať ho, kým je základný cenník aktívny | zamietnuté, obdobie sa prekrýva s iným aktívnym cenníkom |
| Cena `0`, záporná alebo s troma desatinnými miestami | zamietnuté |
| Dátum *Od* po *Do*; rovnaký typ izby dvakrát v cenníku | zamietnuté |
| Upraviť alebo zmazať aktívny cenník | tlačidlá sa nezobrazia; priamo cez API by išlo o zamietnutie |

### Účtovník / finančný pracovník

**Cenníky** – iba čítanie (bez tlačidiel na zmenu).

**Faktúry:**
1. **Vystaviť faktúru:** zadajte `REZ-0904` (odhlásená rezervácia s konzumnými lístkami) a kliknite **Vystaviť**.
2. **Detail** faktúry zobrazí položky ubytovania podľa aktívneho cenníka, spotrebu a sumu spolu, a stav e-faktúry.
3. **Odoslať na štátny portál** odošle e-faktúru (náhrada portálu ju prijme). Po prijatí sa tlačidlo už nezobrazí.

| Čo skúsiť | Očakávaný výsledok |
|---|---|
| Vystaviť faktúru pre `REZ-0904` | prejde |
| Vystaviť ju druhýkrát | zamietnuté, faktúra už existuje |
| Vystaviť pre `REZ-1004` (nie je odhlásená) | zamietnuté, rezervácia nie je v stave Odhlásená |
| Vystaviť pre neexistujúce ID | zamietnuté, rezervácia neexistuje |

**Bankové transakcie:**
1. **Načítať transakcie z banky (náhrada)** – prvé načítanie priberie `TX-UKAZKA-3` a automaticky ju spáruje (variabilný symbol zodpovedá faktúre). `TX-UKAZKA-1` je už spárovaná automaticky.
2. **Ručné párovanie:** pri `TX-UKAZKA-2` (variabilný symbol nesedí) zadajte do poľa `2026-0002` a kliknite **Spárovať**.
3. **Zrušiť párovanie** vráti transakciu do stavu Nespárovaná.

| Čo skúsiť | Očakávaný výsledok |
|---|---|
| Spárovať `TX-UKAZKA-2` s `2026-0002` | prejde, spôsob „ručne“ |
| Spárovať `TX-UKAZKA-2` s faktúrou `2026-0001` (už má platbu) | zamietnuté |
| Spárovať s neexistujúcim číslom faktúry | zamietnuté |

### DevOps / Cloud inžinier

**IT tickety:**
1. V ukážke je jeden otvorený ticket (pomalá odozva integračnej brány).
2. **Založiť IT ticket:** vyberte cieľ (Hotelová aplikácia / Integračná brána) a popis.
3. **Vyriešiť** uzavrie otvorený ticket; vyriešený sa zobrazí so zelenou značkou, kto a kedy ho vyriešil.
4. **Automatické tickety pri výpadku:** v termináli spustite `docker compose stop aplikacia`. Monitorovanie kontroluje ciele každých 30 sekúnd a do 30 sekúnd vzniknú **dva tickety** so zdrojom „automaticky“ (jeden pre Hotelovú aplikáciu, jeden pre Integračnú bránu). Stránka sa ešte načíta, ale ostatné obrazovky hlásia chybu (`502`), kým aplikácia nebeží. Po `docker compose start aplikacia` sa údaje aplikácie vrátia do počiatočného stavu, ale IT tickety (sú v samostatnom kontajneri) ostanú, vrátane automatických.

## Overenie oprávnení cez API

Rozhranie volá `/api/...` a posiela rolu v hlavičke `X-Role`. Rovnako ju môžete poslať aj ručne a overiť, že backend odmietne rolu bez oprávnenia:

```bash
# Účtovník smie čítať faktúry -> 200
curl -k -H "X-Role: ROLE-UctovnikFinancnyPracovnik" https://localhost:8443/api/faktury

# Recepčný nie -> 403
curl -k -H "X-Role: ACT-Recepcny" https://localhost:8443/api/faktury

# Bez roly -> 401
curl -k https://localhost:8443/api/faktury

# Manažér mení cenníky; účtovník ich iba číta (zápis by dal 403)
curl -k -H "X-Role: ROLE-UctovnikFinancnyPracovnik" https://localhost:8443/api/cenniky
```

Všeobecné pravidlo: chýbajúca rola je `401`, nepovolená alebo neznáma rola `403`, neplatný vstup `400`, neexistujúci záznam `404`, porušenie pravidla alebo stavu `409`, nedostupná služba `503`. Chyby majú tvar `application/problem+json`.

## REST API pre booking kanály

Externý kanál sa neprihlasuje rolou, ale kľúčom `X-API-Key` (ukážkový kľúč `ukazkovy-kluc-booking`). Dve operácie:

```bash
# Zoznam aktívnych cenníkov (iba čítanie)
curl -k -H "X-API-Key: ukazkovy-kluc-booking" https://localhost:8443/aktivne-cenniky

# Externá objednávka -> vznikne rezervácia (dátumy nesmú byť v minulosti, pobyt najviac 90 dní)
curl -k -X POST -H "X-API-Key: ukazkovy-kluc-booking" -H "Content-Type: application/json" \
  -d '{"cisloObjednavky":"BK-1","izba":"202","typIzby":"Dvojlozkova","od":"2030-01-10","do":"2030-01-12","menoHosta":"Test Host"}' \
  https://localhost:8443/externe-objednavky
```

Čo skúsiť: objednávku na izbu `103` (v údržbe) kanál zamietne (`409`, dôvod `IzbaVUdrzbe`); rovnako objednávka na obsadený termín tej istej izby (prekrytie). Zlý alebo chýbajúci `X-API-Key` skončí ako `401`, neúplné či neplatné telo ako `400`. Vytvorenú rezerváciu nájdete ako Recepčný vo Vyhľadávaní (meno hosťa `Test`; nájde aj ukážkového hosťa „Eva Testová“) alebo v Kalendári (obdobie okolo 10. 1. 2030). Príklad je pre Git Bash / Linux shell a zámerne bez diakritiky: Windows shell ju v parametri `-d` môže pokaziť a služba potom vráti `400`. V PowerShelli uložte JSON (aj s diakritikou) do súboru UTF-8 a použite `curl.exe -k -d "@objednavka.json" ...`. Opakovaná odoslaná objednávka s rovnakým `cisloObjednavky` a rovnakými údajmi vráti `200` s pôvodnou rezerváciou namiesto novej.

## Ukážkové údaje

| Čo | Údaj |
|---|---|
| Rezervácia na check-in | `REZ-1001` (izba `101`) |
| Rezervácia na check-out | `REZ-1002` (izba `102`) |
| Rezervácia na izbu v údržbe | `REZ-1003` (izba `103`) |
| Budúca rezervácia | `REZ-1004` (izba `201`) |
| Odhlásené rezervácie s faktúrou | `REZ-0901`, `REZ-0902`, `REZ-0903` |
| **Faktúra na vystavenie** | rezervácia `REZ-0904` |
| **Ručné párovanie** | platba `TX-UKAZKA-2` s faktúrou `2026-0002` |
| Izba na upratanie | `104` (po odchode hosťa) |
| Servisné tickety | izby `101` (Nahlásená), `102` (Prijatá), `103` (Vykonávaná), `201` (Vyriešená) |
| Cenníky | *Základný cenník* (aktívny), *Budúca sezóna (koncept)* |

## Testy

```bash
docker run --rm -v "${PWD}:/r" -w /r python:3.12-slim python -m unittest discover -s tests
```
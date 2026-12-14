# VERIFY_CHANGE report – R-CentralizovanyMonitorovaciATicketSystem

Mode: VERIFY_CHANGE, specification baseline 0.12.0, architektonický baseline B-02.
Overený stav: commit `11890ed` (implementácia), contracts `it-tickety` a `monitorovanie` 0.1.0 (commit `95346d6`).
Specification, contract, code, tests ani rozhodnutia sa nemenili.

## Výsledok
**Neprešlo.** Jeden vážny nález (F-1) a jeden drobný (F-2). Ostatné kontroly sú PASS alebo UNKNOWN.

## Nálezy

### F-1 (vážny) – popis s osamoteným surrogate znakom znefunkční zoznam ticketov
- Dotknuté: `vytvoritItTicket`, `zobrazitItTickety`, DO-ITTicket, QR-027; `src/monitorovaci_system/sluzby.py` (kontrola popisu), `rozhranie.py` (zápis odpovede).
- Postup: `POST /it-tickety` s rolou ROLE-DevOpsCloudInzinier a telom `{"ciel":"IntegracnaBrana","popis":"\ud800"}`.
- Pozorované: klient nedostane žiadnu odpoveď (server: `UnicodeEncodeError`), ale ticket **sa uloží**. Každé ďalšie `GET /it-tickety` potom tiež zlyhá bez odpovede, až do reštartu.
- Porušuje: contract (dokumentované 201 alebo 400) a zámer QR-027 (pri zlyhaní sa stav ticketov nezmení).
- Obmedzenie dopadu: vyžaduje oprávnenú rolu; vyriešenie ostatných ticketov cez ich ID sa týmto testom neoverovalo.
- Náprava (IMPLEMENT_CHANGE): taký popis zamietnuť s 400 ešte pred uložením a doplniť test. Contract sa meniť nemusí.

### F-2 (drobný) – „iba medzery“ sa posudzuje inak než v schéme
- Dotknuté: N4, `popis.pattern: '\S'`.
- Code používa `str.strip()`. Popis `U+FEFF` prijme (201), hoci v ECMA regexe, ktorý JSON Schema odporúča, ide o medzeru; `U+001C` zamietne (400), hoci ho `\S` pripúšťa.
- Contract dialekt regexu neurčuje. Praktický dopad je zanedbateľný.

## Kontroly

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax YAML v `spec` | PASS | 52 súborov sa načíta |
| 2 | Syntax Python v `src` a `tests` | PASS | 75 súborov prejde `ast.parse` |
| 3 | Schéma OpenAPI 3.1 samotného contractu | UNKNOWN | validátor nie je nainštalovaný |
| 4 | Použité ID existujú v specification | PASS | 37 ID v contracts, code a testoch, neznáme žiadne |
| 5 | Operácie: Requirement → operácia → scenáre | PASS | všetkých 5 operácií; traceability.yaml zodpovedá mappingu |
| 6 | Story → scenár → test | PASS | SC-232..246 majú feature tag, test `test_sc*`, väzbu zo story aj na test |
| 7 | Rules a QR → scenáre | PASS | BR-066..073, QR-026, QR-027 zhodné v yaml, traceability aj tagoch; všetky `approved` |
| 8 | Component boundaries a dependencies | PASS | AST: `monitorovaci_system` importuje iba stdlib a seba; žiadny komponent ho neimportuje |
| 9 | Zhoda s views a ADR-012 | PASS | TS-MonitoringSystemu → dva sledované ciele (Technology Usage); v code presne tieto dva; ADR-012 Accepted |
| 10 | Service Realization, Application Usage | not applicable | DEC-4, schválená výnimka |
| 11 | Cesty, operationId, stavové kódy | PASS | contract testy |
| 12 | Tvar odpovedí voči schémam | PASS | 8 odpovedí (201, 409, 200, 401, 403, 400, 404) overených skriptom; 503 pokrývajú contract testy iba kódom a typom |
| 13 | Správanie pri každom vstupe podľa contractu | **FAIL** | F-1, F-2 |
| 14 | Autentifikácia a autorizácia (BR-066, QR-026) | PASS | 401 a 403 pre každú operáciu |
| 15 | BR-067 „neodpovie = nedostupný“ pre skutočné ciele | UNKNOWN | skutočná kontrola neexistuje (ADR-012). Ak náhrada namiesto `False` vyhodí výnimku, celá kontrola skončí a ticket nevznikne ani pre druhý cieľ |
| 16 | BR-068, najviac jeden otvorený automatický ticket | PASS | kontrola a zápis pod jedným zámkom; test s 8 vláknami |
| 17 | BR-069 až BR-072 | PASS | SC-236, SC-238, SC-239, SC-241, SC-242; iný prechod stavu code neumožňuje |
| 18 | BR-073, súbežné vyriešenie | PASS | prechod pod zámkom; SC-243 (201 a 409) |
| 19 | QR-027, nedostupná služba | **FAIL** | pre simulovanú nedostupnosť platí (SC-246, 503), pri F-1 sa stav zmení aj pri zlyhaní |
| 20 | Pokrytie scenárov | PASS | SC-232..246 majú akceptačný test |
| 21 | Celá testovacia sada | PASS | 420 testov, 0 zlyhaní (`py -B -m unittest discover -s tests`) |
| 22 | Deployable Artifact vs. Deployment | not applicable | DEC-8, deployment.yaml |
| 23 | Stav ADR a otvorených otázok | PASS | ADR-012 Accepted; approval `unresolved_decisions: []` |
| 24 | Business význam potvrdený človekom | UNKNOWN | potvrdenie nie je zaznamenané |

## Poznámky mimo nálezov
- Commit `11890ed` odstránil z `.gitignore` riadok `agent_replies/`. S Requirementom to nesúvisí a implement report to neuvádza; potvrďte, či to bolo zámerné.
- Súbežné testy (8 vlákien, SC-243) samy osebe nedokazujú, že bez zámku by zlyhali; PASS v 16 a 18 sa opiera aj o prečítanie code.
- `HEAD` a `OPTIONS` vracajú 501; contract ich neuvádza.
- Či má F-1 obdobu v iných rozhraniach, sa neoverovalo (mimo rozsahu).

# IMPLEMENT_CHANGE výsledok – R-KomplexneVyhladavacieMoznosti

Mode: IMPLEMENT_CHANGE, specification baseline 0.6.0, B-01. Approved contract: vyhladavanie-rezervacii 0.1.0 (approval.yaml, Adriana, 2026-11-23). Plán: `reports/IMPLEMENT-PLAN-R-KomplexneVyhladavacieMoznosti.md`.
Stav: **candidate code**; business význam musí potvrdiť owner Requirementu (ACT-Recepcny).

## Zmenené a nové súbory
| Súbor | Zmena |
|---|---|
| `src/recepcia_a_rezervacie/vyhladavanie.py` | nový: `VyhladavanieRezervaciiSluzba` (AS-VyhladavanieRezervacii) |
| `src/recepcia_a_rezervacie/uloziste.py` | pridaný port `UlozisteProfilovHosta` a in-memory implementácia (DO-ProfilHosta, DEC-11) |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | `GET /rezervacie` cez AI-RecepcneRozhranie; ostatné cesty bez zmeny |
| `tests/podpora.py` | prostredie a pomocníci pre vyhľadávanie |
| `tests/test_vyhladavanie_akceptacia.py` | 20 testov, jeden na scenár SC-079..098 |
| `tests/test_vyhladavanie_contract.py` | 8 testov voči approved contractu |
| `tests/test_vyhladavanie_domena_uloziste.py` | 9 unit a hraničných testov |

Nezmenené: approved contracty a mapping, `components.yaml`, `traceability.yaml`, kalendár, stav izby, AC-UdrzbaAServis.

## Validation results
- PASS: `python -m unittest discover -s tests` = **174 testov OK** (pred zmenou 137).
- PASS: každý dokumentovaný kód contractu (200, 400, 401, 403, 503) je vyvolaný a žiadny navyše; cesta, operationId a parametre sa zhodujú s contractom.
- PASS: poradie kontrol 401, 403, 400, 503; 403 má prednosť pred 400.
- PASS: component boundaries: `vyhladavanie.py` nepoužíva `porty`, `udrzba_a_servis`, logovanie ani `print` (BR-020, DEC-10); existujúce testy hraníc prešli.
- PASS: zmena je iba čítanie; test SC-090 a unit test overujú, že rezervácia ani profil sa nezmenia.
- UNKNOWN: formálna validácia OpenAPI nástrojom (approval ju uvádza ako nevykonanú).
- Not applicable: deployable Artifact, nová technológia (DEC-8, deployment.yaml), ADR (nová významná voľba nevznikla; ADR-004 platí).

## Traceability summary
R-KomplexneVyhladavacieMoznosti → US-011/012 → BR-019..023, QR-009..011 → SC-079..098 → `vyhladatRezervacie` → `VyhladavanieRezervaciiSluzba` / `najdena_rezervacia_na_json` → testy.

| Pravidlo | Testy |
|---|---|
| BR-019 | SC-079..085 (akceptácia), `SluzbaTest.test_meno_je_ciastocna_zhoda` |
| BR-020 | SC-090, SC-098, `test_vyhladavanie_nic_nemeni`, `HraniceVyhladavaniaTest` |
| BR-021 | SC-082, 086, 087, 088, `test_prekrytie_obdobia_vratane_hranic`, `test_neplatne_vstupy_su_400` |
| BR-022 | SC-089, 091, 093, `test_zoradenie_od_potom_id` |
| BR-023, QR-010, QR-011 | SC-092, 094, 095 |
| QR-009 | SC-096, 097, 098 |

Návrh záznamov pre `traceability.yaml` (autoritatívny súbor, nemenila som ho): `vyhladavanie-rezervacii` → `tests/test_vyhladavanie_contract.py`; SC-079 → `tests/test_vyhladavanie_akceptacia.py` (SC-079..098); BR-019..023 → `tests/test_vyhladavanie_domena_uloziste.py`; AC-RecepciaARezervacie → `tests/test_vyhladavanie_domena_uloziste.py` (hranice).

## Rozhodnutia implementácie na kontrolu (spec ich neurčuje; contract sa nemení)
1. **Chýbajúci profil hosťa**: ak rezervácia odkazuje na profil, ktorý v úložisku nie je, služba vráti `menoHosta: null` (contract žiada string) a pri kritériu menoHosta ju nenájde. Spec to neurčuje; DO-ZaznamRezervacie.host je povinná referencia, takže ide o porušenú integritu dát, nie o business scenár. Ak sa má správať inak, treba rozhodnutie (Rule alebo Contract).
2. **Opakovaný parameter, prázdna hodnota, neznámy `stav`** sú 400 (contract: 400 pri neplatnom vstupe, N5). Neznáme query parametre sa ignorujú.
3. **Vlastníctvo profilov**: úložisko profilov je v AC-RecepciaARezervacie podľa DEC-11; vznik profilov je mimo rozsahu (DEC-3). `pridat` slúži iba na vloženie testovacích údajov.
4. **Zhoda mena**: normalizácia NFKD bez kombinačných znakov a `casefold`; znaky bez rozkladu (napr. „ł“, „ø“) sa nenormalizujú. Spec to neurčuje.
5. Prázdne meno hosťa z úložiska je platné a nájde sa iba podľa iných kritérií.

## Decision required / ADR
Žiadne DECISION REQUIRED nebolo potrebné; bod 1 je na tvoje potvrdenie, nie je blokujúci. ADR nevznikol.
Definition of Done: contract a acceptance testy prešli, traceability návrh je vyššie; chýba potvrdenie business významu človekom a aktualizácia `traceability.yaml`.

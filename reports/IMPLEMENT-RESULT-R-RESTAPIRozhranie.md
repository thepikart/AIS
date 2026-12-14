# IMPLEMENT_CHANGE výsledok – R-RESTAPIRozhranie

Mode: IMPLEMENT_CHANGE, specification baseline 0.10.0, B-02, contract `ota-rozhranie` 0.1.0.
Plán: [IMPLEMENT-PLAN](IMPLEMENT-PLAN-R-RESTAPIRozhranie.md). Candidate code čaká na VERIFY_CHANGE a na potvrdenie business významu človekom.

## Zmeny
| Súbor | Obsah |
|---|---|
| `src/integracna_brana/rest_api.py` | dve operácie contractu, API kľúč, chyby, HTTP server brány |
| `src/recepcia_a_rezervacie/prijem_objednavok.py` | vytvoritRezervaciuZObjednavky: platnosť, opakované doručenie, deň prijatia, prekrytie |
| `src/recepcia_a_rezervacie/domena.py`, `uloziste.py` | údaje o pôvode z OTA; atomické prijatie |
| `src/manazment_a_cenotvorba/sluzby.py` | čítanie aktívnych cenníkov bez roly |
| `tests/podpora.py`, `tests/test_ota_*.py` | 51 nových testov |
| `tests/test_hranice.py` | brána smie závisieť aj od recepcie a cenotvorby, iba v `rest_api.py` (ADR-010) |
| `spec/traceability/traceability.yaml` | 85 väzieb: operácie → scenáre → testy, rules → testy |

Approved contracts, `components.yaml`, `hotelova_aplikacia` a existujúce operácie sa nemenili.

## Quality gates
| Kontrola | Výsledok |
|---|---|
| `py -m unittest discover -s tests` | PASS, 365 testov |
| Acceptance test pre každý scenár SC-180..213 | PASS |
| Cesty, operationId, stavové kódy a polia voči approved contractu | PASS (kontrola textu YAML) |
| Hranice komponentov (`tests/test_hranice*.py`) | PASS |
| Validácia odpovedí voči OpenAPI 3.1 schéme | UNKNOWN (validátor nie je nainštalovaný) |
| HTTPS, NGINX, deployable Artifact | not applicable (DEC-14) |

## Implementačné voľby (v rámci contractu)
- Brána má vlastný HTTP server, lebo od nej nesmie závisieť žiadny komponent.
- Kľúče dostáva brána pri vytvorení ako `{kľúč: názov kanála}`; prázdny kľúč alebo kanál odmietne. Spúšťací program v repozitári nie je.
- Neznáma cesta je 404 a nesprávna metóda 405, ako v ostatných rozhraniach; kontroluje sa pred kľúčom.
- Zlyhanie úložiska profilov hosťa je 503 a rezervácia nevznikne.
- Veľkosť tela požiadavky sa neobmedzuje (specification limit neurčuje, DEC-10).

## Známe obmedzenia
- In-memory úložisko: po reštarte sa stratia rezervácie aj kontrola duplicít (ADR-004).
- Zrušenie rezervácie z OTA sa neposkytuje (DEC-4).
- Rezervácia na neexistujúcu izbu sa prijme (DEC-17). V kalendári obsadenosti sa zobrazí ako riadok s touto izbou, lebo kalendár zahŕňa všetky izby s rezerváciou v období. Tým sa opravuje riziko uvedené v DESIGN_CONTRACT reporte.
- Candidate code nemá vlastný limit neúspešných pokusov o kľúč (DEC-10).

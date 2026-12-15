"""Kontajner `monitorovanie` (SSW-MonitorovaciSystem): IT tickety a kontrola dostupnosti (ADR-012, ADR-013).

Každých 30 sekúnd jedna HTTP požiadavka na každý cieľ; ľubovoľná HTTP odpoveď znamená, že cieľ odpovie (BR-067).
"""
import http.client
import threading
import time
import traceback

from monitorovaci_system.rozhranie import RozhranieItTicketov, vytvor_server
from monitorovaci_system.sluzby import ItTicketySluzba, MonitorovanieSluzba
from monitorovaci_system.uloziste import PametoveUlozisteItTicketov

from .seeder import ukazkovy_it_ticket

PORT, INTERVAL, LIMIT = 8004, 30, 5
CIELE = {"HotelovaAplikacia": ("aplikacia", 8001), "IntegracnaBrana": ("aplikacia", 8003)}


def odpoveda(adresa):
    spojenie = http.client.HTTPConnection(*adresa, timeout=LIMIT)
    try:
        spojenie.request("GET", "/")
        spojenie.getresponse()
        return True
    except (OSError, http.client.HTTPException):
        return False
    finally:
        spojenie.close()


def kontrolovat(sluzba):
    while True:
        time.sleep(INTERVAL)
        try:
            sluzba.skontrolovat_dostupnost()
        except Exception:   # zlyhanie jednej kontroly nesmie zastaviť ďalšie
            traceback.print_exc()


def main():
    uloziste = PametoveUlozisteItTicketov()
    tickety = ItTicketySluzba(uloziste)
    ukazkovy_it_ticket(tickety)
    sluzba = MonitorovanieSluzba(uloziste, lambda ciel: odpoveda(CIELE[ciel]))
    threading.Thread(target=kontrolovat, args=(sluzba,), daemon=True).start()
    print("Monitorovanie beží.", flush=True)
    vytvor_server(RozhranieItTicketov(tickety), "0.0.0.0", PORT).serve_forever()


if __name__ == "__main__":
    main()

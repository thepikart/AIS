"""AC-IntegracnaBrana: implementuje port fakturácie na bankové transakcie (INT-015, ADR-009).

Brána iba číta z bankového systému a nič neukladá. Konkrétna banka a protokol sa neurčujú;
bankový systém je objekt s metódou nacitat(), v testoch náhrada.
"""
from fakturacia_a_uctovnictvo.porty import BankovySystemNedostupny, CitanieBankovychTransakcii


class BankoveVypisyCezBranu(CitanieBankovychTransakcii):
    def __init__(self, bankovy_system):
        self._banka = bankovy_system

    def nacitat(self):
        try:
            return self._banka.nacitat()
        except Exception as e:   # akékoľvek zlyhanie banky je pre fakturáciu nedostupnosť (N9)
            raise BankovySystemNedostupny() from e

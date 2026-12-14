"""AC-IntegracnaBrana: implementuje port fakturácie na odoslanie e-faktúry (INT-020, INT-021, ADR-011).

Brána nič neukladá. Protokol skutočného portálu sa neurčuje; portál je objekt s metódou odoslat(sprava),
ktorá vráti {"vysledok": ..., "dovod": ...}, v testoch náhrada.
"""
from fakturacia_a_uctovnictvo.porty import OdoslanieEFaktury, OdpovedPortalu, PortalNedostupny


def sprava_pre_portal(e):
    """Vstup portu statny-portal 0.1.0: presne údaje z BR-064."""
    return {
        "cisloFaktury": e.cislo_faktury,
        "vystaveneKedy": e.vystavene_kedy.isoformat(),
        "menoHosta": e.meno_hosta,
        "od": e.od.isoformat(),
        "do": e.do.isoformat(),
        "polozkyUbytovania": [{"typIzby": p.typ_izby, "cenaZaNoc": p.cena_za_noc, "pocetNoci": p.pocet_noci,
                               "suma": p.suma} for p in e.polozky_ubytovania],
        "polozkySpotreby": [{"nazovPolozky": p.nazov_polozky, "mnozstvo": p.mnozstvo,
                             "jednotkovaCena": p.jednotkova_cena, "suma": p.suma} for p in e.polozky_spotreby],
        "sumaSpolu": e.suma_spolu,
    }


class EFakturyCezBranu(OdoslanieEFaktury):
    def __init__(self, portal):
        self._portal = portal

    def odoslat(self, e_faktura):
        sprava = sprava_pre_portal(e_faktura)
        try:
            odpoved = self._portal.odoslat(sprava)
            return OdpovedPortalu(odpoved["vysledok"], odpoved["dovod"])
        except Exception as e:   # nedostupnosť, chýbajúca aj nečitateľná odpoveď (QR-025)
            raise PortalNedostupny() from e

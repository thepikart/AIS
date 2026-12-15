"""Kontajner `aplikacia`: Recepčné rozhranie, Rozhranie terminálu a REST API Integračnej brány (ADR-013).

Všetky tri servery zdieľajú in-memory úložiská (ADR-004), preto bežia v jednom procese.
"""
import os
import threading
from typing import NamedTuple

from evidencia_spotreby.sluzby import SpotrebaSluzba
from evidencia_spotreby.uloziste import PametoveUlozisteSpotreby
from fakturacia_a_uctovnictvo.e_faktury import EFakturaSluzba
from fakturacia_a_uctovnictvo.parovanie import ParovanieSluzba
from fakturacia_a_uctovnictvo.rozhranie_terminalu import RozhranieTerminalu
from fakturacia_a_uctovnictvo.sluzby import FakturaciaSluzba
from fakturacia_a_uctovnictvo.uloziste import PametoveUlozisteFaktur, PametoveUlozisteTransakcii
from hotelova_aplikacia.aktualny_stav_izieb import AktualnyStavIzieb
from hotelova_aplikacia.recepcne_rozhranie import RecepcneRozhranie, vytvor_server
from hotelova_aplikacia.vnutorne_volania import (CennikyPreFakturaciu, RezervaciaPreFakturaciu,
                                                 SpotrebaPreFakturaciu, StavIzbyOdUdrzby)
from integracna_brana.bankove_vypisy import BankoveVypisyCezBranu
from integracna_brana.e_faktury import EFakturyCezBranu
from integracna_brana.rest_api import OtaRozhranie, vytvor_server as vytvor_ota_server
from manazment_a_cenotvorba.sluzby import SpravaCennikovSluzba
from manazment_a_cenotvorba.uloziste import PametoveUlozisteCennikov
from recepcia_a_rezervacie.pre_fakturaciu import RezervaciaPreFakturaciuSluzba
from recepcia_a_rezervacie.prijem_objednavok import PrijemObjednavokSluzba
from recepcia_a_rezervacie.sluzby import KalendarObsadenostiSluzba, ObsadeneIzbySluzba
from recepcia_a_rezervacie.uloziste import PametoveUlozisteProfilovHosta, PametoveUlozisteRezervacii
from recepcia_a_rezervacie.vyhladavanie import VyhladavanieRezervaciiSluzba
from udrzba_a_servis.sluzby import (RealTimeStavIzbiebSluzba, ServisneTicketySluzba,
                                    SpravaUlohAPoziadaviekUdrzbySluzba)
from udrzba_a_servis.uloziste import PametoveUloziste, PametoveUlozisteStavovIzieb

from .nahrady import NahradaBanky, NahradaPortalu
from .seeder import naplnit

PORT_RECEPCIE, PORT_TERMINALU, PORT_BRANY = 8001, 8002, 8003


class Aplikacia(NamedTuple):
    recepcne: RecepcneRozhranie
    terminal: RozhranieTerminalu
    brana: OtaRozhranie
    rezervacie: PametoveUlozisteRezervacii
    profily: PametoveUlozisteProfilovHosta
    spotreba: PametoveUlozisteSpotreby
    servisne: ServisneTicketySluzba
    ulohy: SpravaUlohAPoziadaviekUdrzbySluzba
    stav_izieb: RealTimeStavIzbiebSluzba
    cenniky: SpravaCennikovSluzba
    fakturacia: FakturaciaSluzba
    parovanie: ParovanieSluzba
    banka: NahradaBanky


def zostavit(kluce_ota: dict) -> Aplikacia:
    tickety = PametoveUloziste()
    rezervacie = PametoveUlozisteRezervacii()
    profily = PametoveUlozisteProfilovHosta()
    spotreba = PametoveUlozisteSpotreby()
    faktury = PametoveUlozisteFaktur()

    servisne = ServisneTicketySluzba(tickety)
    ulohy = SpravaUlohAPoziadaviekUdrzbySluzba(tickety)
    stav_izieb = RealTimeStavIzbiebSluzba(PametoveUlozisteStavovIzieb())
    cenniky = SpravaCennikovSluzba(PametoveUlozisteCennikov())
    fakturacia = FakturaciaSluzba(
        faktury,
        RezervaciaPreFakturaciu(RezervaciaPreFakturaciuSluzba(rezervacie, profily)),
        CennikyPreFakturaciu(cenniky),
        SpotrebaPreFakturaciu(SpotrebaSluzba(spotreba)))
    banka = NahradaBanky()
    parovanie = ParovanieSluzba(PametoveUlozisteTransakcii(), faktury, BankoveVypisyCezBranu(banka))
    e_faktury = EFakturaSluzba(faktury, EFakturyCezBranu(NahradaPortalu()))

    recepcne = RecepcneRozhranie(
        servisne, ulohy, AktualnyStavIzieb(stav_izieb, ObsadeneIzbySluzba(rezervacie)),
        KalendarObsadenostiSluzba(rezervacie, StavIzbyOdUdrzby(stav_izieb)),
        VyhladavanieRezervaciiSluzba(rezervacie, profily),
        cenniky, fakturacia)
    brana = OtaRozhranie(kluce_ota, PrijemObjednavokSluzba(rezervacie, profily, StavIzbyOdUdrzby(stav_izieb)), cenniky)
    return Aplikacia(recepcne, RozhranieTerminalu(parovanie, e_faktury), brana, rezervacie, profily, spotreba,
                     servisne, ulohy, stav_izieb, cenniky, fakturacia, parovanie, banka)


def main():
    # Ukážkový kľúč kanála; skutočný by prišiel z konfigurácie (DEC-25).
    a = zostavit({os.environ.get("OTA_API_KLUC", "ukazkovy-kluc-booking"): "ukazkovy-kanal"})
    naplnit(a)
    servery = [vytvor_server(a.recepcne, "0.0.0.0", PORT_RECEPCIE),
               vytvor_server(a.terminal, "0.0.0.0", PORT_TERMINALU),
               vytvor_ota_server(a.brana, "0.0.0.0", PORT_BRANY)]
    for server in servery[1:]:
        threading.Thread(target=server.serve_forever, daemon=True).start()
    print("Aplikácia beží.", flush=True)
    servery[0].serve_forever()


if __name__ == "__main__":
    main()

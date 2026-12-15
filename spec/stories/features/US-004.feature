Feature: Zobrazenie stavu izby recepčným (US-004)

  @SC-020 @R-AutomatickaAktualizaciaStavuIzby @BR-006 @QR-003
  Scenario: Recepčný vidí zaznamenaný stav izby pri najbližšom čítaní
    Given pracovník údržby zaznamenal izbe stav "Pripravena"
    When recepčný zobrazí stav tejto izby
    Then recepčný vidí stav "Pripravena"

  @SC-022 @R-AutomatickaAktualizaciaStavuIzby @BR-006 @QR-004
  Scenario: Recepčný nemôže zmeniť stav izby
    Given izba má stav "VUdrzbe"
    When recepčný sa pokúsi zaznamenať stav izby "Pripravena"
    Then stav izby zostane "VUdrzbe"
    And recepčný je informovaný o chýbajúcom oprávnení

  @SC-027 @R-AutomatickaAktualizaciaStavuIzby @BR-009
  Scenario: Izba bez zaznamenaného stavu je pripravená
    Given pre izbu ešte nikto nezaznamenal stav
    When recepčný zobrazí stav tejto izby
    Then recepčný vidí stav "Pripravena"

  @SC-029 @R-AutomatickaAktualizaciaStavuIzby @QR-004
  Scenario: Neprihlásený používateľ nevidí stav izby
    Given používateľ nie je prihlásený do hotelovej aplikácie
    When sa pokúsi zobraziť stav izby
    Then stav izby sa nezobrazí
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-030 @R-AutomatickaAktualizaciaStavuIzby @BR-006 @BR-009
  Scenario: Recepčný vidí zoznam izieb so zaznamenaným stavom
    Given pracovník údržby zaznamenal stav izieb 101 a 205
    When recepčný zobrazí zoznam stavov izieb
    Then recepčný vidí izby 101 a 205 s ich stavom

  @SC-031 @R-AutomatickaAktualizaciaStavuIzby @BR-006 @QR-004
  Scenario: Používateľ bez oprávnenia nevidí stav izby
    Given používateľ je prihlásený s rolou, ktorá nie je recepčný ani pracovník údržby
    When sa pokúsi zobraziť stav izby
    Then stav izby sa nezobrazí
    And používateľ je informovaný o chýbajúcom oprávnení

  @SC-032 @R-AutomatickaAktualizaciaStavuIzby @QR-003
  Scenario: Nedostupná služba stavu izieb pri čítaní stavu
    Given služba stavu izieb je dočasne nedostupná
    When recepčný zobrazí stav izby
    Then recepčný vidí chybovú hlášku
    And môže akciu zopakovať ručne

  @SC-254 @R-AutomatickaAktualizaciaStavuIzby @BR-075
  Scenario: Nedostupné rezervácie pri zobrazení stavu izby
    Given služba rezervácií je dočasne nedostupná
    When recepčný zobrazí stav izby
    Then recepčný vidí chybovú hlášku

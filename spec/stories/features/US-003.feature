Feature: Zaznamenanie stavu izby pracovníkom údržby (US-003)

  @SC-018 @R-AutomatickaAktualizaciaStavuIzby @BR-006 @BR-008
  Scenario: Pracovník údržby zaznamená izbu ako pripravenú
    Given izba má stav "VUdrzbe"
    When pracovník údržby zaznamená stav izby "Pripravena"
    Then stav izby je "Pripravena"

  @SC-019 @R-AutomatickaAktualizaciaStavuIzby @BR-006 @BR-008
  Scenario: Pracovník údržby zaznamená izbu ako v údržbe
    Given izba má stav "Pripravena"
    When pracovník údržby zaznamená stav izby "VUdrzbe"
    Then stav izby je "VUdrzbe"

  @SC-021 @R-AutomatickaAktualizaciaStavuIzby @BR-006 @QR-003
  Scenario: Pracovník údržby vidí zaznamenaný stav izby pri najbližšom čítaní
    Given pracovník údržby zaznamenal izbe stav "VUdrzbe"
    When pracovník údržby zobrazí stav tejto izby
    Then pracovník údržby vidí stav "VUdrzbe"

  @SC-023 @R-AutomatickaAktualizaciaStavuIzby @QR-003
  Scenario: Nedostupná služba stavu izieb pri zázname stavu
    Given služba stavu izieb je dočasne nedostupná
    When pracovník údržby zaznamená stav izby "Pripravena"
    Then pracovník údržby vidí chybovú hlášku
    And môže akciu zopakovať ručne

  @SC-024 @R-AutomatickaAktualizaciaStavuIzby @BR-007
  Scenario: Uzavretie servisného ticketu nezmení stav izby
    Given izba má stav "VUdrzbe"
    And servisný ticket tejto izby je v stave "Vykonavana"
    When pracovník údržby uzavrie servisný ticket
    Then stav izby zostane "VUdrzbe"

  @SC-025 @R-AutomatickaAktualizaciaStavuIzby @BR-008
  Scenario: Zaznamenanie rovnakého stavu je zamietnuté
    Given izba má stav "Pripravena"
    When pracovník údržby sa pokúsi zaznamenať stav izby "Pripravena"
    Then stav izby sa nezmení
    And pracovník údržby je informovaný o zamietnutí neplatného prechodu

  @SC-026 @R-AutomatickaAktualizaciaStavuIzby @BR-008
  Scenario: Neplatná hodnota stavu izby je zamietnutá
    Given izba má stav "VUdrzbe"
    When pracovník údržby sa pokúsi zaznamenať stav izby, ktorý nie je "Pripravena" ani "VUdrzbe"
    Then stav izby zostane "VUdrzbe"
    And pracovník údržby je informovaný o neplatnom vstupe

  @SC-028 @R-AutomatickaAktualizaciaStavuIzby @BR-010
  Scenario: Posledná zmena stavu izby je zaznamenaná
    Given izba má stav "VUdrzbe"
    When pracovník údržby zaznamená stav izby "Pripravena"
    Then pri izbe je zaznamenaná rola pracovníka údržby a čas poslednej zmeny

  @SC-251 @R-AutomatickaAktualizaciaStavuIzby @BR-008
  Scenario: Pracovník údržby zaznamená upratanie
    Given izba 102 je pripravená na upratanie
    When pracovník údržby zaznamená, že izba je pripravená
    Then stav izby je "Pripravena"

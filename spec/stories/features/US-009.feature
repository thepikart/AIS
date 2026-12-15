Feature: Zápis check-inu (US-009)

  @SC-052 @BR-014
  Scenario: Recepčný zapíše check-in
    Given izba 101 má rezerváciu v stave "Rezervovana" a stav "Pripravena"
    When recepčný zapíše check-in tejto rezervácie
    Then rezervácia je v stave "Ubytovana"
    And recepčný vidí izbu 101 ako obsadenú

  @SC-053 @BR-015
  Scenario: Check-in nezmení zaznamenaný stav izby
    Given izba 101 má rezerváciu v stave "Rezervovana" a stav "Pripravena"
    When recepčný zapíše check-in tejto rezervácie
    Then stav izby 101 zostane "Pripravena"

  @SC-054 @BR-015
  Scenario: Check-in do izby v údržbe sa zamietne
    Given izba 104 má rezerváciu v stave "Rezervovana" a stav "VUdrzbe"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Rezervovana"
    And recepčný je informovaný o dôvode zamietnutia

  @SC-055 @BR-014
  Scenario: Opakovaný check-in sa zamietne
    Given rezervácia je v stave "Ubytovana"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Ubytovana"

  @SC-056 @BR-014
  Scenario: Check-in neznámej rezervácie sa zamietne
    Given rezervácia s daným identifikátorom neexistuje
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And recepčný je informovaný, že rezervácia neexistuje

  @SC-057 @BR-014
  Scenario: Check-in odhlásenej rezervácie sa zamietne
    Given rezervácia je v stave "Odhlasena"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Odhlasena"

  @SC-058 @BR-016
  Scenario: Check-in zaznamená rolu a čas poslednej zmeny pobytu
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When recepčný zapíše check-in tejto rezervácie
    Then rezervácia eviduje rolu recepčný a čas zmeny

  @SC-059 @BR-014 @QR-007
  Scenario: Pracovník údržby nemôže zapísať check-in
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When pracovník údržby sa pokúsi zapísať check-in
    Then rezervácia zostane v stave "Rezervovana"
    And pracovník údržby je informovaný o chýbajúcom oprávnení

  @SC-060 @QR-006
  Scenario: Nedostupný stav izby pri check-ine
    Given stav izieb je dočasne nedostupný
    And izba 101 má rezerváciu v stave "Rezervovana"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa nevykoná
    And rezervácia zostane v stave "Rezervovana"
    And recepčný vidí chybovú hlášku a môže akciu zopakovať ručne

  @SC-061 @BR-018
  Scenario: Súbežný check-in tej istej rezervácie
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When dvaja recepční súčasne zapíšu check-in tejto rezervácie
    Then uspeje prvý zápis a rezervácia je v stave "Ubytovana"
    And druhý zápis sa zamietne

  @SC-062 @BR-018
  Scenario: Check-in je možný v ľubovoľný deň voči obdobiu rezervácie
    Given izba 101 má rezerváciu v stave "Rezervovana" na dni 10. až 12.
    When recepčný zapíše check-in tejto rezervácie v deň 8.
    Then rezervácia je v stave "Ubytovana"

  @SC-074 @R-InteraktivnyKalendarObsadenosti @QR-007
  Scenario: Neprihlásený používateľ nemôže zapísať check-in
    Given používateľ nie je prihlásený do hotelovej aplikácie
    And izba 101 má rezerváciu v stave "Rezervovana"
    When sa pokúsi zapísať check-in tejto rezervácie
    Then rezervácia zostane v stave "Rezervovana"
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-247 @BR-075 @BR-076
  Scenario: Check-in obsadí izbu
    Given izba 101 má rezerváciu v stave "Rezervovana"
    When recepčný zapíše check-in tejto rezervácie
    Then izba 101 je obsadená

  @SC-250 @BR-077
  Scenario: Check-in do neupratanej izby sa zamietne
    Given izba 102 je pripravená na upratanie
    And izba 102 má rezerváciu v stave "Rezervovana"
    When recepčný zapíše check-in tejto rezervácie
    Then check-in sa zamietne
    And rezervácia zostane v stave "Rezervovana"

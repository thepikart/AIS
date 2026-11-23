Feature: Zápis check-outu (US-010)

  @SC-063 @BR-014
  Scenario: Recepčný zapíše check-out
    Given izba 102 má rezerváciu v stave "Ubytovana"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia je v stave "Odhlasena"
    And recepčný vidí izbu 102 ako neobsadenú

  @SC-064 @BR-015
  Scenario: Check-out nezmení stav izby a nekontroluje ho
    Given izba 102 má rezerváciu v stave "Ubytovana" a stav "VUdrzbe"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia je v stave "Odhlasena"
    And stav izby 102 zostane "VUdrzbe"

  @SC-065 @BR-014
  Scenario: Check-out rezervácie, ktorá nie je ubytovaná, sa zamietne
    Given rezervácia je v stave "Rezervovana"
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And rezervácia zostane v stave "Rezervovana"

  @SC-066 @BR-014
  Scenario: Opakovaný check-out sa zamietne
    Given rezervácia je v stave "Odhlasena"
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And rezervácia zostane v stave "Odhlasena"

  @SC-067 @BR-014
  Scenario: Check-out neznámej rezervácie sa zamietne
    Given rezervácia s daným identifikátorom neexistuje
    When recepčný zapíše check-out tejto rezervácie
    Then check-out sa zamietne
    And recepčný je informovaný, že rezervácia neexistuje

  @SC-068 @QR-006
  Scenario: Check-out nezávisí od stavu izieb
    Given stav izieb je dočasne nedostupný
    And izba 102 má rezerváciu v stave "Ubytovana"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia je v stave "Odhlasena"

  @SC-069 @BR-018
  Scenario: Check-out je možný v ľubovoľný deň voči obdobiu rezervácie
    Given izba 102 má rezerváciu v stave "Ubytovana" na dni 10. až 12.
    When recepčný zapíše check-out tejto rezervácie v deň 15.
    Then rezervácia je v stave "Odhlasena"

  @SC-075 @R-InteraktivnyKalendarObsadenosti @BR-014 @QR-007
  Scenario: Pracovník údržby nemôže zapísať check-out
    Given izba 102 má rezerváciu v stave "Ubytovana"
    When pracovník údržby sa pokúsi zapísať check-out
    Then rezervácia zostane v stave "Ubytovana"
    And pracovník údržby je informovaný o chýbajúcom oprávnení

  @SC-076 @R-InteraktivnyKalendarObsadenosti @QR-007
  Scenario: Neprihlásený používateľ nemôže zapísať check-out
    Given používateľ nie je prihlásený do hotelovej aplikácie
    And izba 102 má rezerváciu v stave "Ubytovana"
    When sa pokúsi zapísať check-out tejto rezervácie
    Then rezervácia zostane v stave "Ubytovana"
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-077 @R-InteraktivnyKalendarObsadenosti @QR-006
  Scenario: Nedostupná služba rezervácií pri check-oute
    Given služba rezervácií je dočasne nedostupná
    When recepčný zapíše check-out rezervácie
    Then check-out sa nevykoná
    And recepčný vidí chybovú hlášku a môže akciu zopakovať ručne

  @SC-078 @R-InteraktivnyKalendarObsadenosti @BR-016
  Scenario: Check-out zaznamená rolu a čas poslednej zmeny pobytu
    Given izba 102 má rezerváciu v stave "Ubytovana"
    When recepčný zapíše check-out tejto rezervácie
    Then rezervácia eviduje rolu recepčný a čas zmeny

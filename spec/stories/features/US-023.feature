Feature: Čítanie aktívnych cenníkov (US-023)

  @SC-198 @BR-059
  Scenario: Kanál číta aktívne cenníky
    Given existuje cenník v stave "Aktivny"
    When OTA kanál s platným kľúčom prečíta cenníky
    Then dostane jeho názov, obdobie a tarify
    And nedostane údaje o poslednej zmene

  @SC-199 @BR-059
  Scenario: Koncept sa neposkytuje
    Given existuje jeden cenník v stave "Aktivny" a jeden v stave "Koncept"
    When OTA kanál prečíta cenníky
    Then dostane iba aktívny cenník

  @SC-200 @BR-059
  Scenario: Žiadny aktívny cenník
    Given neexistuje cenník v stave "Aktivny"
    When OTA kanál prečíta cenníky
    Then dostane prázdny zoznam

  @SC-201 @BR-059
  Scenario: Čítanie nič nemení
    Given existuje cenník v stave "Aktivny"
    When OTA kanál ho prečíta
    Then cenník ani údaje o jeho poslednej zmene sa nezmenia

  @SC-202 @BR-054 @QR-021
  Scenario Outline: Cenníky bez platného kľúča
    Given volajúci <kluc>
    When sa pokúsi prečítať cenníky
    Then dostane informáciu, že nemá oprávnenie
    And nedostane žiadne ceny

    Examples:
      | kluc                   |
      | nepredloží kľúč        |
      | predloží cudzí reťazec |

  @SC-203 @QR-022
  Scenario: Nedostupné cenníky
    Given evidencia cenníkov je dočasne nedostupná
    When OTA kanál prečíta cenníky
    Then dostane informáciu, že služba je nedostupná

  @SC-204 @QR-021
  Scenario: Kľúč sa neposkytuje
    When OTA kanál dostane ľubovoľnú odpoveď
    Then odpoveď neobsahuje žiadny API kľúč

  @SC-205 @BR-054
  Scenario: Prihlásený pracovník hotela bez kľúča
    Given používateľ je prihlásený ako recepčný
    When sa pokúsi odoslať objednávku cez rozhranie pre OTA bez kľúča
    Then objednávka sa zamietne ako neoprávnená

Feature: Čítanie cenníkov (US-015)

  @SC-116 @BR-030
  Scenario: Účtovník číta aj cenník v stave Koncept
    Given cenník "Leto" je v stave "Koncept"
    When účtovník zobrazí jeho detail
    Then vidí názov, obdobie, tarify a stav cenníka

  @SC-117 @BR-030 @QR-012
  Scenario Outline: Účtovník nemôže meniť cenníky
    Given účtovník je prihlásený
    When sa pokúsi o <akcia>
    Then akcia sa nevykoná
    And je informovaný o chýbajúcom oprávnení

    Examples:
      | akcia                |
      | vytvorenie cenníka   |
      | úpravu cenníka       |
      | zmazanie cenníka     |
      | aktiváciu cenníka    |
      | deaktiváciu cenníka  |

  @SC-118 @QR-012
  Scenario: Recepčný nemá prístup k cenníkom
    Given používateľ je prihlásený ako recepčný
    When sa pokúsi zobraziť cenníky
    Then cenníky sa nezobrazia
    And je informovaný o chýbajúcom oprávnení

  @SC-119 @QR-012
  Scenario: Neprihlásený používateľ nemá prístup
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť cenníky
    Then cenníky sa nezobrazia
    And je informovaný, že sa musí prihlásiť

  @SC-122 @BR-032
  Scenario: Zoznam obsahuje všetky cenníky v určenom poradí
    Given existuje aktívny cenník "Leto" od 1.6.
    And existuje cenník "Jar" v stave "Koncept" od 1.3.
    When účtovník zobrazí zoznam cenníkov
    Then vidí cenníky v poradí "Jar", "Leto"
    And pri každom vidí všetky údaje vrátane poslednej zmeny

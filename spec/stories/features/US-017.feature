Feature: Čítanie faktúr a oprávnenia (US-017)

  @SC-145 @BR-039 @QR-016
  Scenario: Zobrazenie vystavenej faktúry
    Given existuje vystavená faktúra
    When účtovník ju zobrazí
    Then vidí všetky údaje faktúry vrátane roly a času vystavenia

  @SC-146 @QR-015 @QR-016
  Scenario Outline: Iná rola nemá prístup k faktúram
    Given používateľ je prihlásený ako <rola>
    When sa pokúsi vystaviť alebo zobraziť faktúru
    Then akcia sa nevykoná
    And je informovaný o chýbajúcom oprávnení

    Examples:
      | rola              |
      | recepčný          |
      | pracovník údržby  |
      | hotelový manažér  |

  @SC-147 @QR-015
  Scenario: Neprihlásený používateľ
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť faktúru
    Then faktúra sa nezobrazí
    And je informovaný, že sa musí prihlásiť

  @SC-152 @BR-043
  Scenario: Zoznam faktúr podľa času vystavenia
    Given existujú dve vystavené faktúry
    When účtovník zobrazí zoznam faktúr
    Then vidí obe so všetkými údajmi, staršiu ako prvú

  @SC-153 @BR-043
  Scenario: Prázdny zoznam faktúr
    Given neexistuje žiadna faktúra
    When účtovník zobrazí zoznam faktúr
    Then vidí prázdny zoznam

  @SC-154 @BR-044
  Scenario: Neexistujúca faktúra
    Given faktúra s číslom "2026-9999" neexistuje
    When účtovník ju zobrazí
    Then je informovaný, že faktúra neexistuje

  @SC-155 @BR-044
  Scenario: Oprávnenie sa kontroluje pred existenciou
    Given používateľ je prihlásený ako recepčný
    When sa pokúsi vystaviť faktúru pre neznámu rezerváciu
    Then je informovaný o chýbajúcom oprávnení

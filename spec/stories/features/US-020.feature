Feature: Čítanie transakcií (US-020)

  @SC-171 @BR-052
  Scenario: Zoznam podľa dátumu a identifikátora
    Given existujú spárované aj nespárované transakcie
    When účtovník zobrazí zoznam
    Then vidí všetky, zoradené podľa dátumu a potom identifikátora

  @SC-172 @BR-052
  Scenario: Detail spárovanej transakcie
    Given platba je spárovaná s faktúrou "2026-0001"
    When účtovník ju zobrazí
    Then vidí jej údaje, číslo faktúry, spôsob párovania a rolu a čas poslednej zmeny

  @SC-173 @BR-052
  Scenario: Prázdny zoznam
    Given neexistuje žiadna transakcia
    When účtovník zobrazí zoznam
    Then vidí prázdny zoznam

  @SC-174 @QR-018
  Scenario Outline: Iná rola nemá prístup
    Given používateľ je prihlásený ako <rola>
    When sa pokúsi načítať, zobraziť, spárovať transakciu alebo zrušiť párovanie
    Then akcia sa nevykoná
    And je informovaný o chýbajúcom oprávnení

    Examples:
      | rola             |
      | recepčný         |
      | pracovník údržby |
      | hotelový manažér |

  @SC-175 @QR-018
  Scenario: Neprihlásený používateľ
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť transakcie
    Then nezobrazia sa a je informovaný, že sa musí prihlásiť

  @SC-176 @BR-053
  Scenario: Oprávnenie sa kontroluje pred existenciou
    Given používateľ je prihlásený ako recepčný
    When sa pokúsi zobraziť neexistujúcu transakciu
    Then je informovaný o chýbajúcom oprávnení

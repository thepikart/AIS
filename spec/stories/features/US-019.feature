Feature: Ručné párovanie a zrušenie (US-019)

  Background:
    Given účtovník je prihlásený
    And existuje faktúra "2026-0001" so sumou 265 EUR

  @SC-166 @BR-050
  Scenario: Ručné spárovanie platby bez variabilného symbolu
    Given nespárovaná platba 265 EUR nemá variabilný symbol a faktúra nie je uhradená
    When účtovník ju spáruje s faktúrou "2026-0001"
    Then platba je spárovaná s faktúrou "2026-0001" ručne

  @SC-167 @BR-050
  Scenario Outline: Ručné párovanie sa zamietne
    Given <stav>
    When účtovník skúsi platbu spárovať s faktúrou "2026-0001"
    Then párovanie sa nezmení
    And účtovník je informovaný o dôvode

    Examples:
      | stav                                      |
      | nespárovaná platba má sumu 200 EUR        |
      | faktúra už má spárovanú inú platbu        |
      | platba už je spárovaná                    |

  @SC-168 @BR-050
  Scenario Outline: Neznámy záznam
    Given <co> neexistuje
    When účtovník skúsi párovanie
    Then je informovaný, že <co> neexistuje

    Examples:
      | co         |
      | transakcia |
      | faktúra    |

  @SC-169 @BR-050
  Scenario: Súbežné ručné párovanie jednej faktúry
    Given dve nespárované platby po 265 EUR a neuhradená faktúra "2026-0001"
    When obe sa s ňou párujú súčasne
    Then uspeje práve jeden pokus a druhý sa zamietne

  @SC-170 @BR-051
  Scenario Outline: Zrušenie párovania
    Given platba je spárovaná <sposob> s faktúrou "2026-0001"
    When účtovník párovanie zruší
    Then platba je evidovaná ako nespárovaná
    And faktúra "2026-0001" sa nezmení

    Examples:
      | sposob      |
      | automaticky |
      | ručne       |

  @SC-178 @BR-051
  Scenario: Zrušenie na nespárovanej transakcii
    Given transakcia je nespárovaná
    When účtovník zruší jej párovanie
    Then pokus sa zamietne a je informovaný, že transakcia nie je spárovaná

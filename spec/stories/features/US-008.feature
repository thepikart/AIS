Feature: Detail izby a dňa (US-008)

  @SC-049 @BR-013 @BR-017 @QR-008
  Scenario: Detail izby a dňa s rezerváciou
    Given izba 101 má v deň 11. rezerváciu v stave "Rezervovana" na dni 10. až 12.
    When recepčný zobrazí detail izby 101 a dňa 11.
    Then recepčný vidí identifikátor rezervácie, dni od a do a stav rezervácie
    And recepčný nevidí údaje hosťa

  @SC-050 @BR-017
  Scenario: Detail dňa s dvoma rezerváciami
    Given izba 107 má v deň 12. dve rezervácie
    When recepčný zobrazí detail izby 107 a dňa 12.
    Then recepčný vidí obe rezervácie s ich stavom

  @SC-051 @BR-017
  Scenario: Detail dňa bez rezervácie
    Given izba 101 nemá v deň 20. žiadnu rezerváciu
    When recepčný zobrazí detail izby 101 a dňa 20.
    Then recepčný vidí, že izba nie je v ten deň rezervovaná ani obsadená

  @SC-070 @R-InteraktivnyKalendarObsadenosti @QR-007
  Scenario: Neprihlásený používateľ nevidí detail izby a dňa
    Given používateľ nie je prihlásený do hotelovej aplikácie
    When sa pokúsi zobraziť detail izby 101 a dňa 11.
    Then detail sa nezobrazí
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-071 @R-InteraktivnyKalendarObsadenosti @QR-007
  Scenario: Pracovník údržby nemá prístup k detailu izby a dňa
    Given používateľ je prihlásený s rolou pracovník údržby
    When sa pokúsi zobraziť detail izby 101 a dňa 11.
    Then detail sa nezobrazí
    And používateľ je informovaný o chýbajúcom oprávnení

  @SC-072 @R-InteraktivnyKalendarObsadenosti @BR-017
  Scenario: Detail s neplatným dňom sa zamietne
    Given recepčný je prihlásený
    When recepčný zobrazí detail izby 101 a dňa, ktorý nie je platný dátum
    Then detail sa nezobrazí
    And recepčný je informovaný o neplatnom dni

  @SC-073 @R-InteraktivnyKalendarObsadenosti @QR-006
  Scenario: Nedostupný stav izby pri zobrazení detailu
    Given stav izieb je dočasne nedostupný
    When recepčný zobrazí detail izby 101 a dňa 11.
    Then detail sa nezobrazí
    And recepčný vidí chybovú hlášku a môže akciu zopakovať ručne

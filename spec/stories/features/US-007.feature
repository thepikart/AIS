Feature: Kalendár obsadenosti (US-007)

  @SC-036 @BR-012
  Scenario: Izba s rezerváciou v stave Rezervovana je v dňoch rezervácie rezervovaná
    Given izba 101 má rezerváciu v stave "Rezervovana" na dni 10. až 12.
    When recepčný zobrazí kalendár pre obdobie 9. až 13.
    Then recepčný vidí izbu 101 ako rezervovanú v dňoch 10., 11. a 12.
    And recepčný nevidí izbu 101 ako rezervovanú v dňoch 9. a 13.

  @SC-037 @BR-012
  Scenario: Izba s rezerváciou v stave Ubytovana je obsadená
    Given izba 102 má rezerváciu v stave "Ubytovana" na dni 10. až 12.
    When recepčný zobrazí kalendár pre obdobie 10. až 12.
    Then recepčný vidí izbu 102 ako obsadenú v dňoch 10., 11. a 12.

  @SC-038 @BR-012
  Scenario: Odhlásená rezervácia izbu nerezervuje ani neobsadzuje
    Given izba 103 má rezerváciu v stave "Odhlasena" na dni 10. až 12.
    When recepčný zobrazí kalendár pre obdobie 10. až 12.
    Then recepčný nevidí izbu 103 ako rezervovanú ani obsadenú

  @SC-039 @BR-012
  Scenario: Prekrývajúce sa rezervácie sú viditeľné naraz
    Given izba 107 má rezerváciu v stave "Ubytovana" na dni 10. až 12.
    And izba 107 má rezerváciu v stave "Rezervovana" na dni 12. až 14.
    When recepčný zobrazí kalendár pre obdobie 10. až 14.
    Then recepčný vidí izbu 107 v deň 12. ako obsadenú aj rezervovanú

  @SC-040 @BR-012
  Scenario: Izba v údržbe je blokovaná
    Given izba 104 má aktuálny stav "VUdrzbe"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný vidí izbu 104 ako blokovanú

  @SC-041 @BR-012
  Scenario: Pripravená izba a izba bez záznamu stavu nie sú blokované
    Given izba 105 má stav "Pripravena"
    And pre izbu 106 ešte nikto nezaznamenal stav
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný nevidí izbu 105 ani izbu 106 ako blokovanú

  @SC-042 @BR-013 @QR-008
  Scenario: Kalendár nezobrazuje údaje hosťa
    Given izba 101 má rezerváciu hosťa v stave "Rezervovana"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný nevidí v kalendári údaje hosťa

  @SC-043 @BR-017
  Scenario: Kalendár zobrazuje izby s rezerváciou alebo záznamom stavu v období
    Given izba 101 má rezerváciu v období
    And izba 105 má zaznamenaný stav
    And izba 200 nemá v období rezerváciu ani záznam stavu
    When recepčný zobrazí kalendár pre toto obdobie
    Then recepčný vidí izby 101 a 105
    And recepčný nevidí izbu 200

  @SC-044 @BR-017
  Scenario: Obdobie s začiatkom po konci sa zamietne
    Given recepčný je prihlásený
    When recepčný zvolí obdobie od 14. do 10.
    Then kalendár sa nezobrazí
    And recepčný je informovaný o neplatnom období

  @SC-045 @QR-007
  Scenario: Pracovník údržby nemá prístup ku kalendáru
    Given používateľ je prihlásený s rolou pracovník údržby
    When sa pokúsi zobraziť kalendár obsadenosti
    Then kalendár sa nezobrazí
    And používateľ je informovaný o chýbajúcom oprávnení

  @SC-046 @QR-007
  Scenario: Neprihlásený používateľ nevidí kalendár
    Given používateľ nie je prihlásený do hotelovej aplikácie
    When sa pokúsi zobraziť kalendár obsadenosti
    Then kalendár sa nezobrazí
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-047 @QR-006
  Scenario: Nedostupný stav izby pri zobrazení kalendára
    Given stav izieb je dočasne nedostupný
    When recepčný zobrazí kalendár obsadenosti
    Then kalendár sa nezobrazí
    And recepčný vidí chybovú hlášku a môže akciu zopakovať ručne

  @SC-048 @QR-006 @QR-003
  Scenario: Stav izby VUdrzbe je v kalendári viditeľný pri najbližšom čítaní
    Given pracovník údržby zaznamenal izbe 104 stav "VUdrzbe"
    When recepčný zobrazí kalendár obsadenosti
    Then recepčný vidí izbu 104 ako blokovanú

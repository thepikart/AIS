Feature: Stav odoslania e-faktúry (US-025)

  @SC-228 @BR-060
  Scenario: Zistenie stavu odoslania
    Given účtovník je prihlásený
    And portál už faktúru "2026-0001" prijal
    When účtovník zobrazí stav jej odoslania
    Then vidí, že je prijatá, kedy a ktorou rolou bola odoslaná

Feature: Aktuálny stav servisného ticketu pre recepciu (US-005)

  @SC-033 @R-RealTimeAktualizaciaUloh @BR-001 @BR-002 @QR-005
  Scenario: Recepčný vidí zmenu stavu ticketu pri najbližšom zobrazení
    Given pracovník údržby prevzal servisný ticket
    When recepčný si zobrazí servisný ticket
    Then recepčný vidí stav "Prijata"

Feature: Zistenie výpadku (US-026)

  @SC-232 @BR-067 @BR-068
  Scenario: Nedostupný cieľ vytvorí IT ticket
    Given pre Integračnú bránu neexistuje otvorený automatický IT ticket
    When kontrola zistí, že Integračná brána neodpovedá
    Then vznikne IT ticket v stave "Otvoreny" pre Integračnú bránu

  @SC-233 @BR-067
  Scenario: Dostupný cieľ nevytvorí IT ticket
    Given Hotelová aplikácia odpovedá
    When prebehne kontrola
    Then pre Hotelovú aplikáciu nevznikne IT ticket

  @SC-234 @BR-068
  Scenario: Pokračujúci výpadok nevytvorí ďalší ticket
    Given pre Hotelovú aplikáciu existuje otvorený automatický IT ticket
    When kontrola zistí, že Hotelová aplikácia neodpovedá
    Then ďalší IT ticket nevznikne

  @SC-235 @BR-068
  Scenario: Nový výpadok po vyriešení vytvorí nový ticket
    Given automatický IT ticket Integračnej brány je v stave "Vyrieseny"
    When kontrola zistí, že Integračná brána neodpovedá
    Then vznikne nový IT ticket

  @SC-236 @BR-069
  Scenario: Obnovenie ticket neuzavrie
    Given pre Integračnú bránu existuje otvorený IT ticket
    When kontrola zistí, že Integračná brána odpovedá
    Then IT ticket ostane v stave "Otvoreny"

  @SC-237 @BR-068
  Scenario: Ručný ticket nebráni automatickému
    Given pre Hotelovú aplikáciu existuje iba otvorený ručne založený IT ticket
    When kontrola zistí, že Hotelová aplikácia neodpovedá
    Then vznikne automatický IT ticket

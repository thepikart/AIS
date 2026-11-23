Feature: Zobrazenie nájdených rezervácií (US-012)

  @SC-091 @BR-022 @QR-011
  Scenario: Výsledok obsahuje určené údaje rezervácie
    Given rezervácia R-100 pre izbu 101 trvá od 10. do 12. a je v stave "Rezervovana"
    And rezervácia R-100 patrí hosťovi "Ján Novák"
    When recepčný vyhľadá rezerváciu R-100
    Then recepčný vidí identifikátor, izbu, dni od a do, stav rezervácie a meno hosťa

  @SC-092 @BR-023 @QR-011
  Scenario: Výsledok neobsahuje ďalšie údaje hosťa
    Given rezervácia R-100 patrí hosťovi s ďalšími osobnými údajmi
    When recepčný vyhľadá rezerváciu R-100
    Then recepčný vidí meno hosťa
    And recepčný nevidí iné údaje hosťa

  @SC-093 @BR-022
  Scenario: Výsledok je zoradený podľa začiatku rezervácie a potom podľa identifikátora
    Given rezervácia R-200 trvá od 5. do 6.
    And rezervácia R-100 trvá od 10. do 12.
    And rezervácia R-101 trvá od 10. do 11.
    When recepčný vyhľadá rezervácie pre obdobie 1. až 31.
    Then recepčný vidí rezervácie v poradí R-200, R-100, R-101

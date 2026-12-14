Feature: Odoslanie e-faktúry (US-024)

  Background:
    Given existuje vystavená faktúra "2026-0001"

  @SC-219 @BR-060 @BR-061
  Scenario: Účtovník odošle vystavenú faktúru
    Given účtovník je prihlásený
    When vyžiada odoslanie faktúry "2026-0001" na štátny portál
    Then portál dostane e-faktúru s číslom "2026-0001"
    And účtovník dostane informáciu, že bola prijatá

  @SC-220 @BR-061
  Scenario: Neexistujúca faktúra
    Given faktúra "2026-9999" neexistuje
    When účtovník vyžiada jej odoslanie
    Then dostane informáciu, že faktúra neexistuje
    And portál nedostane nič

  @SC-221 @BR-060 @QR-024
  Scenario Outline: Odoslanie bez oprávnenia
    Given používateľ <prihlasenie>
    When sa pokúsi odoslať faktúru "2026-0001" na portál
    Then akcia sa zamietne
    And portál nedostane nič

    Examples:
      | prihlasenie                        |
      | nie je prihlásený                  |
      | je prihlásený ako recepčný         |
      | je prihlásený ako hotelový manažér |

  @SC-222 @BR-062
  Scenario: Odoslanie nemení obsah faktúry
    When účtovník odošle faktúru "2026-0001" na portál
    Then faktúra má rovnaké údaje ako pred odoslaním

  @SC-223 @BR-060
  Scenario: Vystavenie faktúry nič neodosiela
    Given existuje odhlásená rezervácia bez faktúry
    When účtovník vystaví faktúru
    Then portál nedostane nič
    And nová faktúra je neodoslaná

  @SC-224 @BR-063
  Scenario: Opakované odoslanie prijatej faktúry
    Given portál už faktúru "2026-0001" prijal
    When účtovník ju odošle znova
    Then akcia sa zamietne
    And portál nedostane ďalšiu e-faktúru

  @SC-225 @QR-025
  Scenario: Portál je nedostupný
    Given štátny portál je dočasne nedostupný
    When účtovník odošle faktúru "2026-0001"
    Then dostane informáciu, že služba je nedostupná
    And stav odoslania sa nezmení

  @SC-226 @QR-025
  Scenario: Zopakovanie po výpadku
    Given predchádzajúce odoslanie zlyhalo pre nedostupnosť portálu
    When ho účtovník po obnovení zopakuje
    Then portál faktúru prijme

  @SC-227 @BR-063
  Scenario: Portál faktúru odmietne
    Given portál e-faktúru odmietne
    When účtovník odošle faktúru "2026-0001"
    Then dostane informáciu o odmietnutí a jeho dôvod
    And faktúru môže odoslať znova

  @SC-229 @QR-025
  Scenario: Portál neodpovie
    Given portál e-faktúru dostane, ale neodpovie
    When účtovník odošle faktúru "2026-0001"
    Then dostane informáciu, že služba je nedostupná
    And stav odoslania sa nezmení

  @SC-230 @BR-064
  Scenario: E-faktúra obsahuje iba určené údaje
    When účtovník odošle faktúru "2026-0001" na portál
    Then portál dostane číslo faktúry, čas vystavenia, meno hosťa, obdobie, položky ubytovania, položky spotreby a sumu spolu
    And nedostane izbu, rezerváciu ani údaj o tom, kto faktúru vystavil

  @SC-231 @BR-065
  Scenario: Súbežné odoslanie tej istej faktúry
    Given faktúra "2026-0001" je neodoslaná
    When ju dvaja účtovníci odošlú súčasne
    Then uspeje iba prvý pokus a druhý sa zamietne
    And portál dostane e-faktúru práve raz

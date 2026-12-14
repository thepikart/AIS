Feature: Opakované doručenie a nedostupnosť (US-022)

  @SC-192 @BR-057 @QR-022
  Scenario: Rovnaká objednávka znova
    Given kanál už odoslal objednávku "A-1" a vznikla rezervácia
    When odošle objednávku "A-1" s rovnakým obsahom
    Then dostane tú istú rezerváciu
    And ďalšia rezervácia nevznikne

  @SC-193 @BR-057
  Scenario: Rovnaké číslo s iným obsahom
    Given kanál už odoslal objednávku "A-1"
    When odošle objednávku "A-1" s iným dátumom do
    Then objednávka sa zamietne ako konflikt
    And pôvodná rezervácia sa nezmení

  @SC-194 @BR-057
  Scenario: Rovnaké číslo objednávky od iného kanála
    Given prvý kanál odoslal objednávku "A-1"
    When druhý kanál odošle objednávku "A-1" na voľnú izbu
    Then vznikne samostatná rezervácia

  @SC-195 @BR-057 @BR-058
  Scenario: Opakované doručenie po začiatku pobytu
    Given kanál odoslal objednávku a jej dátum od je už v minulosti
    When odošle ju znova s rovnakým obsahom
    Then dostane existujúcu rezerváciu

  @SC-196 @BR-058 @QR-022
  Scenario: Nedostupná služba
    Given evidencia rezervácií je dočasne nedostupná
    When OTA kanál odošle platnú objednávku
    Then dostane informáciu, že služba je nedostupná
    And nič sa neuloží

  @SC-197 @QR-022
  Scenario: Zopakovanie po výpadku
    Given predchádzajúce odoslanie zlyhalo pre nedostupnosť služby
    When OTA kanál odošle tú istú objednávku po obnovení služby
    Then vznikne práve jedna rezervácia

  @SC-209 @BR-057
  Scenario: Typ izby sa porovnáva bez ohľadu na veľkosť písmen
    Given kanál už odoslal objednávku "A-1" s typom izby "Dvojlôžková"
    When odošle ju znova s typom izby "dvojlôžková" a inak rovnakým obsahom
    Then dostane tú istú rezerváciu

  @SC-210 @BR-057
  Scenario: Meno hosťa sa porovnáva presne
    Given kanál už odoslal objednávku "A-1" s menom "Ján Novák"
    When odošle ju znova s menom "ján novák"
    Then objednávka sa zamietne ako konflikt

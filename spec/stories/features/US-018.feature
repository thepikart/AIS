Feature: Načítanie a automatické párovanie (US-018)

  Background:
    Given účtovník je prihlásený
    And existuje faktúra "2026-0001" so sumou 265 EUR bez spárovanej transakcie

  @SC-158 @BR-047
  Scenario: Platba sa spáruje automaticky
    Given bankový systém eviduje prichádzajúcu platbu 265 EUR s variabilným symbolom "20260001"
    When účtovník načíta transakcie
    Then platba je spárovaná s faktúrou "2026-0001" automaticky
    And faktúra sa nezmení

  @SC-159 @BR-047
  Scenario Outline: Nezhoda ponechá platbu nespárovanú
    Given bankový systém eviduje platbu so sumou <suma> EUR a variabilným symbolom "<vs>"
    When účtovník načíta transakcie
    Then platba je evidovaná ako nespárovaná

    Examples:
      | suma   | vs       |
      | 264,99 | 20260001 |
      | 265    | 20269999 |
      | 265    |          |

  @SC-160 @BR-047
  Scenario: Dve platby pre jednu faktúru
    Given bankový systém eviduje dve platby po 265 EUR s variabilným symbolom "20260001" z 1.12. a 2.12.
    When účtovník načíta transakcie
    Then spárovaná je platba z 1.12.
    And platba z 2.12. je nespárovaná

  @SC-161 @BR-045
  Scenario: Už uložená platba sa neuloží znova
    Given platba s identifikátorom "TX-1" je už uložená
    When účtovník načíta transakcie a banka vráti "TX-1" znova
    Then "TX-1" je evidovaná iba raz a jej spárovanie sa nezmení

  @SC-162 @BR-046
  Scenario Outline: Platba mimo rozsahu sa neuloží
    Given bankový systém eviduje <platba>
    When účtovník načíta transakcie
    Then platba sa neuloží

    Examples:
      | platba             |
      | odchádzajúcu platbu |
      | platbu v CZK        |

  @SC-163 @BR-046
  Scenario Outline: Neplatná platba nezablokuje ostatné
    Given bankový systém eviduje jednu platnú platbu a jednu platbu, ktorá má <chyba>
    When účtovník načíta transakcie
    Then platná platba sa uloží a neplatná sa preskočí

    Examples:
      | chyba                          |
      | chýbajúci identifikátor        |
      | chýbajúci dátum                |
      | sumu nad 1 000 000 000 EUR     |
      | sumu s 3 desatinnými miestami  |
      | variabilný symbol nad 10 znakov |
      | meno platiteľa nad 200 znakov  |

  @SC-164 @BR-048
  Scenario: Platba pred vystavením faktúry ostane nespárovaná
    Given nespárovaná platba bola načítaná skôr, než vznikla faktúra, ktorej zodpovedá
    When účtovník znova načíta transakcie
    Then platba ostane nespárovaná

  @SC-165 @BR-049 @QR-020
  Scenario: Nedostupný bankový systém
    Given bankový systém je dočasne nedostupný
    When účtovník načíta transakcie
    Then nič sa neuloží
    And účtovník vidí chybu a môže akciu zopakovať ručne

  @SC-177 @BR-049
  Scenario: Do preskočených sa rátajú iba už uložené a neplatné platby
    Given banka vráti jednu novú platnú, jednu už uloženú, jednu neplatnú, jednu odchádzajúcu platbu, jednu v CZK a jednu so sumou 0
    When účtovník načíta transakcie
    Then výsledok uvádza 1 novú a 2 preskočené

  @SC-179 @BR-047
  Scenario Outline: Variabilný symbol sa musí zhodovať presne
    Given platba 265 EUR má variabilný symbol "<vs>"
    When účtovník načíta transakcie
    Then platba je nespárovaná

    # ␠ = medzera (Gherkin medzery na okraji bunky orezáva)
    Examples:
      | vs         |
      | 0020260001 |
      | 20260001␠  |
      | 2026-0001  |

Feature: Vystavenie faktúry (US-016)

  @SC-128 @BR-035 @BR-037
  Scenario: Faktúra za ubytovanie a spotrebu
    Given rezervácia v stave "Odhlasena" má typ izby "dvojlôžková" od 10.6. do 12.6.
    And aktívny cenník pre toto obdobie má pre "dvojlôžková" cenu 80 EUR za noc
    And k rezervácii patrí spotreba "Obed", 2 kusy po 12,50 EUR
    When účtovník vystaví faktúru
    Then faktúra obsahuje 3 noci po 80 EUR a spotrebu "Obed" za 25 EUR
    And suma spolu je 265 EUR
    And faktúra obsahuje číslo, čas vystavenia, idRezervacie, meno hosťa, izbu, od a do
    And faktúra je v stave "Vystavena"

  @SC-129 @BR-037
  Scenario: Rezervácia bez spotreby
    Given odhlásená rezervácia s oceniteľným pobytom nemá žiadnu spotrebu
    When účtovník vystaví faktúru
    Then faktúra vznikne bez položiek spotreby

  @SC-130 @BR-035
  Scenario: Pobyt cez dva aktívne cenníky
    Given odhlásená rezervácia "dvojlôžková" trvá od 30.8. do 2.9.
    And aktívny cenník do 31.8. má cenu 80 EUR a aktívny cenník od 1.9. cenu 60 EUR
    When účtovník vystaví faktúru
    Then 2 noci sú ocenené po 80 EUR a 2 noci po 60 EUR
    And suma za ubytovanie je 280 EUR

  @SC-131 @BR-035
  Scenario: Pobyt na jediný deň
    Given odhlásená rezervácia má od aj do 10.6. a cena za noc je 80 EUR
    When účtovník vystaví faktúru
    Then za ubytovanie je účtovaná 1 noc za 80 EUR

  @SC-132 @BR-035
  Scenario: Typ izby sa porovnáva bez ohľadu na veľkosť písmen
    Given odhlásená rezervácia má typ izby " Dvojlôžková "
    And aktívny cenník má tarifu pre "dvojlôžková"
    When účtovník vystaví faktúru
    Then pobyt je ocenený touto tarifou

  @SC-133 @BR-036
  Scenario: Noc bez aktívneho cenníka
    Given pre jednu noc odhlásenej rezervácie neexistuje aktívny cenník
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, ktorý údaj chýba

  @SC-134 @BR-035 @BR-036
  Scenario: Cenník v stave Koncept sa nepoužije
    Given obdobie rezervácie pokrýva iba cenník v stave "Koncept"
    When účtovník vystaví faktúru
    Then faktúra nevznikne

  @SC-135 @BR-036
  Scenario: Cenník nemá tarifu pre typ izby
    Given aktívny cenník nemá tarifu pre typ izby rezervácie
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, že chýba cena pre typ izby

  @SC-136 @BR-036
  Scenario: Rezervácia bez typu izby
    Given odhlásená rezervácia nemá určený typ izby
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, že chýba typ izby

  @SC-137 @BR-034
  Scenario Outline: Neodhlásená rezervácia sa nefakturuje
    Given rezervácia je v stave "<stav>"
    When účtovník vystaví faktúru
    Then faktúra nevznikne

    Examples:
      | stav        |
      | Rezervovana |
      | Ubytovana   |

  @SC-138 @BR-034
  Scenario: Neznáma rezervácia
    Given požadovaná rezervácia neexistuje
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, že rezervácia neexistuje

  @SC-139 @BR-034
  Scenario: Druhá faktúra pre tú istú rezerváciu
    Given pre rezerváciu už existuje faktúra
    When účtovník ju skúsi vystaviť znova
    Then pokus sa zamietne
    And existuje iba pôvodná faktúra

  @SC-140 @BR-034
  Scenario: Súbežné vystavenie
    Given pre odhlásenú rezerváciu nie je faktúra
    When dva pokusy o vystavenie prebehnú súčasne
    Then vznikne práve jedna faktúra a druhý pokus sa zamietne

  @SC-141 @BR-038
  Scenario: Neskoršie zmeny faktúru nemenia
    Given pre rezerváciu je vystavená faktúra
    When sa potom zmení cenník alebo pribudne spotreba
    Then faktúra obsahuje pôvodné položky a sumu

  @SC-142 @BR-034
  Scenario: Check-out faktúru nevystaví
    Given rezervácia je v stave "Ubytovana"
    When recepčný zapíše check-out
    Then pre rezerváciu nevznikne faktúra

  @SC-143 @QR-017
  Scenario Outline: Nedostupný zdroj údajov
    Given <zdroj> je dočasne nedostupný
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník vidí chybu a môže akciu zopakovať ručne

    Examples:
      | zdroj               |
      | zdroj rezervácií    |
      | zdroj cenníkov      |
      | zdroj spotreby      |

  @SC-144 @QR-017
  Scenario: Nedostupná fakturácia
    Given fakturácia je dočasne nedostupná
    When účtovník vystaví faktúru
    Then vidí chybu a môže akciu zopakovať ručne

  @SC-148 @BR-040
  Scenario: Čísla faktúr idú v rade za rok
    Given posledná faktúra vystavená v roku 2026 má číslo "2026-0001"
    When účtovník v roku 2026 vystaví ďalšiu faktúru
    Then faktúra má číslo "2026-0002"

  @SC-149 @BR-040
  Scenario: Nový rok začína nový rad
    Given v roku 2027 ešte nebola vystavená žiadna faktúra
    When účtovník vystaví faktúru
    Then faktúra má číslo "2027-0001"

  @SC-150 @BR-041
  Scenario Outline: Neplatný konzumný lístok zabráni vystaveniu
    Given k odhlásenej rezervácii patrí konzumný lístok, ktorý má <chyba>
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, ktorý údaj je neplatný

    Examples:
      | chyba                                |
      | prázdny názov položky                |
      | množstvo 0                           |
      | desatinné množstvo                   |
      | cenu 0 EUR                           |
      | cenu s 3 desatinnými miestami        |
      | množstvo 10 001                      |
      | cenu 100 000,01 EUR                  |

  @SC-157 @BR-035
  Scenario: Tarifa nad limit sa nefakturuje
    Given aktívny cenník má pre typ izby rezervácie cenu vyššiu ako 100 000 EUR za noc
    When účtovník vystaví faktúru
    Then faktúra nevznikne
    And účtovník je informovaný, že cena za noc je neplatná

  @SC-151 @BR-042
  Scenario: Noci s rovnakou cenou tvoria jednu položku
    Given odhlásená rezervácia cez dva aktívne cenníky má všetky noci za 80 EUR
    When účtovník vystaví faktúru
    Then faktúra má jednu položku ubytovania so všetkými nocami

Feature: Odoslanie rezervácie (US-021)

  @SC-180 @BR-055
  Scenario: Objednávka vytvorí rezerváciu
    Given izba 101 nemá rezerváciu od 10. do 12. júna budúceho roka
    When OTA kanál s platným kľúčom odošle úplnú objednávku na toto obdobie
    Then vznikne rezervácia v stave "Rezervovana"
    And kanál dostane jej identifikátor
    And recepčný ju vyhľadá podľa mena hosťa

  @SC-181 @BR-055 @QR-023
  Scenario: Rezervácia eviduje pôvod a odpoveď neobsahuje osobné údaje
    When OTA kanál odošle platnú objednávku
    Then rezervácia eviduje kanál, číslo objednávky a čas prijatia
    And odpoveď neobsahuje meno hosťa

  @SC-182 @BR-054 @QR-021
  Scenario Outline: Volanie bez platného kľúča
    Given volajúci <kluc>
    When odošle objednávku
    Then objednávka sa zamietne ako neoprávnená
    And žiadna rezervácia nevznikne

    Examples:
      | kluc                  |
      | nepredloží kľúč       |
      | predloží cudzí reťazec |

  @SC-183 @BR-055
  Scenario Outline: Neúplná alebo neplatná objednávka
    Given objednávka <chyba>
    When OTA kanál ju odošle
    Then objednávka sa zamietne ako neplatná
    And žiadna rezervácia nevznikne

    Examples:
      | chyba                                   |
      | nemá číslo objednávky                   |
      | nemá izbu                               |
      | nemá typ izby                           |
      | nemá dátum od                           |
      | nemá dátum do                           |
      | nemá meno hosťa                         |
      | má dátum do skorší ako od               |
      | začína v deň dávno pred prijatím        |
      | má číslo objednávky dlhšie ako 100 znakov |
      | má typ izby dlhší ako 100 znakov        |
      | má meno hosťa dlhšie ako 200 znakov     |
      | má izbu dlhšiu ako 10 znakov            |

  @SC-184 @BR-055
  Scenario: Jednodňová rezervácia
    When OTA kanál odošle objednávku, ktorej dátum od aj do je ten istý budúci deň
    Then vznikne rezervácia v stave "Rezervovana"

  @SC-185 @BR-056
  Scenario Outline: Prekrytie s existujúcou rezerváciou
    Given izba 101 má rezerváciu od 10. do 12. v stave <stav>
    When OTA kanál odošle inú objednávku na izbu 101 od 12. do 14.
    Then objednávka sa zamietne ako konflikt
    And žiadna rezervácia nevznikne

    Examples:
      | stav          |
      | "Rezervovana" |
      | "Ubytovana"   |

  @SC-186 @BR-056
  Scenario: Nadväzujúce obdobie
    Given izba 101 má rezerváciu od 10. do 12. v stave "Rezervovana"
    When OTA kanál odošle objednávku na izbu 101 od 13. do 14.
    Then vznikne rezervácia

  @SC-187 @BR-056
  Scenario: Odhlásená rezervácia izbu neblokuje
    Given izba 101 má na budúce dni rezerváciu v stave "Odhlasena"
    When OTA kanál odošle objednávku na izbu 101 na tie isté dni
    Then vznikne rezervácia

  @SC-188 @BR-055 @BR-078
  Scenario: Izba v údržbe sa neprijme
    Given izba 104 je v stave "VUdrzbe"
    When OTA kanál odošle platnú objednávku na izbu 104
    Then objednávka sa zamietne ako konflikt
    And žiadna rezervácia nevznikne

  @SC-189 @BR-056
  Scenario: Súbežné objednávky na tú istú izbu
    Given izba 101 je v požadovanom období voľná
    When dva kanály súčasne odošlú objednávky na prekrývajúce sa obdobie
    Then uspeje práve jedna
    And druhá sa zamietne ako konflikt

  @SC-190 @BR-058
  Scenario: Kľúč sa kontroluje pred údajmi
    When volajúci bez platného kľúča odošle neúplnú objednávku
    Then objednávka sa zamietne ako neoprávnená

  @SC-191 @BR-058
  Scenario: Údaje sa kontrolujú pred prekrytím
    Given izba 101 je v požadovanom období obsadená
    When OTA kanál odošle na toto obdobie objednávku bez mena hosťa
    Then objednávka sa zamietne ako neplatná

  @SC-206 @R-RESTAPIRozhranie
  Scenario: Odpoveď obsahuje iba identifikátor a stav
    When OTA kanál odošle platnú objednávku
    Then dostane iba identifikátor rezervácie a jej stav

  @SC-207 @BR-055 @BR-056
  Scenario: Medzery na okrajoch izbu nerozlišujú
    Given izba 101 má rezerváciu od 10. do 12. v stave "Rezervovana"
    When OTA kanál odošle objednávku na izbu " 101 " od 11. do 13.
    Then objednávka sa zamietne ako konflikt

  @SC-208 @BR-055
  Scenario Outline: Údaj iba z medzier je neplatný
    Given objednávka má <udaj> vyplnený iba medzerami
    When OTA kanál ju odošle
    Then objednávka sa zamietne ako neplatná
    And žiadna rezervácia nevznikne

    Examples:
      | udaj             |
      | číslo objednávky |
      | izbu             |
      | typ izby         |
      | meno hosťa       |

  @SC-211 @BR-055
  Scenario: Každá rezervácia má vlastný profil hosťa
    Given existuje rezervácia hosťa s menom "Ján Novák"
    When OTA kanál odošle ďalšiu objednávku s menom "Ján Novák" na voľnú izbu
    Then nová rezervácia má vlastný profil hosťa
    And pôvodný profil sa nezmení

  @SC-212 @BR-055
  Scenario: Deň prijatia sa určuje v UTC
    Given je 10. júna 23:30 UTC a v hoteli je už 11. júna
    When OTA kanál odošle objednávku so začiatkom 10. júna
    Then vznikne rezervácia

  @SC-213 @BR-055
  Scenario: Začiatok pred dňom prijatia v UTC
    Given je 10. júna 00:30 UTC
    When OTA kanál odošle objednávku so začiatkom 9. júna
    Then objednávka sa zamietne ako neplatná

  @SC-214 @BR-055
  Scenario: Pobyt na 90 dní sa prijme
    When OTA kanál odošle objednávku od 1. januára do 31. marca 2027
    Then vznikne rezervácia v stave "Rezervovana"

  @SC-215 @BR-055
  Scenario: Pobyt dlhší ako 90 dní sa zamietne
    When OTA kanál odošle objednávku od 1. januára do 1. apríla 2027
    Then objednávka sa zamietne ako neplatná
    And žiadna rezervácia nevznikne

  @SC-216 @QR-021
  Scenario: Priveľká objednávka
    When OTA kanál s platným kľúčom odošle požiadavku väčšiu ako 16 KB
    Then objednávka sa zamietne ako neplatná
    And žiadna rezervácia nevznikne

  @SC-217 @QR-021 @BR-058
  Scenario: Obsah požiadavky bez platného kľúča sa nespracúva
    Given volajúci nepredloží platný kľúč
    When začne posielať veľkú požiadavku
    Then je hneď zamietnutý ako neoprávnený

  @SC-218 @QR-021
  Scenario: Nedokončená požiadavka
    Given OTA kanál začal posielať objednávku a nedokončil ju
    When uplynie 10 sekúnd
    Then spojenie sa ukončí
    And žiadna rezervácia nevznikne

  @SC-249 @BR-078
  Scenario: Rezervácia izby v údržbe
    Given izba 103 je v údržbe
    When booking kanál odošle rezerváciu pre izbu 103
    Then rezervácia je zamietnutá
    And žiadna rezervácia nevznikne

  @SC-255 @BR-057 @BR-078
  Scenario: Opakované doručenie po zaznamenaní údržby
    Given objednávka pre izbu 103 už bola prijatá
    And izba 103 je v údržbe
    When OTA kanál doručí tú istú objednávku znova
    Then dostane pôvodnú rezerváciu

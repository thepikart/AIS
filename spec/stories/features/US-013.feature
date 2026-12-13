Feature: Vytvorenie, úprava a zmazanie cenníka (US-013)

  @SC-100 @BR-025
  Scenario: Vytvorenie cenníka
    Given hotelový manažér je prihlásený
    When vytvorí cenník "Leto" od 1.6. do 31.8. s tarifou "dvojlôžková" za 80 EUR
    Then cenník "Leto" existuje v stave "Koncept"

  @SC-101 @BR-025
  Scenario: Cenník platný jediný deň
    Given hotelový manažér je prihlásený
    When vytvorí platný cenník od 1.6. do 1.6.
    Then cenník existuje v stave "Koncept"

  @SC-102 @BR-026
  Scenario Outline: Neplatný cenník sa neuloží
    Given hotelový manažér je prihlásený
    When vytvorí cenník, ktorý má <chyba>
    Then cenník sa neuloží
    And manažér je informovaný o neplatnom údaji

    Examples:
      | chyba                               |
      | prázdny názov                       |
      | názov iba z medzier                 |
      | žiadnu tarifu                       |
      | dve tarify pre rovnaký typ izby     |
      | tarifu s prázdnym typom izby        |
      | tarifu s typom izby iba z medzier   |
      | tarifu s cenou 0 EUR                |
      | tarifu so zápornou cenou            |
      | tarifu s cenou s 3 desatinnými miestami |
      | začiatok platnosti po jej konci     |

  @SC-103 @BR-027
  Scenario: Úprava cenníka v stave Koncept
    Given cenník "Leto" je v stave "Koncept" s tarifou "dvojlôžková" za 80 EUR
    When manažér zmení cenu tarify na 90 EUR
    Then cenník "Leto" obsahuje tarifu "dvojlôžková" za 90 EUR

  @SC-104 @BR-026
  Scenario: Neplatná úprava nezmení cenník
    Given cenník "Leto" je v stave "Koncept" s tarifou "dvojlôžková" za 80 EUR
    When manažér zmení cenu tarify na 0 EUR
    Then úprava sa zamietne
    And cena tarify zostane 80 EUR

  @SC-156 @BR-026
  Scenario: Cena nad limit sa zamietne
    Given hotelový manažér zadáva cenník s cenou za noc vyššou ako 100 000 EUR
    When cenník uloží
    Then cenník sa nevytvorí ani nezmení
    And je informovaný o neplatnom údaji

  @SC-105 @BR-027
  Scenario: Aktívny cenník sa nedá upraviť
    Given cenník "Leto" je v stave "Aktivny"
    When manažér ho skúsi upraviť
    Then úprava sa zamietne ako nepovolená v aktuálnom stave
    And cenník sa nezmení

  @SC-106 @BR-027
  Scenario: Zmazanie cenníka v stave Koncept
    Given cenník "Leto" je v stave "Koncept"
    When manažér ho zmaže
    Then cenník "Leto" už neexistuje

  @SC-107 @BR-027
  Scenario: Aktívny cenník sa nedá zmazať
    Given cenník "Leto" je v stave "Aktivny"
    When manažér ho skúsi zmazať
    Then zmazanie sa zamietne
    And cenník "Leto" existuje

  @SC-108 @BR-031
  Scenario: Pri súbežných úpravách platí posledný zápis
    Given dvaja manažéri zobrazili cenník "Leto" v stave "Koncept"
    And prvý uložil cenu tarify 90 EUR
    When druhý uloží cenu tarify 95 EUR
    Then cena tarify je 95 EUR

  @SC-120 @QR-013
  Scenario: Služba je nedostupná
    Given správa cenníkov je dočasne nedostupná
    When manažér uloží cenník
    Then vidí chybovú hlášku a môže akciu zopakovať ručne

  @SC-121 @BR-028 @QR-014
  Scenario: Zaznamenanie poslednej zmeny
    Given cenník "Leto" je v stave "Koncept"
    When manažér upraví jeho názov
    Then pri cenníku je zaznamenaná rola hotelový manažér a čas tejto zmeny

  @SC-123 @BR-032
  Scenario: Zoznam bez cenníkov je prázdny
    Given neexistuje žiadny cenník
    When manažér zobrazí zoznam cenníkov
    Then vidí prázdny zoznam

  @SC-124 @BR-026
  Scenario: Rovnaký typ izby s inou veľkosťou písmen a medzerami sa zamietne
    Given hotelový manažér je prihlásený
    When vytvorí cenník s tarifami pre "Dvojlôžková" a " dvojlôžková "
    Then cenník sa neuloží

  @SC-125 @BR-025
  Scenario: Dva cenníky s rovnakým názvom
    Given existuje cenník "Leto"
    When manažér vytvorí ďalší platný cenník "Leto"
    Then existujú dva samostatné cenníky "Leto"

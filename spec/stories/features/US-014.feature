Feature: Aktivácia a deaktivácia cenníka (US-014)

  @SC-109 @BR-029
  Scenario: Aktivácia cenníka
    Given cenník "Leto" je v stave "Koncept"
    And žiadny aktívny cenník sa s jeho obdobím neprekrýva
    When manažér ho aktivuje
    Then cenník "Leto" je v stave "Aktivny"

  @SC-110 @BR-029
  Scenario: Aktivácia cenníka so spoločným dňom platnosti sa zamietne
    Given aktívny cenník "Leto" platí od 1.6. do 31.8.
    And cenník "Jeseň" v stave "Koncept" platí od 31.8. do 30.11.
    When manažér aktivuje cenník "Jeseň"
    Then aktivácia sa zamietne
    And cenník "Jeseň" zostane v stave "Koncept"

  @SC-111 @BR-029
  Scenario: Aktivácia nadväzujúceho cenníka
    Given aktívny cenník "Leto" platí od 1.6. do 31.8.
    And cenník "Jeseň" v stave "Koncept" platí od 1.9. do 30.11.
    When manažér aktivuje cenník "Jeseň"
    Then cenník "Jeseň" je v stave "Aktivny"

  @SC-112 @BR-029
  Scenario: Aktivácia cenníka s minulým obdobím
    Given cenník v stave "Koncept" má celé obdobie v minulosti a neprekrýva sa s aktívnym cenníkom
    When manažér ho aktivuje
    Then cenník je v stave "Aktivny"

  @SC-113 @BR-027
  Scenario: Deaktivácia cenníka
    Given cenník "Leto" je v stave "Aktivny"
    When manažér ho deaktivuje
    Then cenník "Leto" je v stave "Koncept"

  @SC-114 @BR-027
  Scenario: Opakovaná aktivácia sa zamietne
    Given cenník "Leto" je v stave "Aktivny"
    When manažér ho znova aktivuje
    Then aktivácia sa zamietne ako nepovolená v aktuálnom stave

  @SC-115 @BR-027
  Scenario: Deaktivácia cenníka v stave Koncept sa zamietne
    Given cenník "Leto" je v stave "Koncept"
    When manažér ho deaktivuje
    Then deaktivácia sa zamietne ako nepovolená v aktuálnom stave

  @SC-126 @BR-033
  Scenario: Neexistujúci cenník
    Given požadovaný cenník neexistuje
    When manažér ho skúsi aktivovať
    Then je informovaný, že cenník neexistuje

  @SC-127 @BR-028
  Scenario: Aktivácia sa zaznamená ako posledná zmena
    Given cenník "Leto" je v stave "Koncept"
    When manažér ho aktivuje
    Then účtovník pri cenníku vidí rolu hotelový manažér a čas aktivácie

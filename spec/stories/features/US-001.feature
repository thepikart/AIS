Feature: Evidencia nahlásených požiadaviek na údržbu (US-001)

  @SC-001 @R-EvidenciaServisnychTicketov @BR-001
  Scenario: Zaevidovanie nahlásenej požiadavky
    Given bola nahlásená požiadavka na údržbu izby
    When recepčný zaeviduje nahlásenú požiadavku s číslom izby a popisom
    Then existuje servisný ticket v stave "Nahlasena" s údajmi nahlásenej požiadavky
    And servisný ticket je dostupný pracovníkovi údržby

  @SC-002 @R-EvidenciaServisnychTicketov
  Scenario: Zaevidovanie s chýbajúcim povinným údajom
    Given bola nahlásená požiadavka na údržbu izby
    When recepčný zaeviduje požiadavku bez čísla izby
    Then servisný ticket nie je vytvorený
    And recepčný je informovaný o chýbajúcom povinnom údaji

  @SC-005 @R-EvidenciaServisnychTicketov @BR-001 @QR-002
  Scenario: Recepčný sa pokúsi zmeniť stav ticketu
    Given existuje servisný ticket
    When recepčný sa pokúsi zmeniť stav servisného ticketu
    Then zmena stavu nie je vykonaná
    And recepčný je informovaný, že na túto akciu nemá oprávnenie

  @SC-007 @R-EvidenciaServisnychTicketov @BR-001
  Scenario: Recepčný vidí zaevidovaný ticket
    Given existuje servisný ticket v stave "Prijata"
    When recepčný si zobrazí servisný ticket
    Then recepčný vidí číslo izby, popis a stav "Prijata"

  @SC-008 @R-EvidenciaServisnychTicketov @BR-004
  Scenario: Duplicitné nahlásenie tej istej poruchy je povolené
    Given existuje servisný ticket pre izbu so zadaným popisom
    When recepčný zaeviduje ďalšiu požiadavku pre tú istú izbu a poruchu
    Then existujú dva samostatné servisné tickety v stave "Nahlasena"

  @SC-011 @R-EvidenciaServisnychTicketov @QR-001
  Scenario: Nedostupná evidencia pri zaevidovaní
    Given služba evidencie servisných ticketov je dočasne nedostupná
    When recepčný zaeviduje nahlásenú požiadavku
    Then recepčné rozhranie zobrazí chybu
    And servisný ticket nie je vytvorený
    And recepčný môže zaevidovanie zopakovať

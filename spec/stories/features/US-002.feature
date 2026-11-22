Feature: Sledovanie a spracovanie servisného ticketu (US-002)

  @SC-003 @R-EvidenciaServisnychTicketov @BR-002
  Scenario: Prevzatie servisného ticketu pracovníkom údržby
    Given servisný ticket je v stave "Nahlasena"
    When pracovník údržby prevezme servisný ticket
    Then stav servisného ticketu je "Prijata"

  @SC-004 @R-EvidenciaServisnychTicketov @BR-002
  Scenario: Neplatná zmena stavu ticketu
    Given servisný ticket je v stave "Nahlasena"
    When pracovník údržby sa pokúsi zmeniť stav priamo na "Vyriesena"
    Then stav servisného ticketu sa nezmení
    And pracovník údržby je informovaný o zamietnutí neplatného prechodu

  @SC-006 @R-EvidenciaServisnychTicketov @BR-002
  Scenario: Začatie vykonávania údržby
    Given servisný ticket je v stave "Prijata"
    When pracovník údržby začne vykonávať údržbu
    Then stav servisného ticketu je "Vykonavana"

  @SC-013 @R-EvidenciaServisnychTicketov @BR-002
  Scenario: Vyriešenie servisného ticketu
    Given servisný ticket je v stave "Vykonavana"
    When pracovník údržby uzavrie servisný ticket
    Then stav servisného ticketu je "Vyriesena"

  @SC-009 @R-EvidenciaServisnychTicketov @BR-002 @QR-002
  Scenario: Pracovník údržby nemôže vytvoriť servisný ticket
    Given bola nahlásená požiadavka na údržbu izby
    When pracovník údržby sa pokúsi vytvoriť servisný ticket
    Then servisný ticket nie je vytvorený
    And pracovník údržby je informovaný, že na túto akciu nemá oprávnenie

  @SC-010 @R-EvidenciaServisnychTicketov @BR-003
  Scenario: Zmena stavu je zaznamenaná
    Given servisný ticket je v stave "Nahlasena"
    When pracovník údržby prevezme servisný ticket
    Then stav servisného ticketu je "Prijata"
    And je zaznamenaný pracovník údržby a čas zmeny stavu

  @SC-012 @R-EvidenciaServisnychTicketov @BR-005
  Scenario: Súbežné prevzatie ticketu dvoma pracovníkmi
    Given servisný ticket je v stave "Nahlasena"
    When dvaja pracovníci údržby súčasne prevezmú servisný ticket
    Then ticket prevezme iba jeden z nich a stav je "Prijata"
    And druhý pracovník údržby je informovaný o zamietnutí

  @SC-014 @R-EvidenciaServisnychTicketov @BR-002
  Scenario: Pracovník údržby vidí servisné tickety
    Given existujú servisné tickety
    When pracovník údržby si zobrazí zoznam servisných ticketov
    Then pracovník údržby vidí tickety s číslom izby, popisom a stavom

  @SC-015 @R-EvidenciaServisnychTicketov @BR-002
  Scenario: Zmena stavu uzavretého ticketu
    Given servisný ticket je v stave "Vyriesena"
    When pracovník údržby sa pokúsi zmeniť stav servisného ticketu
    Then stav servisného ticketu sa nezmení
    And pracovník údržby je informovaný o zamietnutí neplatného prechodu

  @SC-016 @R-EvidenciaServisnychTicketov @QR-001
  Scenario: Nedostupná služba pri spracovaní ticketu
    Given služba spracovania servisných ticketov je dočasne nedostupná
    When pracovník údržby prevezme servisný ticket
    Then rozhranie zobrazí chybu
    And stav servisného ticketu sa nezmení
    And pracovník údržby môže akciu zopakovať

  @SC-017 @R-EvidenciaServisnychTicketov @QR-002
  Scenario: Neprihlásený používateľ nemá prístup k ticketom
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť servisné tickety
    Then servisné tickety sa nezobrazia
    And používateľ je vyzvaný na prihlásenie

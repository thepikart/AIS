Feature: Práca s IT ticketmi (US-027)

  @SC-238 @BR-071 @BR-072
  Scenario: Ručné založenie IT ticketu
    Given DevOps inžinier je prihlásený
    When založí IT ticket pre Hotelovú aplikáciu s popisom problému
    Then vznikne IT ticket v stave "Otvoreny" so záznamom, kto a kedy ho založil

  @SC-239 @BR-072
  Scenario: Ticket bez popisu nevznikne
    Given DevOps inžinier je prihlásený
    When založí IT ticket bez popisu
    Then IT ticket nevznikne

  @SC-240 @BR-066
  Scenario: Zobrazenie IT ticketov
    Given existuje automatický aj ručne založený IT ticket
    When DevOps inžinier zobrazí IT tickety
    Then vidí oba s cieľom, popisom a stavom

  @SC-241 @BR-070 @BR-071
  Scenario: Vyriešenie IT ticketu
    Given IT ticket je v stave "Otvoreny"
    When DevOps inžinier ho označí za vyriešený
    Then ticket je v stave "Vyrieseny" so záznamom, kto a kedy ho vyriešil

  @SC-242 @BR-070
  Scenario: Opakované vyriešenie sa zamietne
    Given IT ticket je v stave "Vyrieseny"
    When DevOps inžinier ho znova označí za vyriešený
    Then akcia sa zamietne a záznam o vyriešení sa nezmení

  @SC-243 @BR-073
  Scenario: Súbežné vyriešenie
    Given IT ticket je v stave "Otvoreny"
    When ho súčasne riešia dvaja DevOps inžinieri
    Then uspeje iba jeden a druhý je informovaný o zamietnutí

  @SC-244 @QR-026
  Scenario: Neprihlásený používateľ
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť IT tickety
    Then prístup je zamietnutý

  @SC-245 @BR-066 @QR-026
  Scenario: Iná rola nemôže riešiť IT ticket
    Given recepčný je prihlásený
    When sa pokúsi vyriešiť IT ticket
    Then stav IT ticketu sa nezmení a recepčný je informovaný o chýbajúcom oprávnení

  @SC-246 @QR-027
  Scenario: Nedostupná služba IT ticketov
    Given služba IT ticketov je dočasne nedostupná
    When DevOps inžinier rieši IT ticket
    Then je informovaný o chybe a stav ticketu sa nezmení

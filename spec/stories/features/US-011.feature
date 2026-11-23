Feature: Vyhľadanie rezervácie podľa kritérií (US-011)

  @SC-079 @BR-019
  Scenario: Vyhľadanie podľa identifikátora rezervácie
    Given existuje rezervácia R-100 pre izbu 101
    And existuje rezervácia R-200 pre izbu 102
    When recepčný vyhľadá rezerváciu s identifikátorom R-100
    Then recepčný vidí rezerváciu R-100
    And recepčný nevidí rezerváciu R-200

  @SC-080 @BR-019
  Scenario: Vyhľadanie podľa izby
    Given izba 101 má rezervácie R-100 a R-101
    And izba 102 má rezerváciu R-200
    When recepčný vyhľadá rezervácie izby 101
    Then recepčný vidí rezervácie R-100 a R-101
    And recepčný nevidí rezerváciu R-200

  @SC-081 @BR-019
  Scenario: Vyhľadanie podľa stavu rezervácie
    Given rezervácia R-100 je v stave "Rezervovana"
    And rezervácia R-200 je v stave "Ubytovana"
    When recepčný vyhľadá rezervácie v stave "Ubytovana"
    Then recepčný vidí rezerváciu R-200
    And recepčný nevidí rezerváciu R-100

  @SC-082 @BR-021
  Scenario: Vyhľadanie podľa obdobia nájde rezerváciu, ktorá sa s obdobím prekrýva
    Given rezervácia R-100 trvá od 10. do 12.
    And rezervácia R-300 trvá od 20. do 22.
    When recepčný vyhľadá rezervácie pre obdobie 12. až 15.
    Then recepčný vidí rezerváciu R-100
    And recepčný nevidí rezerváciu R-300

  @SC-083 @BR-019
  Scenario: Vyhľadanie podľa časti mena hosťa bez ohľadu na veľkosť písmen a diakritiku
    Given rezervácia R-100 patrí hosťovi "Ján Novák"
    And rezervácia R-200 patrí hosťovi "Eva Kováčová"
    When recepčný vyhľadá rezervácie hosťa "novak"
    Then recepčný vidí rezerváciu R-100
    And recepčný nevidí rezerváciu R-200

  @SC-084 @BR-019
  Scenario: Kombinácia kritérií platí súčasne
    Given izba 101 má rezerváciu R-100 v stave "Rezervovana"
    And izba 101 má rezerváciu R-101 v stave "Ubytovana"
    And izba 102 má rezerváciu R-200 v stave "Rezervovana"
    When recepčný vyhľadá rezervácie izby 101 v stave "Rezervovana"
    Then recepčný vidí rezerváciu R-100
    And recepčný nevidí rezervácie R-101 a R-200

  @SC-085 @BR-019
  Scenario: Žiadna rezervácia nezodpovedá kritériám
    Given neexistuje rezervácia s identifikátorom R-999
    When recepčný vyhľadá rezerváciu s identifikátorom R-999
    Then recepčný vidí prázdny výsledok
    And recepčný nie je informovaný o chybe

  @SC-086 @BR-021
  Scenario: Vyhľadávanie bez kritéria sa zamietne
    Given recepčný je prihlásený
    When recepčný spustí vyhľadávanie bez zadaného kritéria
    Then vyhľadávanie sa nevykoná
    And recepčný je informovaný, že musí zadať aspoň jedno kritérium

  @SC-087 @BR-021
  Scenario: Obdobie so začiatkom po konci sa zamietne
    Given recepčný je prihlásený
    When recepčný vyhľadá rezervácie pre obdobie od 14. do 10.
    Then vyhľadávanie sa nevykoná
    And recepčný je informovaný o neplatnom období

  @SC-088 @BR-021
  Scenario: Rezervácia, ktorá sa končí pred začiatkom obdobia, sa nenájde
    Given rezervácia R-100 trvá od 10. do 12.
    When recepčný vyhľadá rezervácie pre obdobie 13. až 15.
    Then recepčný vidí prázdny výsledok

  @SC-089 @BR-022
  Scenario: Odhlásená rezervácia je vo výsledku
    Given rezervácia R-400 pre izbu 103 je v stave "Odhlasena"
    When recepčný vyhľadá rezervácie izby 103
    Then recepčný vidí rezerváciu R-400 v stave "Odhlasena"

  @SC-090 @BR-020
  Scenario: Vyhľadanie nemení rezerváciu
    Given rezervácia R-100 je v stave "Rezervovana"
    When recepčný vyhľadá rezerváciu R-100
    Then rezervácia R-100 zostane v stave "Rezervovana"
    And údaje rezervácie ani hosťa sa nezmenia

  @SC-094 @BR-023 @QR-010
  Scenario: Pracovník údržby nemôže vyhľadávať rezervácie
    Given používateľ je prihlásený s rolou pracovník údržby
    When sa pokúsi vyhľadať rezerváciu
    Then vyhľadávanie sa nevykoná
    And používateľ je informovaný o chýbajúcom oprávnení

  @SC-095 @BR-023 @QR-010
  Scenario: Neprihlásený používateľ nemôže vyhľadávať rezervácie
    Given používateľ nie je prihlásený do hotelovej aplikácie
    When sa pokúsi vyhľadať rezerváciu
    Then vyhľadávanie sa nevykoná
    And používateľ je informovaný, že sa musí prihlásiť

  @SC-096 @QR-009
  Scenario: Nedostupná služba vyhľadávania
    Given služba vyhľadávania rezervácií je dočasne nedostupná
    When recepčný vyhľadá rezerváciu
    Then recepčný vidí chybovú hlášku
    And recepčný môže akciu zopakovať ručne

  @SC-097 @QR-009
  Scenario: Nová rezervácia je vo výsledku viditeľná pri najbližšom vyhľadaní
    Given rezervácia R-500 bola práve zaevidovaná
    When recepčný vyhľadá rezerváciu R-500
    Then recepčný vidí rezerváciu R-500

  @SC-099 @BR-024
  Scenario: Rezervácia bez profilu hosťa zlyhá ako chyba integrity
    Given rezervácia R-600 odkazuje na neexistujúci profil hosťa
    When recepčný vyhľadá rezerváciu R-600
    Then vyhľadávanie zlyhá chybovou odpoveďou
    And recepčný nevidí rezerváciu R-600 s prázdnym menom hosťa

  @SC-098 @BR-020 @QR-009
  Scenario: Vyhľadávanie nezávisí od stavu izieb
    Given stav izieb je dočasne nedostupný
    And rezervácia R-100 existuje
    When recepčný vyhľadá rezerváciu R-100
    Then recepčný vidí rezerváciu R-100

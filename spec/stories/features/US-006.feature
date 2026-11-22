Feature: Aktuálny zoznam servisných ticketov pre údržbu (US-006)

  @SC-034 @R-RealTimeAktualizaciaUloh @BR-001 @BR-002 @QR-005
  Scenario: Pracovník údržby vidí nový ticket pri najbližšom zobrazení
    Given recepčný zaeviduje nahlásenú požiadavku
    When pracovník údržby si zobrazí zoznam servisných ticketov
    Then pracovník údržby vidí nový ticket v stave "Nahlasena"

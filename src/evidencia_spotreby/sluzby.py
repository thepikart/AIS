"""AS-SpravaSpotreby: precitatKonzumneListky (fakturacia-zdroje 0.1.0, INT-013), iba čítanie."""


class SpotrebaSluzba:
    def __init__(self, uloziste):
        self._uloziste = uloziste

    def precitat_konzumne_listky(self, id_rezervacie):
        return self._uloziste.pre_rezervaciu(id_rezervacie)

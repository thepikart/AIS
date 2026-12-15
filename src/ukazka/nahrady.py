"""NÁHRADY externých systémov pre ukážku (ADR-013). Nejde o skutočnú banku ani štátny portál."""


class NahradaBanky:
    def __init__(self):
        self.platby = []

    def nacitat(self):
        return list(self.platby)


class NahradaPortalu:
    """Každú e-faktúru prijme."""

    def odoslat(self, sprava):
        return {"vysledok": "Prijata", "dovod": None}

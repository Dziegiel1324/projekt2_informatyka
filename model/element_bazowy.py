class ElementProcesu:
    """Wspolna baza dla zbiornika, zaworu, pompy i rury."""

    def __init__(self, nazwa: str):
        """Ustawia nazwe elementu oraz domyslny stan nieaktywny."""
        self.nazwa = nazwa
        self.aktywny = False

    def opis(self) -> str:
        """Zwraca prosty opis stanu elementu."""
        stan = "ON" if self.aktywny else "OFF"
        return f"{self.nazwa}: {stan}"
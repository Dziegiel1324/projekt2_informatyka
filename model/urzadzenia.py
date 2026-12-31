"""Klasy zaworu, pompy i rury laczacej zbiorniki."""

import math
from model.element_bazowy import ElementProcesu


class Zawor(ElementProcesu):
    """Zawor dwustanowy: otwarty albo zamkniety."""

    def __init__(self, nazwa: str, otwarty: bool = False):
        """Tworzy zawor w podanym stanie poczatkowym."""
        super().__init__(nazwa)
        self._otwarty = otwarty
        self.aktywny = otwarty

    @property
    def otwarty(self) -> bool:
        """Informuje, czy zawor jest otwarty."""
        return self._otwarty

    def otworz(self):
        """Otwiera zawor."""
        self._otwarty = True
        self.aktywny = True

    def zamknij(self):
        """Zamyka zawor."""
        self._otwarty = False
        self.aktywny = False

    def przelacz(self):
        """Zmienia stan zaworu na przeciwny."""
        if self._otwarty:
            self.zamknij()
        else:
            self.otworz()


class Pompa(ElementProcesu):
    """Pompa tloczaca ciecz ze stala wydajnoscia [L/s]."""

    def __init__(self, nazwa: str, wydajnosc: float = 1.0):
        """Tworzy pompe o podanej wydajnosci w litrach na sekunde."""
        super().__init__(nazwa)
        self.wydajnosc = wydajnosc
        self._wlaczona = False

    @property
    def wlaczona(self) -> bool:
        """Informuje, czy pompa jest wlaczona."""
        return self._wlaczona

    def wlacz(self):
        """Wlacza pompe."""
        self._wlaczona = True
        self.aktywny = True

    def wylacz(self):
        """Wylacza pompe."""
        self._wlaczona = False
        self.aktywny = False

    def przelacz(self):
        """Zmienia stan pompy na przeciwny."""
        if self._wlaczona:
            self.wylacz()
        else:
            self.wlacz()


class Rura(ElementProcesu):
    """Rura przesylajaca ciecz miedzy zbiornikami (pompa lub grawitacja)."""

    def __init__(
        self,
        nazwa: str,
        zrodlo,
        cel,
        zawor: Zawor,
        pompa: Pompa = None,
        wsp_torricelli: float = 1.2,
    ):
        """Lacze zrodlo -> cel (cel=None oznacza odplyw poza instalacje)."""
        super().__init__(nazwa)
        self.zrodlo = zrodlo
        self.cel = cel
        self.zawor = zawor
        self.pompa = pompa
        self.wsp_torricelli = wsp_torricelli  # stala k w Q = k * sqrt(h) [L/s]
        self.aktualny_przeplyw = 0.0

    @property
    def czy_plynie(self) -> bool:
        """Zwraca True, gdy przez rure aktualnie plynie ciecz."""
        return self.aktualny_przeplyw > 0.001

    def oblicz_i_przeslij(self, dt: float) -> float:
        """Liczy przeplyw w kroku dt [s] i przenosi ciecz."""
        if not self.zawor.otwarty or self.zrodlo.objetosc <= 0.0:
            self.aktualny_przeplyw = 0.0
            self.aktywny = False
            return 0.0

        if self.pompa is not None:
            if not self.pompa.wlaczona:
                self.aktualny_przeplyw = 0.0
                self.aktywny = False
                return 0.0
            q = self.pompa.wydajnosc
        else:
            # Prawo Torricellego: Q = k * sqrt(h)
            h = max(0.0, self.zrodlo.wysokosc_slupa)
            q = self.wsp_torricelli * math.sqrt(h)

        ilosc = min(q * dt, self.zrodlo.objetosc)

        if self.cel is not None:
            if self.cel.wolne_miejsce <= 0.0:
                self.cel.przepelnienie = True
                self.aktualny_przeplyw = 0.0
                self.aktywny = False
                return 0.0
            ilosc = min(ilosc, self.cel.wolne_miejsce)

        pobrane = self.zrodlo.pobierz(ilosc)
        if self.cel is not None:
            self.cel.dolej(pobrane, self.zrodlo.temperatura)

        self.aktualny_przeplyw = pobrane / dt if dt > 0.0 else 0.0
        self.aktywny = self.czy_plynie
        return pobrane
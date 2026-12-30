"""Model zbiornika z bilansem objetosci i temperatury."""

from model.element_bazowy import ElementProcesu


class Zbiornik(ElementProcesu):
    """Zbiornik cieczy z ochrona przed przepelnieniem i ujemnym poziomem."""

    def __init__(
        self,
        nazwa: str,
        pojemnosc: float = 100.0,
        start_obj: float = 0.0,
        start_temp: float = 20.0,
        pole_przekroju: float = 0.1,
        wsp_strat: float = 500.0,
    ):
        """Tworzy zbiornik o zadanej pojemnosci [L] i temperaturze [st. C]."""
        super().__init__(nazwa)
        self.pojemnosc = pojemnosc
        self.pole_przekroju = pole_przekroju  # [m^2], 0.1 m^2 daje 100 L = 1 m
        self.gestosc = 1.0                    # [kg/L] dla wody
        self.cieplo_wlasciwe = 4186.0         # [J/(kg*K)] dla wody
        self.wsp_strat = wsp_strat            # [W/K] straty ciepla do otoczenia
        self.przepelnienie = False

        self.__objetosc = 0.0
        self.__temperatura = 20.0
        self.objetosc = start_obj
        self.temperatura = start_temp

    @property
    def objetosc(self) -> float:
        """Zwraca aktualna objetosc cieczy w litrach."""
        return self.__objetosc

    @objetosc.setter
    def objetosc(self, wartosc: float):
        """Ustawia objetosc z walidacja zakresu 0..pojemnosc."""
        if wartosc > self.pojemnosc:
            self.__objetosc = self.pojemnosc
            self.przepelnienie = True
        elif wartosc < 0.0:
            self.__objetosc = 0.0
            self.przepelnienie = False
        else:
            self.__objetosc = wartosc
            self.przepelnienie = False
        self.aktywny = self.__objetosc > 0.0

    @property
    def temperatura(self) -> float:
        """Zwraca aktualna temperature cieczy [st. C]."""
        return self.__temperatura

    @temperatura.setter
    def temperatura(self, wartosc: float):
        """Ogranicza temperature fizycznie do zakresu 0..100 st. C."""
        self.__temperatura = max(0.0, min(100.0, wartosc))

    @property
    def poziom_procent(self) -> float:
        """Zwraca wypelnienie zbiornika w procentach."""
        return (self.__objetosc / self.pojemnosc) * 100.0

    @property
    def wysokosc_slupa(self) -> float:
        """Zwraca wysokosc slupa cieczy [m] do prawa Torricellego."""
        return (self.__objetosc / 1000.0) / self.pole_przekroju

    @property
    def wolne_miejsce(self) -> float:
        """Zwraca ile litrow mozna jeszcze dolac."""
        return max(0.0, self.pojemnosc - self.__objetosc)

    @property
    def lsl(self) -> bool:
        """Czujnik poziomu niskiego (<= 10%)."""
        return self.poziom_procent <= 10.0

    @property
    def lsh(self) -> bool:
        """Czujnik poziomu wysokiego (>= 90%)."""
        return self.poziom_procent >= 90.0

    def dolej(self, ilosc: float, temp_doplywu: float) -> float:
        """Dolewa ciecz, miesza temperatury i zwraca faktycznie dolana ilosc."""
        if ilosc <= 0.0:
            return 0.0

        wolne = self.wolne_miejsce
        if ilosc > wolne:
            self.przepelnienie = True
            faktycznie = wolne
        else:
            faktycznie = ilosc

        if faktycznie > 0.0:
            m1 = self.__objetosc * self.gestosc
            m2 = faktycznie * self.gestosc
            self.temperatura = (m1 * self.__temperatura + m2 * temp_doplywu) / (m1 + m2)
            self.__objetosc += faktycznie
            self.aktywny = True

        return faktycznie

    def pobierz(self, ilosc: float) -> float:
        """Pobiera ciecz ze zbiornika (nie schodzi ponizej 0 L)."""
        if ilosc <= 0.0:
            return 0.0

        faktycznie = min(ilosc, self.__objetosc)
        self.__objetosc -= faktycznie
        if self.__objetosc < self.pojemnosc:
            self.przepelnienie = False
        self.aktywny = self.__objetosc > 0.0
        return faktycznie

    def chlodz(self, dt: float, t_otoczenia: float = 20.0):
        """Liczy stygniecie cieczy do otoczenia: mc * dT/dt = -a * (T - T_ot)."""
        if self.__objetosc < 0.01:
            return
        masa = self.__objetosc * self.gestosc
        straty = self.wsp_strat * (self.__temperatura - t_otoczenia)
        przyrost_t = (-straty / (masa * self.cieplo_wlasciwe)) * dt
        self.temperatura = self.__temperatura + przyrost_t
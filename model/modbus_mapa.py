class MapaModbus:
    """Przechowuje stan instalacji jako cewki, wejscia i rejestry 16-bitowe."""

    def __init__(self):
        """Inicjalizuje obszary danych sterownika."""
        self.cewki_bajt = 0
        self.wejscia_bajt = 0
        self.rejestry_wejsciowe = [0, 0, 0]  # poziom*10, temp*10, licznik
        self.rejestry_pamietajace = [0]      # tryb: 0=RECZNY, 1=AUTO

    @staticmethod
    def pakuj_bity(stany: list) -> int:
        """Pakuje liste bool w jeden bajt (pierwszy element -> bit b0)."""
        bajt = 0
        for i, stan in enumerate(stany):
            if stan:
                bajt |= (1 << i)
        return bajt

    @staticmethod
    def rozpakuj_bit(bajt: int, numer: int) -> int:
        """Odczytuje pojedynczy bit: (bajt >> numer) & 1."""
        return (bajt >> numer) & 1

    @staticmethod
    def na_bajty_be(wartosc: float, skala: int = 10) -> bytes:
        """Skaluje liczbe (np. 27.9 -> 279) i zapisuje jako uint16 big-endian."""
        liczba = max(0, min(65535, int(round(wartosc * skala))))
        return liczba.to_bytes(2, byteorder="big")

    def aktualizuj(self, sym):
        """Aktualizuje wszystkie 4 obszary danych ze stanu modelu."""
        self.cewki_bajt = self.pakuj_bity([
            sym.p1.wlaczona,
            sym.p2.wlaczona,
            sym.v1.otwarty,
            sym.v2.otwarty,
            sym.v3.otwarty,
        ])
        self.wejscia_bajt = self.pakuj_bity([sym.z2.lsh, sym.z2.lsl])
        self.rejestry_wejsciowe = [
            int(round(sym.z2.poziom_procent * 10)),
            int(round(sym.z2.temperatura * 10)),
            sym.licznik_cykli % 65536,
        ]
        self.rejestry_pamietajace = [1 if sym.sterownik.tryb_auto else 0]

    def tekst_hex(self) -> str:
        """Zwraca krotki podglad hex do wyswietlenia w oknie aplikacji."""
        poz_hex = self.na_bajty_be(self.rejestry_wejsciowe[0], skala=1).hex(" ").upper()
        tmp_hex = self.na_bajty_be(self.rejestry_wejsciowe[1], skala=1).hex(" ").upper()
        return (
            f"Modbus | Cewki: 0x{self.cewki_bajt:02X} "
            f"| DI(LSH/LSL): 0x{self.wejscia_bajt:02X} "
            f"| IR[0] poz: {poz_hex} | IR[1] temp: {tmp_hex}"
        )
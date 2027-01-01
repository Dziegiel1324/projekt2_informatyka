class SterownikAutomatyczny:
    #Wlacza i wylacza pompy oraz zawory na podstawie poziomow zbiornikow.

    def __init__(self):
        #Domyslnie startuje w trybie recznym.
        self.tryb_auto = False

    def aktualizuj(self, sym):
        #Steruje instalacja tylko wtedy, gdy aktywny jest tryb AUTO.
        if not self.tryb_auto:
            return

        # Z1 -> Z2: trzymaj poziom w Z2 miedzy 30% a 80%
        if sym.z2.poziom_procent < 30.0 and sym.z1.poziom_procent > 10.0:
            sym.v1.otworz()
            sym.p1.wlacz()
        elif sym.z2.poziom_procent >= 80.0 or sym.z1.poziom_procent <= 5.0:
            sym.p1.wylacz()
            sym.v1.zamknij()

        # Z2 -> Z3: splyw grawitacyjny, gdy Z2 ma ponad 60%
        if sym.z2.poziom_procent > 60.0 and sym.z3.poziom_procent < 85.0:
            sym.v2.otworz()
        elif sym.z2.poziom_procent < 25.0 or sym.z3.poziom_procent >= 90.0:
            sym.v2.zamknij()

        # Z3 -> odplyw: oprozniaj Z3 powyzej 75%
        if sym.z3.poziom_procent > 75.0:
            sym.v3.otworz()
            sym.p2.wlacz()
        elif sym.z3.poziom_procent < 25.0:
            sym.p2.wylacz()
            sym.v3.zamknij()
def mit_notiz(funktion):
    def umhuellte():
        print("Vorher: Aufruf beginnt")
        funktion()
        print("Nachher: Aufruf beendet")
    return umhuellte


def gruessen():
    print("Hallo!")


gruessen = mit_notiz(gruessen)
gruessen()

def kassenbon(kunde: str, preise: list[float], rabatt: float | None) -> str:
    summe: float = sum(preise)
    if rabatt is not None:
        summe = summe * (1 - rabatt)
    for x in preise:
        print(f"die liste:" , x)
    return f"{kunde}: {summe:.2f} Euro"

bon1 = kassenbon("Anna", [12.50, 7.99, 4.50], None)
print(bon1)

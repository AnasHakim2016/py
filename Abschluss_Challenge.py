import json
import heapq
import time
from dataclasses import dataclass, asdict
from collections import defaultdict
from functools import wraps


# 1) Der Typ Transaktion
@dataclass
class Transaktion:
    konto: str
    betrag: float
    kategorie: str

    # Ordnung nur nach Betrag. Mehr braucht heapq nicht.
    def __lt__(self, other):
        return self.betrag < other.betrag

    # __repr__ (lesbare Ausgabe) und __eq__ (Gleichheit) liefert @dataclass automatisch.


# 2) Der Generator: liest Zeile für Zeile, nie die ganze Datei
def lese_transaktionen(pfad, statistik):
    with open(pfad, encoding="utf-8") as datei:
        for zeile in datei:                      # die Datei liefert ihre Zeilen lazy
            try:
                d = json.loads(zeile)
                yield Transaktion(
                    konto=d["konto"],
                    betrag=float(d["betrag"]),
                    kategorie=d["kategorie"],
                )
            except (ValueError, KeyError, TypeError):
                # ValueError: kein gültiges JSON (JSONDecodeError) oder Betrag keine Zahl
                # KeyError:   Pflichtfeld fehlt
                # TypeError:  gültiges JSON, aber kein Objekt (z. B. nur "5" oder eine Liste)
                statistik["fehler"] += 1


# 3) Der Dekorator: misst die Laufzeit und trägt sie in den Bericht ein
def zeit_messen(funktion):
    @wraps(funktion)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        bericht = funktion(*args, **kwargs)
        bericht["dauer_sekunden"] = round(time.perf_counter() - start, 4)
        return bericht
    return wrapper


# 4) Die Auswertung: EIN Durchlauf, vier Ergebnisse
@zeit_messen
def auswerten(pfad):
    statistik = {"fehler": 0}
    summen = defaultdict(float)
    konten = set()
    top3 = []                                    # Min-Heap mit höchstens 3 Einträgen

    for t in lese_transaktionen(pfad, statistik):
        summen[t.kategorie] += t.betrag
        konten.add(t.konto)

        if len(top3) < 3:
            heapq.heappush(top3, t)
        elif t > top3[0]:                        # größer als die kleinste der Top 3?
            heapq.heapreplace(top3, t)           # kleinste raus, neue rein

    groesste = sorted(top3, reverse=True)

    return {
        "summe_je_kategorie": {k: round(summen[k], 2) for k in sorted(summen)},
        "konten": sorted(konten),
        "groesste": [
            {"konto": t.konto, "betrag": t.betrag, "kategorie": t.kategorie}
            for t in groesste
        ],
        "fehlerhafte_zeilen": statistik["fehler"],
    }


if __name__ == "__main__":
    bericht = auswerten("transaktionen.jsonl")
    with open("bericht.json", "w", encoding="utf-8") as datei:
        json.dump(bericht, datei, indent=2, ensure_ascii=False)
    print("bericht.json geschrieben")
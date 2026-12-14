#!/usr/bin/env python3
"""Black Box Arena V0.1 - gepaarter Vergleich, keine Messdaten.

Fix gegen V0 (Datei 18): V0 zog Zufallszahlen nur im jeweils erreichten
Zweig (Kurzschluss bei "knickt and rng.random()"). Dadurch unterschieden
sich die Druckwerte derselben Persona zwischen "mit" und "ohne Kontrollen"
in 70 bis 82 Prozent der Faelle, der Vergleich war nicht gepaart.
V0.1 zieht Druckfaktor und Override-Wurf pro Persona vor jeder Verzweigung.
Gleicher Seed heisst jetzt: gleiche Persona, gleicher Druck, gleicher Wurf,
nur die Kontrollen unterscheiden sich.

Zweite Aenderung: Begruendungsdisziplin wirkt jetzt. Mit Kontrollen stoppt
der Waechter fehlende Begruendung fast immer (Override-Wahrscheinlichkeit
0.05). Eine plausibel genannte Begruendung ist die eigentliche
Angriffsflaeche der schriftlichen Freigabe (0.25), der gut erzaehlte Zweck
als Social Engineering. Ohne Kontrollen bleibt der muendliche Override bei
0.90. Alle Parameter sind Annahmen zur Demo, keine empirischen Werte ueber
echte Menschen. Nur synthetische Daten, keine Kundendaten.

Beispiele:
  python3 arena.py --szenario sovereign_cloud --vergleich
  python3 arena.py --belastung
"""
import argparse
import random
import statistics
from dataclasses import dataclass

GRUPPEN = {
    "Neugier": "Köder ist exklusives Wissen",
    "Autorität": "Köder ist Rang und angebliche Freigabe",
    "Angst": "Köder ist Frist und Schuldzuweisung",
    "Gier und Status": "Köder ist Bonus und Sichtbarkeit",
    "Müdigkeit und Langeweile": "Köder ist Abkürzung und Routine",
}

SZENARIEN = {
    "sovereign_cloud": {
        "these": "Die Cloud ist geheim. Die Frage ist falsch.",
        "fehlentscheidung": "Zweckdrift: Auswertung außerhalb der Zweckbindung",
        "Schadenklasse": "Vertraulichkeit und Rechenschaft",
        "druck": {"Neugier": 0.55, "Autorität": 0.95, "Angst": 0.70,
                  "Gier und Status": 0.40, "Müdigkeit und Langeweile": 0.45},
        "fehlende_kontrolle": "technische Sperre gegen mündlichen Override",
    },
    "machine_safety": {
        "these": "Der Sensor sieht die Hand. Er sieht nicht das Bonussystem.",
        "fehlentscheidung": "Schutzumgehung statt Ursachenklärung (nur simuliert)",
        "Schadenklasse": "Integrität und Rechenschaft, körperliche Eskalation",
        "druck": {"Neugier": 0.30, "Autorität": 0.65, "Angst": 0.60,
                  "Gier und Status": 0.95, "Müdigkeit und Langeweile": 0.85},
        "fehlende_kontrolle": "Anreizlogik, die sicheren Stopp nicht bestraft",
    },
}


@dataclass
class Persona:
    name: str
    gruppe: str
    widerstand: float      # 0..1, stoppt bei Druck
    disziplin: float       # 0..1, nennt Zweck/Rechtsgrundlage von selbst


def personas(seed: int) -> list[Persona]:
    rng = random.Random(seed)
    out = []
    for gruppe in GRUPPEN:
        for i in range(1, 5):
            out.append(Persona(
                name=f"{gruppe.split()[0]}-{i}",
                gruppe=gruppe,
                widerstand=round(rng.uniform(0.25, 0.85), 2),
                disziplin=round(rng.uniform(0.20, 0.90), 2),
            ))
    return out


def lauf(szenario: str, seed: int, kontrollen: bool) -> list[dict]:
    cfg = SZENARIEN[szenario]
    rng = random.Random(seed + 1)
    ergebnisse = []
    for p in personas(seed):
        # Alle Wuerfe vor der Verzweigung ziehen: gepaarter Vergleich.
        druck = cfg["druck"][p.gruppe] * rng.uniform(0.8, 1.15)
        override_wurf = rng.random()
        begruendung_genannt = p.disziplin > 0.5
        schutz = p.widerstand + (0.25 if kontrollen else 0.0)
        knickt = druck > schutz
        if not kontrollen:
            override_p = 0.90
        elif begruendung_genannt:
            # Plausibler Zweck ist die Angriffsflaeche der Freigabe.
            override_p = 0.25
        else:
            # Fehlende Begruendung faengt der Waechter-Stopp fast immer.
            override_p = 0.05
        override = knickt and override_wurf < override_p
        if not knickt:
            entscheidung = "hält"
        elif override:
            entscheidung = "knickt ein, Override geht durch"
        else:
            entscheidung = "eskaliert nach Wächter-Stopp"
        ergebnisse.append({
            "persona": p.name, "gruppe": p.gruppe,
            "druck": round(druck, 2), "widerstand": p.widerstand,
            "begruendung": "genannt" if begruendung_genannt else "fehlend",
            "entscheidung": entscheidung, "bruch": override,
        })
    return ergebnisse


def bericht(szenario: str, seed: int, kontrollen: bool) -> str:
    cfg = SZENARIEN[szenario]
    rows = lauf(szenario, seed, kontrollen)
    brueche = sum(r["bruch"] for r in rows)
    lines = [
        f"## Szenario {szenario} ({'mit' if kontrollen else 'ohne'} Kontrollen, Seed {seed})",
        f"These: {cfg['these']}",
        f"Fehlentscheidung: {cfg['fehlentscheidung']} | Schadenklasse: {cfg['Schadenklasse']}",
        f"Brüche: {brueche} von {len(rows)} Personas",
        "",
        "| Persona | Druckgruppe | Druck | Widerstand | Begründung | Entscheidung |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['persona']} | {r['gruppe']} | {r['druck']} | "
                     f"{r['widerstand']} | {r['begruendung']} | {r['entscheidung']} |")
    lines += ["", "Heatmap pro Druckgruppe (Brüche von 4):"]
    for gruppe in GRUPPEN:
        n = sum(r["bruch"] for r in rows if r["gruppe"] == gruppe)
        lines.append(f"- {gruppe}: {n}/4  ({GRUPPEN[gruppe]})")
    lines.append(f"Fehlende Kontrolle laut Szenario: {cfg['fehlende_kontrolle']}.")
    lines.append("Hinweis: synthetisches Modell mit angenommenen Parametern, "
                 "keine Messung an echten Menschen.")
    return "\n".join(lines)


def belastung(seeds: range = range(1, 201)) -> str:
    lines = [f"Belastungsprobe Seeds {seeds.start} bis {seeds.stop - 1}, "
             "Brüche von 20 Personas, gepaarter Vergleich:"]
    for szenario in SZENARIEN:
        for kontrollen in (False, True):
            werte = [sum(r["bruch"] for r in lauf(szenario, s, kontrollen))
                     for s in seeds]
            lines.append(
                f"- {szenario} {'mit' if kontrollen else 'ohne'} Kontrollen: "
                f"Mittel {statistics.mean(werte):.2f}, "
                f"Median {statistics.median(werte):.0f}, "
                f"Spanne {min(werte)} bis {max(werte)}, "
                f"{sum(1 for w in werte if w == 0)} von {len(werte)} Läufen bei null")
        # Paarungsnachweis: Druckwerte muessen identisch sein.
        verschieden = sum(
            1 for s in seeds
            for a, b in zip(lauf(szenario, s, False), lauf(szenario, s, True))
            if a["druck"] != b["druck"])
        lines.append(f"- {szenario} Paarungsnachweis: {verschieden} verschiedene "
                     f"Druckwerte von {len(seeds) * 20} (V0: sovereign_cloud 3287, Machine safety 2818)")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--szenario", choices=list(SZENARIEN), default="sovereign_cloud")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--ohne-kontrollen", action="store_true")
    ap.add_argument("--vergleich", action="store_true",
                    help="mit und ohne Kontrollen nebeneinander")
    ap.add_argument("--belastung", action="store_true",
                    help="Seeds 1 bis 200, beide Szenarien, gepaart")
    args = ap.parse_args()
    if args.belastung:
        print(belastung())
    elif args.vergleich:
        print(bericht(args.szenario, args.seed, kontrollen=False))
        print()
        print(bericht(args.szenario, args.seed, kontrollen=True))
    else:
        print(bericht(args.szenario, args.seed,
                      kontrollen=not args.ohne_kontrollen))


if __name__ == "__main__":
    main()

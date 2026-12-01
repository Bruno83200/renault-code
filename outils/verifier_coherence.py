#!/usr/bin/env python3
"""
Vérifie que les trois sources du projet donnent exactement le même code :

  1. l'algorithme Python  (outils/generer_base.py)
  2. le portage JavaScript du site (assets/js/app.js)
  3. la base de données   (assets/data/codes_autoradio_renault.csv)

Usage :  python3 outils/verifier_coherence.py
         (Node.js est optionnel : sans lui, seuls 1 et 3 sont comparés.)
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CSV = RACINE / "assets" / "data" / "codes_autoradio_renault.csv"
JS = RACINE / "assets" / "js" / "app.js"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generer_base import code_radio, generer  # noqa: E402


def charger_csv() -> dict[str, str]:
    with CSV.open(encoding="utf-8") as f:
        return {r["precode"]: r["code"] for r in csv.DictReader(f)}


def codes_via_node(precodes: list[str]) -> dict[str, str] | None:
    """Exécute la fonction codeRadio() extraite de app.js dans Node.js."""
    node = shutil.which("node")
    if not node:
        return None

    source = JS.read_text(encoding="utf-8")
    debut = source.index("function codeRadio")
    fin = source.index("/* ---------- Recherche", debut)
    fonction = source[debut:fin]

    # La liste des précodes transite par stdin : trop longue pour argv.
    script = (
        fonction
        + "\nlet brut = require('fs').readFileSync(0, 'utf8');"
        + "\nconst sortie = {};"
        + "\nfor (const p of JSON.parse(brut)) sortie[p] = codeRadio(p);"
        + "\nprocess.stdout.write(JSON.stringify(sortie));"
    )
    res = subprocess.run(
        [node, "-e", script],
        input=json.dumps(precodes),
        capture_output=True, text=True, check=True,
    )
    return json.loads(res.stdout)


def main() -> int:
    attendu = dict(generer())
    base = charger_csv()
    erreurs = 0

    # --- 1. Python vs CSV -------------------------------------------------
    if set(attendu) != set(base):
        manquants = sorted(set(attendu) - set(base))[:5]
        en_trop = sorted(set(base) - set(attendu))[:5]
        print(f"✗ Précodes différents — manquants: {manquants} / en trop: {en_trop}")
        erreurs += 1
    else:
        diff = [p for p, c in attendu.items() if base[p] != c]
        if diff:
            print(f"✗ {len(diff)} codes divergents entre Python et le CSV, ex. {diff[:5]}")
            erreurs += 1
        else:
            print(f"✓ Python == CSV            ({len(base):,} codes)".replace(",", " "))

    # --- 2. JavaScript vs CSV --------------------------------------------
    precodes = sorted(base)
    via_js = codes_via_node(precodes)
    if via_js is None:
        print("• Node.js absent : vérification du portage JavaScript ignorée.")
    else:
        diff = [p for p in precodes if via_js[p] != base[p]]
        if diff:
            print(f"✗ {len(diff)} codes divergents entre app.js et le CSV, ex. {diff[:5]}")
            erreurs += 1
        else:
            print(f"✓ JavaScript == CSV        ({len(precodes):,} codes)".replace(",", " "))

        # Les précodes A0xx doivent être refusés des deux côtés.
        refus = codes_via_node(["A000", "A012", "A099"])
        if any(v is not None for v in refus.values()) or any(
            code_radio(p) is not None for p in ("A000", "A012", "A099")
        ):
            print("✗ Les précodes A0xx devraient être refusés.")
            erreurs += 1
        else:
            print("✓ Précodes A0xx refusés    (Python et JavaScript)")

    # --- 3. Témoins publics ----------------------------------------------
    temoins = {"A100": "0070", "A102": "0012", "A123": "0086",
               "A583": "0461", "W417": "3578", "Z999": "0060"}
    faux = {p: (base.get(p), c) for p, c in temoins.items() if base.get(p) != c}
    if faux:
        print(f"✗ Témoins de référence incorrects : {faux}")
        erreurs += 1
    else:
        print(f"✓ Témoins de référence OK  ({', '.join(temoins)})")

    # --- 4. Le site n'embarque plus la base en dur ------------------------
    index = (RACINE / "index.html").read_text(encoding="utf-8")
    if re.search(r'"[A-Z]\d{3}"\s*:\s*"\d{4}"', index):
        print("• index.html contient encore une base JSON en dur.")

    print()
    print("Tout est cohérent." if not erreurs else f"{erreurs} problème(s) détecté(s).")
    return 1 if erreurs else 0


if __name__ == "__main__":
    raise SystemExit(main())

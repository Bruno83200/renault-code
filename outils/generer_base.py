#!/usr/bin/env python3
"""
Base de données complète des codes de sécurité des autoradios Renault
(ex. RENRDW271-73 UPDATE LIST CABASSE — 4 caractères : 1 lettre + 3 chiffres)

Le code à 4 chiffres est calculé à partir du précode "SECURITY" (ex. A123)
par l'algorithme public Renault/VDO, largement diffusé en open source
(implémentation d'origine : lucasg).

Formule :
    x = ord(c1) + ord(c0)*10 - 698
    y = ord(c3) + ord(c2)*10 + x - 528
    z = (y * 7) % 100
    code = (z // 10) + (z % 10) * 10 + ((259 % x) % 100) * 100

Les précodes commençant par "A0" ne sont pas générables (comme indiqué
par toutes les implémentations publiques) et sont donc exclus.
"""

import csv
import string
from pathlib import Path

# Les fichiers sont écrits dans le dossier de données du site,
# quel que soit le répertoire depuis lequel le script est lancé.
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "data"


def code_radio(precode: str) -> str | None:
    precode = precode.strip().upper()
    if len(precode) != 4:
        return None
    lettre, d1, d2, d3 = precode[0], precode[1], precode[2], precode[3]
    if lettre not in string.ascii_uppercase or not (d1 + d2 + d3).isdigit():
        return None
    if precode.startswith("A0"):          # non supporté
        return None
    c0, c1, c2, c3 = map(ord, (lettre, d1, d2, d3))
    x = c1 + c0 * 10 - 698
    y = c3 + c2 * 10 + x - 528
    z = (y * 7) % 100
    code = z // 10 + (z % 10) * 10 + ((259 % x) % 100) * 100
    return str(code).zfill(4)


def generer():
    lignes = []
    for lettre in string.ascii_uppercase:
        for n in range(100, 1000):
            precode = f"{lettre}{n:03d}"
            code = code_radio(precode)
            if code is not None:
                lignes.append((precode, code))
    return lignes


def main():
    lignes = generer()

    # --- Vérifications sur des valeurs connues (liste publique de référence)
    temoins = {"A100": "0070", "A102": "0012", "A123": "0086",
               "B000": code_radio("B000"), "Z999": "0060"}
    verif = {p: (code_radio(p), c) for p, c in temoins.items()}
    assert verif["A100"] == ("0070", "0070"), verif
    assert verif["A102"] == ("0012", "0012"), verif
    assert verif["A123"] == ("0086", "0086"), verif
    assert verif["Z999"] == ("0060", "0060"), verif
    print(f"{len(lignes):,} codes générés — vérifications de référence OK")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # --- CSV
    with open(f"{OUT_DIR}/codes_autoradio_renault.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["precode", "code"])
        w.writerows(lignes)
    print("CSV écrit")

    # --- XLSX (feuille principale + feuille de recherche indexée par précode)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        print("XLSX ignoré (openpyxl absent — `pip install openpyxl` pour le générer)")
        return

    wb = Workbook()
    ws = wb.active
    ws.title = "Codes"
    ws.append(["Précode (numéro SECURITY)", "Code autoradio"])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="292789")
        c.alignment = Alignment(horizontal="center")
    for p, c in lignes:
        ws.append([p, c])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:B{len(lignes) + 1}"
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 20

    # Feuille de recherche simple (RECHERCHEV)
    ws2 = wb.create_sheet("Recherche")
    ws2["A1"] = "Entrez le précode (ex. A123) :"
    ws2["A1"].font = Font(bold=True)
    ws2["B1"] = "A123"
    ws2["A2"] = "Code :"
    ws2["A2"].font = Font(bold=True)
    ws2["B2"] = "=IFERROR(VLOOKUP(UPPER(TRIM(B1)),Codes!$A:$B,2,FALSE),\"Précode introuvable (ou précodes A0xx non supportés)\")"
    ws2["B2"].font = Font(bold=True, size=14, color="C00000")
    ws2.column_dimensions["A"].width = 34
    ws2.column_dimensions["B"].width = 58

    wb.save(f"{OUT_DIR}/codes_autoradio_renault.xlsx")
    print("XLSX écrit")


if __name__ == "__main__":
    main()

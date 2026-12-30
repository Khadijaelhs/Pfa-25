"""Extraction des consommations annuelles d'électricité et de gaz (Agence ORE)
pour les grandes villes françaises suivies par Civitas, + segmentation
énergétique de toutes les communes (profil sectoriel).

Usage :
    python scripts/extract_ore.py chemin/vers/COM_conso_2011_ajd.zip

Le fichier source (3,7 M lignes) n'est pas versionné : seul le résultat
agrégé (data/processed/ore_villes.csv, ore_profils_communes.csv) l'est.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"

# code commune "ville entière" -> préfixe des codes d'arrondissements éventuels
VILLES = {
    "paris": ("75056", "751"),
    "marseille": ("13055", "132"),
    "lyon": ("69123", "6938"),
    "toulouse": ("31555", None),
    "nice": ("06088", None),
    "nantes": ("44109", None),
    "montpellier": ("34172", None),
    "strasbourg": ("67482", None),
    "bordeaux": ("33063", None),
    "lille": ("59350", None),
    "rennes": ("35238", None),
    "rouen": ("76540", None),
}

COLS = ["FILIERE", "annee", "Code Commune", "Nom Commune",
        "CODE GRAND SECTEUR", "Conso totale (MWh)", "Nb sites"]


def read_source(path: Path) -> pd.DataFrame:
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            name = [n for n in z.namelist() if n.endswith(".csv")][0]
            with z.open(name) as f:
                return pd.read_csv(f, usecols=COLS, dtype={"Code Commune": str}, low_memory=False)
    return pd.read_csv(path, usecols=COLS, dtype={"Code Commune": str}, low_memory=False)


def city_rows(df: pd.DataFrame, code: str, prefix: str | None) -> pd.DataFrame:
    """Lignes d'une ville. Pour Paris/Lyon/Marseille on prend, année par année
    et filière par filière, soit les arrondissements soit la commune entière
    (jamais les deux, pour éviter un double comptage)."""
    whole = df[df["Code Commune"] == code]
    if prefix is None:
        return whole
    arr = df[df["Code Commune"].str.startswith(prefix) & (df["Code Commune"] != code)]
    parts = []
    for (year, fil), g in pd.concat([whole, arr]).groupby(["annee", "FILIERE"]):
        g_arr = g[g["Code Commune"] != code]
        parts.append(g_arr if len(g_arr) else g[g["Code Commune"] == code])
    return pd.concat(parts) if parts else whole


def main(src: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = read_source(Path(src))
    df["Conso totale (MWh)"] = pd.to_numeric(df["Conso totale (MWh)"], errors="coerce").fillna(0)

    rows = []
    for city, (code, prefix) in VILLES.items():
        sub = city_rows(df, code, prefix)
        agg = (sub.groupby(["annee", "FILIERE", "CODE GRAND SECTEUR"])["Conso totale (MWh)"]
               .sum().reset_index())
        agg.insert(0, "ville", city)
        rows.append(agg)
    out = pd.concat(rows)
    out.columns = ["ville", "annee", "filiere", "secteur", "mwh"]
    out.to_csv(OUT / "ore_villes.csv", index=False)
    print(f"ore_villes.csv : {len(out)} lignes")

    # Profils sectoriels de toutes les communes (électricité, dernière année complète)
    last = int(df["annee"].max())
    e = df[(df["FILIERE"] == "Electricité") & (df["annee"] == last)].copy()
    # regroupe les arrondissements dans leur ville
    for city, (code, prefix) in VILLES.items():
        if prefix:
            m = e["Code Commune"].str.startswith(prefix)
            e.loc[m, "Code Commune"] = code
    piv = e.pivot_table(index="Code Commune", columns="CODE GRAND SECTEUR",
                        values="Conso totale (MWh)", aggfunc="sum", fill_value=0)
    names = e.groupby("Code Commune")["Nom Commune"].first()
    piv["total_mwh"] = piv.sum(axis=1)
    piv = piv[piv["total_mwh"] > 0]
    piv.insert(0, "nom", names.reindex(piv.index))
    piv.to_csv(OUT / "ore_profils_communes.csv")
    print(f"ore_profils_communes.csv : {len(piv)} communes ({last})")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])

"""Segmentation énergétique des communes françaises (K-means, non supervisé).

Chaque commune est décrite par la part de chaque secteur dans sa
consommation d'électricité (résidentiel, tertiaire, industrie, agriculture).
Le K-means regroupe les ~35 000 communes en profils ; chaque profil est
nommé d'après son centre.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from ..data import PROCESSED

SECTORS = ["RESIDENTIEL", "TERTIAIRE", "INDUSTRIE", "AGRICULTURE"]
LABELS_FR = {"RESIDENTIEL": "résidentiel", "TERTIAIRE": "tertiaire",
             "INDUSTRIE": "industriel", "AGRICULTURE": "agricole"}


def load_shares(min_mwh: float = 1000.0) -> pd.DataFrame:
    df = pd.read_csv(PROCESSED / "ore_profils_communes.csv", dtype={"Code Commune": str})
    df = df.set_index("Code Commune")
    for c in SECTORS:
        if c not in df:
            df[c] = 0.0
    df[SECTORS] = df[SECTORS].fillna(0.0)
    known = df[SECTORS].sum(axis=1)
    df = df[(df["total_mwh"] >= min_mwh) & (known > 0)]
    shares = df[SECTORS].div(known.loc[df.index], axis=0)
    shares.insert(0, "nom", df["nom"])
    return shares


def _name(center: np.ndarray) -> str:
    order = np.argsort(center)[::-1]
    a, b = SECTORS[order[0]], SECTORS[order[1]]
    if center[order[0]] >= 0.6:
        return f"Dominante {LABELS_FR[a]}"
    return f"Mixte {LABELS_FR[a]} / {LABELS_FR[b]}"


def fit_profiles(k: int = 5, random_state: int = 42) -> dict:
    shares = load_shares()
    X = shares[SECTORS].to_numpy()
    km = KMeans(n_clusters=k, n_init=10, random_state=random_state).fit(X)
    sample = np.random.default_rng(0).choice(len(X), size=min(5000, len(X)), replace=False)
    sil = float(silhouette_score(X[sample], km.labels_[sample]))
    names = [_name(c) for c in km.cluster_centers_]
    # désambiguïse les noms identiques
    seen: dict[str, int] = {}
    for i, n in enumerate(names):
        if n in seen:
            seen[n] += 1
            names[i] = f"{n} ({seen[n]})"
        else:
            seen[n] = 1
    counts = np.bincount(km.labels_, minlength=k)
    return {"model": km, "names": names, "silhouette": round(sil, 3),
            "clusters": [{"id": i, "nom": names[i], "communes": int(counts[i]),
                          "centre": {LABELS_FR[s]: round(float(v), 3) for s, v in zip(SECTORS, km.cluster_centers_[i])}}
                         for i in range(k)]}


def classify_shares(profiles: dict, parts: dict) -> dict:
    known = sum(parts.get(s, 0.0) for s in SECTORS) or 1.0
    x = np.array([[parts.get(s, 0.0) / known for s in SECTORS]])
    km = profiles["model"]
    d = np.linalg.norm(km.cluster_centers_ - x, axis=1)
    k = int(np.argmin(d))
    conf = float(np.exp(-d[k] * 8) / np.exp(-d * 8).sum())
    return {"profil": profiles["names"][k], "confiance": round(conf, 3),
            "parts": {LABELS_FR[s]: round(float(v), 3) for s, v in zip(SECTORS, x[0])}}

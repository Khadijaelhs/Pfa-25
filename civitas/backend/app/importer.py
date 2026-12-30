"""Import d'une série réelle par l'utilisateur (CSV : une colonne date, une colonne valeur).

Permet d'ajouter n'importe quelle ville (ex. Casablanca) dès que ses données
sont disponibles. Le modèle Civitas étant « global » (variables relatives au
niveau de la série), il s'applique immédiatement sans réentraînement.
"""
from __future__ import annotations

import io
import json
import re
import unicodedata

import pandas as pd

from .cities import CITIES
from .data import CUSTOM, clear_cache


def slug(text: str) -> str:
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") or "serie"


def parse_csv(content: bytes) -> pd.Series:
    text = content.decode("utf-8-sig", errors="replace")
    sep = ";" if text.count(";") > text.count(",") else ","
    df = pd.read_csv(io.StringIO(text), sep=sep)
    if df.shape[1] < 2:
        raise ValueError("Le fichier doit contenir au moins deux colonnes (date, valeur).")
    date_col = next((c for c in df.columns if re.search(r"date|jour|semaine|mois|ann", str(c), re.I)), df.columns[0])
    num_cols = [c for c in df.columns if c != date_col]
    val_col = next((c for c in num_cols if pd.to_numeric(df[c].astype(str).str.replace(",", "."), errors="coerce").notna().mean() > 0.8), None)
    if val_col is None:
        raise ValueError("Aucune colonne numérique trouvée.")
    raw_dates = df[date_col].astype(str)
    if raw_dates.str.fullmatch(r"\d{4}").all():
        dates = pd.to_datetime(raw_dates + "-01-01")
    else:
        dates = pd.to_datetime(raw_dates, errors="coerce", dayfirst=not raw_dates.str.match(r"\d{4}-").all())
    vals = pd.to_numeric(df[val_col].astype(str).str.replace(",", "."), errors="coerce")
    s = pd.Series(vals.to_numpy(), index=dates).dropna()
    s = s[s.index.notna()].sort_index()
    s = s.groupby(level=0).sum()
    if len(s) < 4:
        raise ValueError("Pas assez de points (minimum 4).")
    return s


def regularize(s: pd.Series) -> tuple[pd.Series, str]:
    step = pd.Series(s.index).diff().dt.days.median()
    if step <= 2:                                  # quotidien -> hebdomadaire (semaines complètes)
        monday = s.index - pd.to_timedelta(s.index.weekday, unit="D")
        cnt = s.groupby(monday).size()
        w = s.groupby(monday).sum()[cnt == 7]
        return w.asfreq("W-MON").interpolate(), "W"
    if step <= 10:
        monday = s.index - pd.to_timedelta(s.index.weekday, unit="D")
        return s.groupby(monday).sum().asfreq("W-MON").interpolate(), "W"
    if step <= 45:
        ms = s.index.to_period("M").to_timestamp()
        return s.groupby(ms).sum().asfreq("MS").interpolate(), "M"
    ys = s.index.to_period("Y").to_timestamp()
    return s.groupby(ys).sum().asfreq("YS").interpolate(), "A"


def import_series(content: bytes, city_name: str, service_label: str, country: str = "",
                  lat: float = 0.0, lon: float = 0.0, unit: str = "", category: str = "citoyens",
                  holidays: str | None = None) -> dict:
    s, freq = regularize(parse_csv(content))
    min_pts = {"W": 60, "M": 18, "A": 4}[freq]
    if len(s) < min_pts:
        raise ValueError(f"Série {freq} trop courte : {len(s)} points (minimum {min_pts}).")
    cid, sid = slug(city_name), slug(service_label)
    if cid in CITIES and not CITIES[cid].get("custom"):
        cid = cid + "-import"
    CUSTOM.mkdir(parents=True, exist_ok=True)
    fname = f"{cid}__{sid}.csv"
    s.rename("value").rename_axis("date").to_csv(CUSTOM / fname)

    reg_path = CUSTOM / "registry.json"
    reg = json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists() else {}
    city = reg.get(cid, {"name": city_name, "country": country, "lat": lat, "lon": lon,
                         "holidays": holidays, "custom": True, "services": []})
    city["services"] = [x for x in city["services"] if x["id"] != sid] + [{
        "id": sid, "label": service_label, "category": category, "unit": unit or "unités",
        "freq": freq, "loader": "custom", "args": {"file": fname},
        "source": "Données importées par l'utilisateur", "where": None}]
    reg[cid] = city
    reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    CITIES[cid] = city
    clear_cache()
    return {"ville": cid, "service": sid, "frequence": freq, "points": int(len(s)),
            "du": s.index[0].date().isoformat(), "au": s.index[-1].date().isoformat()}

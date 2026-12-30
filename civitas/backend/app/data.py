"""Chargement et nettoyage des données réelles.

Toutes les fonctions renvoient une pd.Series indexée par la date de début de
période (lundi pour l'hebdomadaire, 1er du mois pour le mensuel, 1er janvier
pour l'annuel), triée, sans trous.
"""
from __future__ import annotations

import datetime as dt
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from .cities import CITIES, get_service
from .config import DATA_DIR

RAW = DATA_DIR / "raw"
PROCESSED = DATA_DIR / "processed"
LIVE = DATA_DIR / "live"
CUSTOM = DATA_DIR / "custom"


# --------------------------------------------------------------------------
# Jours fériés (calcul maison, sans dépendance externe)
# --------------------------------------------------------------------------
def _nth_weekday(year: int, month: int, weekday: int, n: int) -> dt.date:
    d = dt.date(year, month, 1)
    d += dt.timedelta(days=(weekday - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def _last_weekday(year: int, month: int, weekday: int) -> dt.date:
    d = dt.date(year, month + 1, 1) - dt.timedelta(days=1) if month < 12 else dt.date(year, 12, 31)
    return d - dt.timedelta(days=(d.weekday() - weekday) % 7)


def _easter(year: int) -> dt.date:
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    month = (h + l_ - 7 * m + 114) // 31
    day = ((h + l_ - 7 * m + 114) % 31) + 1
    return dt.date(year, month, day)


@lru_cache(maxsize=64)
def holidays(country: str, year: int) -> frozenset[dt.date]:
    if country == "US":
        days = {dt.date(year, 1, 1), dt.date(year, 6, 19), dt.date(year, 7, 4),
                dt.date(year, 11, 11), dt.date(year, 12, 25),
                _nth_weekday(year, 1, 0, 3), _nth_weekday(year, 2, 0, 3),
                _last_weekday(year, 5, 0), _nth_weekday(year, 9, 0, 1),
                _nth_weekday(year, 10, 0, 2), _nth_weekday(year, 11, 3, 4)}
    elif country == "FR":
        e = _easter(year)
        days = {dt.date(year, 1, 1), dt.date(year, 5, 1), dt.date(year, 5, 8),
                dt.date(year, 7, 14), dt.date(year, 8, 15), dt.date(year, 11, 1),
                dt.date(year, 11, 11), dt.date(year, 12, 25),
                e + dt.timedelta(days=1), e + dt.timedelta(days=39), e + dt.timedelta(days=50)}
    elif country == "MA":
        days = {dt.date(year, 1, 1), dt.date(year, 1, 11), dt.date(year, 5, 1),
                dt.date(year, 7, 30), dt.date(year, 8, 14), dt.date(year, 8, 20),
                dt.date(year, 8, 21), dt.date(year, 11, 6), dt.date(year, 11, 18)}
    else:
        days = set()
    return frozenset(days)


def holidays_in_week(country: str, monday: pd.Timestamp) -> int:
    n = 0
    for k in range(7):
        d = (monday + pd.Timedelta(days=k)).date()
        if d in holidays(country, d.year):
            n += 1
    return n


# --------------------------------------------------------------------------
# 311 (Socrata) : comptages hebdomadaires
# --------------------------------------------------------------------------
def weekly_from_buckets(df: pd.DataFrame) -> pd.Series:
    """Convertit des agrégats Socrata (année civile y, semaine ISO w, n) en
    série par semaine ISO (lundi). Une semaine ISO peut être coupée entre deux
    années civiles : on répartit chaque agrégat en moyenne journalière sur les
    jours qu'il couvre réellement, puis on re-somme par semaine ISO."""
    daily = {}
    for y, w, n in df[["y", "w", "n"]].itertuples(index=False):
        days = [d for d in pd.date_range(f"{y}-01-01", f"{y}-12-31")
                if d.isocalendar().week == w]
        if not days:
            continue
        for d in days:
            daily[d] = n / len(days)
    s = pd.Series(daily).sort_index()
    return daily_to_weekly(s)


def daily_to_weekly(daily: pd.Series) -> pd.Series:
    daily = daily.sort_index()
    daily.index = pd.to_datetime(daily.index)
    monday = daily.index - pd.to_timedelta(daily.index.weekday, unit="D")
    counts = daily.groupby(monday).size()
    weekly = daily.groupby(monday).sum()
    weekly = weekly[counts == 7]          # semaines complètes uniquement
    weekly.index.name = "date"
    return weekly.asfreq("W-MON").interpolate()


def _live_path(city: str, service: str) -> Path:
    return LIVE / f"{city}__{service}.csv"


def load_socrata_weekly(city: str, service: str, file: str) -> pd.Series:
    live = _live_path(city, service)
    if live.exists():                      # données rafraîchies en direct (quotidiennes exactes)
        d = pd.read_csv(live, parse_dates=["date"]).set_index("date")["n"]
        return daily_to_weekly(d.astype(float))
    df = pd.read_csv(RAW / file)
    return weekly_from_buckets(df).astype(float)


# --------------------------------------------------------------------------
# Rouen : énergie du service de l'eau (mensuel)
# --------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _rouen_raw() -> pd.DataFrame:
    df = pd.read_csv(RAW / "rouen_energie_service_eau.csv", sep=";", encoding="utf-8-sig")
    df.columns = [c.replace("\ufeff", "").strip() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"]).dt.to_period("M").dt.to_timestamp()
    df.loc[df["conso_kwh"] < 0, "conso_kwh"] = np.nan        # relevé négatif = erreur de compteur
    return df


def load_rouen_water(fluide: str, type: str | None = None, smooth: int = 1) -> pd.Series:
    df = _rouen_raw()
    df = df[df["fluide"] == fluide]
    if type:
        df = df[df["type_batiment"] == type]
    s = df.groupby("date")["conso_kwh"].sum(min_count=1) / 1000.0   # MWh
    if not type:
        # total : on ne garde que les mois où tous les types de sites ont un relevé
        n_types = df.groupby("date")["type_batiment"].nunique()
        s = s[n_types >= n_types.max()]
    s = s.asfreq("MS").interpolate(limit_area="inside")
    if smooth > 1:   # relevés irréguliers (périodes de facturation) : moyenne glissante
        s = s.rolling(smooth).mean().dropna()
    return s


def rouen_quality_report() -> dict:
    df = pd.read_csv(RAW / "rouen_energie_service_eau.csv", sep=";", encoding="utf-8-sig")
    df.columns = [c.replace("\ufeff", "").strip() for c in df.columns]
    return {"lignes": int(len(df)), "valeurs_negatives": int((df["conso_kwh"] < 0).sum()),
            "valeurs_nulles": int((df["conso_kwh"] == 0).sum())}


# --------------------------------------------------------------------------
# Rennes : collecte des déchets (annuel)
# --------------------------------------------------------------------------
@lru_cache(maxsize=1)
def waste_table() -> pd.DataFrame:
    df = pd.read_csv(RAW / "collecte_dechets.csv", sep=";")
    df = df.dropna(subset=["ANNEE"]).sort_values("ANNEE")
    df["ANNEE"] = df["ANNEE"].astype(int)
    return df.set_index("ANNEE")


def load_waste(col: str) -> pd.Series:
    s = waste_table()[col].astype(float)
    s.index = pd.to_datetime(s.index.astype(str) + "-01-01")
    return s.asfreq("YS").interpolate()


# --------------------------------------------------------------------------
# ORE : électricité / gaz annuels par ville
# --------------------------------------------------------------------------
@lru_cache(maxsize=1)
def ore_table() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "ore_villes.csv")


def load_ore(city: str, filiere: str) -> pd.Series:
    d = ore_table()
    d = d[(d["ville"] == city) & (d["filiere"] == filiere)]
    s = d.groupby("annee")["mwh"].sum() / 1000.0          # GWh
    # années à couverture incomplète (un opérateur manquant) : < 40 % de la médiane
    s = s[s >= 0.4 * s.median()]
    # on ne garde que la plus longue période continue finale
    years = list(s.index)
    start = years[-1]
    for y in reversed(years):
        if y == start or y == start - 1:
            start = y
        else:
            break
    s = s.loc[start:]
    s.index = pd.to_datetime(s.index.astype(str) + "-01-01")
    return s.asfreq("YS").interpolate()


def ore_sector_mix(city: str, filiere: str = "Electricité") -> dict:
    d = ore_table()
    d = d[(d["ville"] == city) & (d["filiere"] == filiere)]
    if d.empty:
        return {}
    last = d["annee"].max()
    m = d[d["annee"] == last].groupby("secteur")["mwh"].sum()
    tot = m.sum()
    return {"annee": int(last), "parts": {k: round(float(v / tot), 4) for k, v in m.items() if v > 0}}


# --------------------------------------------------------------------------
# Séries importées par l'utilisateur
# --------------------------------------------------------------------------
def load_custom(file: str) -> pd.Series:
    df = pd.read_csv(CUSTOM / file, parse_dates=["date"]).set_index("date")["value"].astype(float)
    return df.sort_index()


def custom_registry() -> dict:
    p = CUSTOM / "registry.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def register_custom_cities() -> None:
    """Ajoute au registre CITIES les villes importées (data/custom/registry.json)."""
    for cid, city in custom_registry().items():
        CITIES[cid] = city


# --------------------------------------------------------------------------
# Point d'entrée unique
# --------------------------------------------------------------------------
_cache: dict[tuple[str, str], pd.Series] = {}


def clear_cache() -> None:
    _cache.clear()
    _rouen_raw.cache_clear()
    waste_table.cache_clear()
    ore_table.cache_clear()


def load_series(city: str, service: str) -> pd.Series:
    key = (city, service)
    if key in _cache:
        return _cache[key].copy()
    svc = get_service(city, service)
    loader, args = svc["loader"], svc["args"]
    if loader == "socrata_weekly":
        s = load_socrata_weekly(city, service, **args)
    elif loader == "rouen_water":
        s = load_rouen_water(**args)
    elif loader == "waste":
        s = load_waste(**args)
    elif loader == "ore":
        s = load_ore(**args)
    elif loader == "custom":
        s = load_custom(**args)
    else:
        raise ValueError(loader)
    s = s.dropna()
    s.name = f"{city}/{service}"
    _cache[key] = s
    return s.copy()

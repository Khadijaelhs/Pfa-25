"""Ingénierie de variables commune au prévisionniste et au classifieur.

Principe « global » : toutes les variables sont exprimées en log-ratio par
rapport au niveau récent de la série (scale). Le même modèle peut donc
apprendre sur plusieurs villes / services d'ordres de grandeur différents
(New York ≈ 70 000 demandes/semaine, San Francisco ≈ 16 000) et s'appliquer
directement à une série importée par l'utilisateur.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..data import holidays_in_week

LEVELS = ["Bas", "Normal", "Élevé", "Critique"]


@dataclass(frozen=True)
class FreqSpec:
    freq: str          # "W" ou "M"
    season: int        # 52 ou 12
    n_lags: int        # nombre de retards
    scale_k: int       # fenêtre du niveau de référence
    ref_k: int         # fenêtre de référence pour les classes de niveau
    horizon: int

    @property
    def offset(self):
        return pd.DateOffset(weeks=1) if self.freq == "W" else pd.DateOffset(months=1)


SPECS = {
    "W": FreqSpec("W", 52, 8, 4, 13, 8),
    "M": FreqSpec("M", 12, 6, 3, 12, 6),
}

FEATURE_NAMES: dict[str, list[str]] = {}


def _safe_log(x):
    return np.log(np.maximum(x, 1e-9))


def level_class(ratio: float) -> int:
    """Classe de niveau d'un point par rapport à sa référence récente."""
    if ratio < 0.85:
        return 0
    if ratio < 1.10:
        return 1
    if ratio < 1.25:
        return 2
    return 3


def level_ratio(values: np.ndarray, i: int, ref_k: int) -> float | None:
    if i < ref_k:
        return None
    ref = np.median(values[i - ref_k:i])
    return float(values[i] / ref) if ref > 0 else None


def origin_features(values: np.ndarray, dates: pd.DatetimeIndex, t: int, h: int,
                    spec: FreqSpec, holiday_country: str | None) -> dict | None:
    """Variables à l'origine t (dernière valeur connue) pour prévoir t+h."""
    if t < spec.n_lags:
        return None
    scale = values[t - spec.scale_k + 1:t + 1].mean()
    if scale <= 0:
        return None
    f: dict[str, float] = {"h": h}
    for i in range(spec.n_lags):
        f[f"lag_{i}"] = _safe_log(values[t - i] / scale)
    longer = values[max(0, t - 3 * spec.scale_k + 1):t - spec.scale_k + 1]
    f["trend"] = _safe_log(scale / longer.mean()) if len(longer) else 0.0
    diffs = np.diff(_safe_log(values[max(0, t - 12):t + 1]))
    f["volatility"] = float(diffs.std()) if len(diffs) > 1 else 0.0

    # saisonnalité : même période l'an dernier, ramenée au niveau de l'an dernier
    j = t + h - spec.season
    k = t - spec.season
    if k - spec.scale_k + 1 >= 0 and j >= 0:
        ly_level = values[k - spec.scale_k + 1:k + 1].mean()
        f["season_ratio"] = _safe_log(values[j] / ly_level) if ly_level > 0 else np.nan
        f["season_level"] = _safe_log(values[j] / scale)
    else:
        f["season_ratio"] = np.nan
        f["season_level"] = np.nan

    # référence utilisée par les classes de niveau
    ref = values[max(0, t - spec.ref_k + 1):t + 1]
    f["ref_level"] = _safe_log(np.median(ref) / scale)

    target_date = dates[t] + spec.offset * h
    if spec.freq == "W":
        woy = target_date.isocalendar().week
        f["sin_season"] = np.sin(2 * np.pi * woy / 52.18)
        f["cos_season"] = np.cos(2 * np.pi * woy / 52.18)
        f["month"] = target_date.month
        if holiday_country:
            f["holidays_target"] = holidays_in_week(holiday_country, target_date)
            f["holidays_origin"] = holidays_in_week(holiday_country, dates[t])
        else:
            f["holidays_target"] = 0
            f["holidays_origin"] = 0
    else:
        m = target_date.month
        f["sin_season"] = np.sin(2 * np.pi * m / 12)
        f["cos_season"] = np.cos(2 * np.pi * m / 12)
        f["month"] = m
        f["holidays_target"] = 0
        f["holidays_origin"] = 0
    f["_scale"] = scale
    return f


def build_rows(series: pd.Series, spec: FreqSpec, holiday_country: str | None,
               with_target: bool = True, origins: range | None = None) -> pd.DataFrame:
    values = series.to_numpy(dtype=float)
    dates = series.index
    rows = []
    rng = origins if origins is not None else range(len(values))
    for t in rng:
        for h in range(1, spec.horizon + 1):
            if with_target and t + h >= len(values):
                continue
            f = origin_features(values, dates, t, h, spec, holiday_country)
            if f is None:
                continue
            f["_origin"] = dates[t]
            f["_target_date"] = dates[t] + spec.offset * h
            if with_target:
                f["_y"] = values[t + h]
                f["_target"] = _safe_log(values[t + h] / f["_scale"])
                r = level_ratio(values, t + h, spec.ref_k)
                f["_class"] = level_class(r) if r is not None else -1
            rows.append(f)
    return pd.DataFrame(rows)


def feature_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if not c.startswith("_")]

"""Modèles Civitas : prévision, classification de niveau, tendance, anomalies.

- CivitasForecaster   : gradient boosting global multi-horizon (une seule
                        forêt d'arbres pour toutes les villes et tous les
                        horizons), intervalles par prédiction conforme.
- CivitasLevelClassifier : forêt aléatoire qui classe chaque période future
                        en Bas / Normal / Élevé / Critique.
- TrendModel          : projection tendancielle robuste pour les séries annuelles.
- detect_anomalies    : détection robuste (médiane / MAD) des pics et creux.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestClassifier
from sklearn.linear_model import HuberRegressor

from .features import LEVELS, FreqSpec, build_rows, feature_columns


class CivitasForecaster:
    """Gradient boosting global, cible = log(y[t+h] / niveau récent)."""

    def __init__(self, spec: FreqSpec, coverage: float = 0.8, random_state: int = 42):
        self.spec = spec
        self.coverage = coverage
        self.random_state = random_state
        self.model: HistGradientBoostingRegressor | None = None
        self.cols: list[str] = []
        self.q_by_h: dict[int, float] = {}
        self.feature_importance_: dict[str, float] = {}

    def _new_model(self) -> HistGradientBoostingRegressor:
        return HistGradientBoostingRegressor(
            loss="absolute_error", learning_rate=0.05, max_iter=400,
            max_leaf_nodes=15, min_samples_leaf=20, l2_regularization=0.5,
            random_state=self.random_state)

    @staticmethod
    def dataset(series: dict[str, tuple[pd.Series, str | None]], spec: FreqSpec) -> pd.DataFrame:
        parts = []
        for key, (s, hol) in series.items():
            df = build_rows(s, spec, hol)
            if len(df):
                df["_key"] = key
                parts.append(df)
        return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()

    def fit(self, df: pd.DataFrame) -> "CivitasForecaster":
        self.cols = feature_columns(df)
        # 1) calibration conforme : on apprend sur les 80 % les plus anciens
        cut = df["_target_date"].quantile(0.8)
        train, calib = df[df["_target_date"] <= cut], df[df["_target_date"] > cut]
        if len(calib) > 30 and len(train) > 100:
            m = self._new_model().fit(train[self.cols], train["_target"])
            res = np.abs(m.predict(calib[self.cols]) - calib["_target"].to_numpy())
            for h in range(1, self.spec.horizon + 1):
                r = res[calib["h"].to_numpy() == h]
                self.q_by_h[h] = float(np.quantile(r, self.coverage)) if len(r) > 5 else float(np.quantile(res, self.coverage))
        else:
            self.q_by_h = {h: 0.15 for h in range(1, self.spec.horizon + 1)}
        # 2) modèle final sur toutes les données
        self.model = self._new_model().fit(df[self.cols], df["_target"])
        self._importance(df)
        return self

    def _importance(self, df: pd.DataFrame, n: int = 1500) -> None:
        from sklearn.inspection import permutation_importance
        sample = df.sample(min(n, len(df)), random_state=0)
        r = permutation_importance(self.model, sample[self.cols], sample["_target"],
                                   n_repeats=3, random_state=0, scoring="neg_mean_absolute_error")
        imp = dict(zip(self.cols, np.maximum(r.importances_mean, 0)))
        tot = sum(imp.values()) or 1.0
        self.feature_importance_ = {k: round(v / tot, 4) for k, v in
                                    sorted(imp.items(), key=lambda kv: -kv[1])}

    def predict_rows(self, rows: pd.DataFrame) -> np.ndarray:
        return rows["_scale"].to_numpy() * np.exp(self.model.predict(rows[self.cols]))

    def forecast(self, s: pd.Series, holiday_country: str | None, horizon: int | None = None) -> pd.DataFrame:
        """Prévision des `horizon` prochaines périodes après la dernière observation."""
        horizon = horizon or self.spec.horizon
        t = len(s) - 1
        rows = build_rows(s, self.spec, holiday_country, with_target=False, origins=range(t, t + 1))
        rows = rows[rows["h"] <= horizon]
        log_pred = self.model.predict(rows[self.cols])
        q = rows["h"].map(self.q_by_h).to_numpy()
        scale = rows["_scale"].to_numpy()
        return pd.DataFrame({
            "date": rows["_target_date"].to_numpy(),
            "h": rows["h"].to_numpy(),
            "yhat": scale * np.exp(log_pred),
            "lo": scale * np.exp(log_pred - q),
            "hi": scale * np.exp(log_pred + q),
        })


class CivitasLevelClassifier:
    """Classe le niveau d'activité attendu de chaque période future."""

    def __init__(self, random_state: int = 42):
        self.model = RandomForestClassifier(
            n_estimators=300, max_depth=10, min_samples_leaf=5,
            class_weight="balanced_subsample", random_state=random_state, n_jobs=-1)
        self.cols: list[str] = []

    def fit(self, df: pd.DataFrame) -> "CivitasLevelClassifier":
        d = df[df["_class"] >= 0]
        self.cols = feature_columns(d)
        X = d[self.cols].fillna(0.0)
        self.model.fit(X, d["_class"].astype(int))
        return self

    def predict_proba(self, rows: pd.DataFrame) -> np.ndarray:
        proba = self.model.predict_proba(rows[self.cols].fillna(0.0))
        full = np.zeros((len(rows), len(LEVELS)))
        for j, c in enumerate(self.model.classes_):
            full[:, int(c)] = proba[:, j]
        return full

    def classify_future(self, s: pd.Series, spec: FreqSpec, holiday_country: str | None,
                        horizon: int | None = None) -> list[dict]:
        horizon = horizon or spec.horizon
        t = len(s) - 1
        rows = build_rows(s, spec, holiday_country, with_target=False, origins=range(t, t + 1))
        rows = rows[rows["h"] <= horizon]
        proba = self.predict_proba(rows)
        out = []
        for d, p in zip(rows["_target_date"], proba):
            k = int(np.argmax(p))
            out.append({"date": pd.Timestamp(d).date().isoformat(), "niveau": LEVELS[k],
                        "probas": {LEVELS[i]: round(float(p[i]), 3) for i in range(len(LEVELS))}})
        return out


class TrendModel:
    """Projection tendancielle robuste (régression de Huber sur les dernières années)."""

    def __init__(self, window: int = 10):
        self.window = window

    def forecast(self, s: pd.Series, horizon: int = 3) -> pd.DataFrame:
        y = s.to_numpy(dtype=float)[-self.window:]
        x = np.arange(len(y)).reshape(-1, 1)
        if len(y) < 4:
            last = y[-1]
            dates = [s.index[-1] + pd.DateOffset(years=h) for h in range(1, horizon + 1)]
            return pd.DataFrame({"date": dates, "h": range(1, horizon + 1), "yhat": last,
                                 "lo": last * 0.9, "hi": last * 1.1})
        m = HuberRegressor(epsilon=1.5).fit(x, y)
        resid = y - m.predict(x)
        sigma = 1.4826 * np.median(np.abs(resid - np.median(resid))) or resid.std() or 1e-6
        rows = []
        for h in range(1, horizon + 1):
            xf = np.array([[len(y) - 1 + h]])
            yh = float(m.predict(xf)[0])
            w = 1.28 * sigma * np.sqrt(1 + h / len(y) + (h ** 2) / len(y) ** 2 * 3)
            rows.append({"date": s.index[-1] + pd.DateOffset(years=h), "h": h,
                         "yhat": yh, "lo": yh - w, "hi": yh + w})
        return pd.DataFrame(rows)

    def slope_pct(self, s: pd.Series) -> float:
        y = s.to_numpy(dtype=float)[-self.window:]
        if len(y) < 3:
            return 0.0
        m = HuberRegressor(epsilon=1.5).fit(np.arange(len(y)).reshape(-1, 1), y)
        return float(m.coef_[0] / np.mean(y) * 100)


def detect_anomalies(s: pd.Series, window: int = 13, z_thresh: float = 3.5) -> list[dict]:
    """Pics / creux : écart à la médiane glissante (passée), normalisé par la MAD."""
    v = s.to_numpy(dtype=float)
    out = []
    for i in range(window, len(v)):
        ref = v[i - window:i]
        med = np.median(ref)
        mad = 1.4826 * np.median(np.abs(ref - med))
        if mad <= 0:
            continue
        z = (v[i] - med) / mad
        if abs(z) >= z_thresh:
            out.append({"date": s.index[i].date().isoformat(), "valeur": float(v[i]),
                        "attendu": float(med), "ecart_pct": round(float((v[i] / med - 1) * 100), 1),
                        "z": round(float(z), 2), "type": "pic" if z > 0 else "creux"})
    return out

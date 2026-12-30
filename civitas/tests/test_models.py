import json

import numpy as np
import pandas as pd

from app.config import REPORTS_DIR
from app.ml.features import SPECS
from app.ml.models import TrendModel, detect_anomalies
from app.services import forecast_series, future_levels, store
from app.data import load_series


def test_weekly_model_beats_baselines():
    rep = json.loads((REPORTS_DIR / "metrics.json").read_text(encoding="utf-8"))
    g = rep["modeles"]["W"]["backtest"]["global"]
    assert g["civitas"]["MAE"] < g["naif"]["MAE"]
    assert g["civitas"]["MAE"] < g["naif_saisonnier"]["MAE"]
    c = rep["modeles"]["W"]["backtest"]["classification"]
    assert c["f1_macro_civitas"] > c["f1_macro_persistance"]


def test_forecast_shape_and_interval():
    fc, meta = forecast_series("new-york", "demandes")
    assert len(fc) == SPECS["W"].horizon
    assert (fc["lo"] <= fc["yhat"]).all() and (fc["yhat"] <= fc["hi"]).all()
    assert meta["methode"] == "civitas"
    s = load_series("new-york", "demandes")
    assert fc["date"].iloc[0] == s.index[-1] + pd.Timedelta(weeks=1)


def test_classifier_probabilities():
    s = load_series("chicago", "demandes")
    fc, _ = forecast_series("chicago", "demandes", s)
    lv = future_levels("chicago", "demandes", s, fc)
    assert len(lv) == len(fc)
    for x in lv:
        if x["probas"]:
            assert abs(sum(x["probas"].values()) - 1) < 0.005


def test_global_model_on_unseen_series():
    """Le modèle global s'applique à une série jamais vue (changement d'échelle)."""
    s = load_series("san-francisco", "demandes") * 37.0
    f = store().models["W"]["forecaster"].forecast(s, "US")
    ratio = f["yhat"].iloc[0] / s.iloc[-8:].mean()
    assert 0.5 < ratio < 1.5


def test_anomaly_detection():
    s = pd.Series(np.r_[np.full(30, 100.0) + np.random.default_rng(0).normal(0, 2, 30), 200.0],
                  index=pd.date_range("2025-01-06", periods=31, freq="W-MON"))
    a = detect_anomalies(s)
    assert a and a[-1]["type"] == "pic"


def test_trend_model():
    s = pd.Series(np.arange(10, 20, dtype=float), index=pd.date_range("2010", periods=10, freq="YS"))
    f = TrendModel().forecast(s, 3)
    assert np.allclose(f["yhat"], [20, 21, 22], atol=0.2)

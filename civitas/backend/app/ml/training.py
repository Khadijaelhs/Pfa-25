"""Entraînement, évaluation (backtest) et sauvegarde des modèles Civitas.

Protocole d'évaluation (exigé par la fiche du sujet 25) :
  - séparation temporelle : les 26 dernières semaines (ou 12 derniers mois)
    servent de période de test ; le modèle n'est entraîné que sur des cibles
    antérieures au début du test (aucune fuite d'information) ;
  - comparaison avec des références simples : naïf (dernière valeur),
    naïf saisonnier (même période l'an dernier), moyenne mobile ;
  - métriques : MAE, MAPE, couverture de l'intervalle de prévision ;
  - classification : F1 macro vs référence « persistance ».
"""
from __future__ import annotations

import datetime as dt
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score

from ..cities import CITIES, all_services
from ..config import MODELS_DIR, REPORTS_DIR
from ..data import load_series
from .features import LEVELS, SPECS, build_rows, level_class, level_ratio
from .models import CivitasForecaster, CivitasLevelClassifier, TrendModel
from .profiles import fit_profiles

TEST_PERIODS = {"W": 26, "M": 12}


def collect(freq: str) -> dict[str, tuple[pd.Series, str | None]]:
    out = {}
    for cid, svc in all_services(freq):
        s = load_series(cid, svc["id"])
        if len(s) >= SPECS[freq].season // 2:
            out[f"{cid}/{svc['id']}"] = (s, CITIES[cid].get("holidays"))
    return out


def _baselines(values: np.ndarray, t: int, h: int, season: int, k: int) -> dict[str, float]:
    b = {"naif": values[t], "moyenne_mobile": values[max(0, t - k + 1):t + 1].mean()}
    j = t + h - season
    b["naif_saisonnier"] = values[j] if j >= 0 else values[t]
    return b


def backtest(freq: str, series: dict) -> dict:
    spec = SPECS[freq]
    n_test = TEST_PERIODS[freq]
    full = CivitasForecaster.dataset(series, spec)
    last_date = max(s.index[-1] for s, _ in series.values())
    test_start = last_date - spec.offset * (n_test - 1)

    train = full[full["_target_date"] < test_start]
    test = full[(full["_origin"] >= test_start - spec.offset) & (full["_target_date"] >= test_start)]
    fc = CivitasForecaster(spec).fit(train)
    clf = CivitasLevelClassifier().fit(train)

    test = test.copy()
    test["pred"] = fc.predict_rows(test)
    q = test["h"].map(fc.q_by_h).to_numpy()
    lt = np.log(test["pred"] / test["_scale"])
    test["lo"] = test["_scale"] * np.exp(lt - q)
    test["hi"] = test["_scale"] * np.exp(lt + q)

    # références
    for name in ("naif", "naif_saisonnier", "moyenne_mobile"):
        test[name] = np.nan
    for key, (s, _) in series.items():
        v = s.to_numpy(dtype=float)
        pos = {d: i for i, d in enumerate(s.index)}
        idx = test.index[test["_key"] == key]
        for r in idx:
            t = pos[test.at[r, "_origin"]]
            b = _baselines(v, t, int(test.at[r, "h"]), spec.season, spec.scale_k)
            for name, val in b.items():
                test.at[r, name] = val

    def metrics(pred_col: str, d: pd.DataFrame) -> dict:
        err = np.abs(d[pred_col] - d["_y"])
        return {"MAE": round(float(err.mean()), 2),
                "MAPE": round(float((err / d["_y"].abs()).mean() * 100), 2)}

    res = {"periode_test": f"{test_start.date()} → {last_date.date()}",
           "n_previsions": int(len(test)),
           "global": {m: metrics(c, test) for m, c in
                      [("civitas", "pred"), ("naif", "naif"),
                       ("naif_saisonnier", "naif_saisonnier"), ("moyenne_mobile", "moyenne_mobile")]},
           "couverture_intervalle": round(float(((test["_y"] >= test["lo"]) & (test["_y"] <= test["hi"])).mean()), 3),
           "couverture_cible": fc.coverage,
           "par_horizon": {}, "par_serie": {}}
    for h in range(1, spec.horizon + 1):
        d = test[test["h"] == h]
        if len(d):
            res["par_horizon"][h] = {"civitas": metrics("pred", d)["MAPE"],
                                     "naif_saisonnier": metrics("naif_saisonnier", d)["MAPE"],
                                     "naif": metrics("naif", d)["MAPE"]}
    res["selection"] = {}
    for key in series:
        d = test[test["_key"] == key]
        if len(d):
            ms = {m: metrics(c, d) for m, c in [("civitas", "pred"), ("naif", "naif"),
                                                 ("naif_saisonnier", "naif_saisonnier"),
                                                 ("moyenne_mobile", "moyenne_mobile")]}
            res["par_serie"][key] = ms
            best = min(ms, key=lambda m: ms[m]["MAE"])
            # le modèle Civitas est conservé s'il est à moins de 2 % de la meilleure référence
            if ms["civitas"]["MAE"] <= 1.02 * ms[best]["MAE"]:
                best = "civitas"
            res["selection"][key] = {"methode": best, "MAPE": ms[best]["MAPE"]}

    # classification
    d = test[test["_class"] >= 0].copy()
    if len(d):
        pred_cls = clf.predict_proba(d).argmax(axis=1)
        persist = []
        for key, origin in zip(d["_key"], d["_origin"]):
            s = series[key][0]
            v = s.to_numpy(dtype=float)
            t = s.index.get_loc(origin)
            rr = level_ratio(v, t, spec.ref_k)
            persist.append(level_class(rr) if rr is not None else 1)
        y = d["_class"].astype(int).to_numpy()
        res["classification"] = {
            "f1_macro_civitas": round(float(f1_score(y, pred_cls, average="macro", labels=range(4), zero_division=0)), 3),
            "f1_macro_persistance": round(float(f1_score(y, persist, average="macro", labels=range(4), zero_division=0)), 3),
            "f1_macro_toujours_normal": round(float(f1_score(y, np.ones_like(y), average="macro", labels=range(4), zero_division=0)), 3),
            "exactitude_civitas": round(float((pred_cls == y).mean()), 3),
            "matrice_confusion": confusion_matrix(y, pred_cls, labels=range(4)).tolist(),
            "classes": LEVELS,
            "repartition_test": {LEVELS[i]: int((y == i).sum()) for i in range(4)},
        }
    return res


def backtest_trend() -> dict:
    """Validation « leave-last-3-out » des séries annuelles + sélection par série."""
    tm = TrendModel()
    errs, errs_naive, selection = [], [], {}
    for cid, svc in all_services("A"):
        s = load_series(cid, svc["id"])
        if len(s) < 8:
            continue
        train, test = s.iloc[:-3], s.iloc[-3:]
        f = tm.forecast(train, 3)
        e_t = list(np.abs(f["yhat"].to_numpy() - test.to_numpy()) / test.to_numpy())
        e_n = list(np.abs(train.iloc[-1] - test.to_numpy()) / test.to_numpy())
        errs += e_t
        errs_naive += e_n
        mt, mn = float(np.mean(e_t) * 100), float(np.mean(e_n) * 100)
        selection[f"{cid}/{svc['id']}"] = ({"methode": "tendance", "MAPE": round(mt, 2)} if mt <= mn
                                           else {"methode": "naif", "MAPE": round(mn, 2)})
    sel_err = np.mean([v["MAPE"] for v in selection.values()]) if selection else None
    return {"MAPE_tendance": round(float(np.mean(errs) * 100), 2),
            "MAPE_naif": round(float(np.mean(errs_naive) * 100), 2),
            "MAPE_apres_selection": round(float(sel_err), 2) if sel_err is not None else None,
            "n": len(errs), "selection": selection}


def train_all(verbose: bool = True) -> dict:
    report: dict = {"date_entrainement": dt.datetime.now().isoformat(timespec="seconds"), "modeles": {}}
    for freq in ("W", "M"):
        series = collect(freq)
        if not series:
            continue
        spec = SPECS[freq]
        if verbose:
            print(f"[{freq}] backtest sur {len(series)} séries…")
        bt = backtest(freq, series)
        full = CivitasForecaster.dataset(series, spec)
        fc = CivitasForecaster(spec).fit(full)
        clf = CivitasLevelClassifier().fit(full)
        joblib.dump({"forecaster": fc, "classifier": clf, "spec": spec}, MODELS_DIR / f"civitas_{freq}.joblib")
        report["modeles"][freq] = {
            "series": list(series), "lignes_apprentissage": int(len(full)),
            "horizon": spec.horizon, "backtest": bt,
            "importance_variables": dict(list(fc.feature_importance_.items())[:12]),
            "quantiles_conformes": {int(k): round(v, 4) for k, v in fc.q_by_h.items()},
        }
        if verbose:
            g = bt["global"]
            print(f"   MAPE civitas={g['civitas']['MAPE']}%  naïf={g['naif']['MAPE']}%  "
                  f"saisonnier={g['naif_saisonnier']['MAPE']}%  couverture={bt['couverture_intervalle']}")
            if "classification" in bt:
                c = bt["classification"]
                print(f"   F1 macro civitas={c['f1_macro_civitas']} persistance={c['f1_macro_persistance']}")
    report["modeles"]["A"] = {"type": "TrendModel (Huber)", "backtest": backtest_trend()}
    prof = fit_profiles()
    joblib.dump(prof, MODELS_DIR / "civitas_profils.joblib")
    report["profils"] = {"silhouette": prof["silhouette"], "clusters": prof["clusters"]}
    (REPORTS_DIR / "metrics.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str),
                                              encoding="utf-8")
    if verbose:
        print("Modèles enregistrés dans", MODELS_DIR)
    return report


if __name__ == "__main__":
    train_all()

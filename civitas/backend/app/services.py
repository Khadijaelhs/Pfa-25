"""Couche métier : assemble données, modèles et règles pour l'API."""
from __future__ import annotations

import json
import threading

import joblib
import numpy as np
import pandas as pd

from .cities import CITIES, get_city, get_service
from .config import HORIZON, MODELS_DIR, REPORTS_DIR
from .data import ore_sector_mix, waste_table, load_series
from .ml.features import LEVELS, SPECS, level_class
from .ml.models import TrendModel, detect_anomalies

FREQ_LABEL = {"W": "hebdomadaire", "M": "mensuelle", "A": "annuelle"}
METHOD_LABEL = {"civitas": "Modèle Civitas (gradient boosting global)",
                "naif": "Référence naïve (dernière valeur)",
                "naif_saisonnier": "Référence saisonnière (an dernier)",
                "moyenne_mobile": "Moyenne mobile",
                "tendance": "Projection tendancielle robuste (Huber)"}


class ModelStore:
    _lock = threading.Lock()

    def __init__(self):
        self.models: dict[str, dict] = {}
        self.report: dict = {}
        self.profiles: dict | None = None
        self.reload()

    def reload(self) -> None:
        with self._lock:
            self.models = {}
            for f in ("W", "M"):
                p = MODELS_DIR / f"civitas_{f}.joblib"
                if p.exists():
                    self.models[f] = joblib.load(p)
            p = MODELS_DIR / "civitas_profils.joblib"
            self.profiles = joblib.load(p) if p.exists() else None
            p = REPORTS_DIR / "metrics.json"
            self.report = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    @property
    def ready(self) -> bool:
        return bool(self.models)

    def selection(self, freq: str, key: str) -> dict:
        try:
            return self.report["modeles"][freq]["backtest"]["selection"][key]
        except KeyError:
            return {"methode": "civitas", "MAPE": None}

    def classifier_validated(self, freq: str) -> bool:
        try:
            c = self.report["modeles"][freq]["backtest"]["classification"]
            return c["f1_macro_civitas"] > c["f1_macro_persistance"]
        except KeyError:
            return False


STORE: ModelStore | None = None


def store() -> ModelStore:
    global STORE
    if STORE is None:
        STORE = ModelStore()
    return STORE


# --------------------------------------------------------------------------
def _iso(d) -> str:
    return pd.Timestamp(d).date().isoformat()


def _baseline_forecast(s: pd.Series, method: str, freq: str, horizon: int, mape: float | None) -> pd.DataFrame:
    spec = SPECS[freq]
    v = s.to_numpy(dtype=float)
    rows = []
    for h in range(1, horizon + 1):
        if method == "naif_saisonnier" and len(v) + h - 1 - spec.season >= 0:
            yh = v[len(v) - 1 + h - spec.season]
        elif method == "moyenne_mobile":
            yh = v[-spec.scale_k:].mean()
        else:
            yh = v[-1]
        w = (mape or 15.0) / 100 * 1.3
        rows.append({"date": s.index[-1] + spec.offset * h, "h": h, "yhat": yh,
                     "lo": yh * (1 - w), "hi": yh * (1 + w)})
    return pd.DataFrame(rows)


def forecast_series(city: str, service: str, s: pd.Series | None = None,
                    horizon: int | None = None) -> tuple[pd.DataFrame, dict]:
    svc = get_service(city, service)
    freq = svc["freq"]
    s = load_series(city, service) if s is None else s
    horizon = horizon or HORIZON[freq]
    hol = CITIES[city].get("holidays")
    st = store()
    if freq == "A":
        bt = st.report.get("modeles", {}).get("A", {}).get("backtest", {})
        sel = bt.get("selection", {}).get(f"{city}/{service}", {"methode": "tendance", "MAPE": None})
        f = TrendModel().forecast(s, horizon)
        if sel["methode"] == "naif":
            last = float(s.iloc[-1])
            w = (sel["MAPE"] or 5.0) / 100 * 1.3
            f["yhat"] = last
            f["lo"] = [last * (1 - w * (1 + 0.3 * (h - 1))) for h in f["h"]]
            f["hi"] = [last * (1 + w * (1 + 0.3 * (h - 1))) for h in f["h"]]
        return f, {"methode": sel["methode"], "libelle": METHOD_LABEL[sel["methode"]],
                   "mape_backtest": sel["MAPE"]}
    sel = st.selection(freq, f"{city}/{service}")
    method = sel["methode"]
    if method == "civitas" and freq in st.models:
        f = st.models[freq]["forecaster"].forecast(s, hol, horizon)
    else:
        if method == "civitas":
            method = "naif_saisonnier"
        f = _baseline_forecast(s, method, freq, horizon, sel.get("MAPE"))
    return f, {"methode": method, "libelle": METHOD_LABEL[method], "mape_backtest": sel.get("MAPE")}


def future_levels(city: str, service: str, s: pd.Series, fc: pd.DataFrame) -> list[dict]:
    """Niveau prévu (Bas/Normal/Élevé/Critique) de chaque période future."""
    svc = get_service(city, service)
    freq = svc["freq"]
    if freq == "A":
        return []
    spec = SPECS[freq]
    st = store()
    ref = float(np.median(s.to_numpy()[-spec.ref_k:]))
    rule = [{"date": _iso(d), "niveau": LEVELS[level_class(y / ref)], "probas": None,
             "ratio": round(float(y / ref), 3)} for d, y in zip(fc["date"], fc["yhat"])]
    if freq in st.models and st.classifier_validated(freq):
        clf = st.models[freq]["classifier"].classify_future(s, spec, CITIES[city].get("holidays"), len(fc))
        for r, c in zip(rule, clf):
            r["niveau"], r["probas"] = c["niveau"], c["probas"]
            r["source"] = "classifieur Civitas"
    else:
        for r in rule:
            r["source"] = "règle (ratio à la médiane récente)"
    return rule


def history_levels(s: pd.Series, freq: str) -> list[str | None]:
    if freq == "A":
        return [None] * len(s)
    k = SPECS[freq].ref_k
    v = s.to_numpy(dtype=float)
    out = []
    for i in range(len(v)):
        if i < k:
            out.append(None)
        else:
            out.append(LEVELS[level_class(v[i] / np.median(v[i - k:i]))])
    return out


def _kpi(s: pd.Series, freq: str) -> dict:
    last, prev = float(s.iloc[-1]), float(s.iloc[-2]) if len(s) > 1 else float("nan")
    lag = {"W": 52, "M": 12, "A": 1}[freq]
    yoy = float(s.iloc[-1 - lag]) if len(s) > lag else None
    return {"date": _iso(s.index[-1]), "valeur": round(last, 2),
            "precedent": round(prev, 2),
            "variation_pct": round((last / prev - 1) * 100, 1) if prev else None,
            "variation_an_pct": round((last / yoy - 1) * 100, 1) if yoy else None}


def service_detail(city: str, service: str, horizon: int | None = None, history: int | None = None) -> dict:
    svc = get_service(city, service)
    freq = svc["freq"]
    s = load_series(city, service)
    fc, meta = forecast_series(city, service, s, horizon)
    levels = future_levels(city, service, s, fc)
    hist_n = history or {"W": 104, "M": 120, "A": 40}[freq]
    sh = s.iloc[-hist_n:]
    hl = history_levels(s, freq)[-hist_n:]
    anomalies = detect_anomalies(s, window={"W": 13, "M": 12, "A": 6}[freq]) if freq != "A" else []
    out = {
        "ville": city, "service": {k: v for k, v in svc.items() if k not in ("loader", "args", "where")},
        "frequence": FREQ_LABEL[freq],
        "kpi": _kpi(s, freq),
        "historique": [{"date": _iso(d), "valeur": round(float(v), 2), "niveau": l}
                       for d, v, l in zip(sh.index, sh.to_numpy(), hl)],
        "prevision": [{"date": _iso(r.date), "h": int(r.h), "valeur": round(float(r.yhat), 2),
                       "bas": round(float(r.lo), 2), "haut": round(float(r.hi), 2)} for r in fc.itertuples()],
        "niveaux_prevus": levels,
        "modele": meta,
        "anomalies": anomalies[-15:],
        "nb_points": int(len(s)), "debut": _iso(s.index[0]),
    }
    if freq == "A":
        out["tendance_pct_an"] = round(TrendModel().slope_pct(s), 2)
    return out


def _service_card(city: str, svc: dict) -> dict:
    s = load_series(city, svc["id"])
    fc, meta = forecast_series(city, svc["id"], s)
    lv = future_levels(city, svc["id"], s, fc)
    return {"id": svc["id"], "label": svc["label"], "category": svc["category"],
            "unit": svc["unit"], "freq": svc["freq"], "frequence": FREQ_LABEL[svc["freq"]],
            "kpi": _kpi(s, svc["freq"]),
            "sparkline": [round(float(x), 2) for x in s.iloc[-12:].to_numpy()],
            "prochaine": {"date": _iso(fc["date"].iloc[0]), "valeur": round(float(fc["yhat"].iloc[0]), 2),
                          "niveau": lv[0]["niveau"] if lv else None},
            "methode": meta["methode"]}


def city_overview(city: str) -> dict:
    c = get_city(city)
    cards = [_service_card(city, s) for s in c["services"]]
    alerts = city_alerts(city)
    out = {"id": city, "nom": c["name"], "pays": c["country"], "lat": c["lat"], "lon": c["lon"],
           "services": cards, "alertes": alerts[:8]}
    mix = ore_sector_mix(city)
    if mix:
        out["mix_electrique"] = mix
        st = store()
        if st.profiles:
            from .ml.profiles import classify_shares
            out["profil_energetique"] = classify_shares(st.profiles, mix["parts"])
    out["durable"] = sustainability(city)
    return out


def sustainability(city: str) -> dict | None:
    """Indicateur « ville plus verte » calculé sur les données réelles disponibles."""
    if city == "rennes":
        w = waste_table()
        first, last = w.index[0], w.index[-1]
        om0, om1 = float(w.loc[first, "COLL_OM_HAB"]), float(w.loc[last, "COLL_OM_HAB"])
        rec = float(w.loc[last, "COLL_DMREC_HAB"]) / float(w.loc[last, "COLL_DECHETS_ENS_HAB"]) * 100
        return {"titre": "Moins d'ordures ménagères",
                "valeur": f"{(om1 / om0 - 1) * 100:+.0f} %",
                "texte": f"Ordures ménagères résiduelles par habitant entre {first} et {last} "
                         f"({om0:.0f} → {om1:.0f} kg/hab). Part de la collecte sélective : {rec:.0f} %."}
    try:
        e = load_series(city, "electricite")
    except KeyError:
        return None
    ref_year = 2019 if pd.Timestamp("2019-01-01") in e.index else e.index[0].year
    e0 = float(e.loc[f"{ref_year}-01-01"])
    e1 = float(e.iloc[-1])
    return {"titre": "Sobriété électrique",
            "valeur": f"{(e1 / e0 - 1) * 100:+.1f} %",
            "texte": f"Consommation d'électricité {e.index[-1].year} vs {ref_year} : "
                     f"{e1 - e0:+,.0f} GWh".replace(",", " ")}


def city_alerts(city: str) -> list[dict]:
    """Alertes = anomalies récentes observées + périodes futures classées Élevé/Critique."""
    c = get_city(city)
    alerts = []
    for svc in c["services"]:
        freq = svc["freq"]
        if freq == "A":
            continue
        s = load_series(city, svc["id"])
        recent_cut = s.index[-min(8, len(s))]
        for a in detect_anomalies(s, window={"W": 13, "M": 12}[freq]):
            if pd.Timestamp(a["date"]) >= recent_cut:
                alerts.append({"type": "anomalie", "service": svc["label"], "service_id": svc["id"],
                               "date": a["date"], "gravite": "important" if abs(a["z"]) > 5 else "info",
                               "message": f"{'Pic' if a['type'] == 'pic' else 'Creux'} inhabituel : "
                                          f"{a['ecart_pct']:+.0f} % par rapport au niveau habituel"})
        fc, _ = forecast_series(city, svc["id"], s)
        for lv in future_levels(city, svc["id"], s, fc):
            if lv["probas"]:
                p_high = lv["probas"]["Élevé"] + lv["probas"]["Critique"]
                if p_high < 0.5:
                    continue
                grav = "important" if lv["probas"]["Critique"] >= 0.35 else "attention"
                msg = f"Risque de forte activité : probabilité {p_high * 100:.0f} % (niveau {lv['niveau'].lower()})"
            elif lv["niveau"] in ("Élevé", "Critique"):
                grav = "important" if lv["niveau"] == "Critique" else "attention"
                msg = f"Activité prévue {lv['niveau'].lower()} (×{lv['ratio']:.2f} la médiane récente)"
            else:
                continue
            alerts.append({"type": "prevision", "service": svc["label"], "service_id": svc["id"],
                           "date": lv["date"], "gravite": grav, "message": msg})
    order = {"important": 0, "attention": 1, "info": 2}
    return sorted(alerts, key=lambda a: (order[a["gravite"]], a["date"]))


def scenario(city: str, service: str, variation_pct: float = 0.0, evenement: str = "aucun",
             semaines_evenement: list[int] | None = None, capacite: float | None = None,
             horizon: int | None = None) -> dict:
    """Scénario de planification « et si… ». Aide à la décision uniquement :
    aucune décision n'est appliquée automatiquement (exigence éthique du sujet)."""
    svc = get_service(city, service)
    s = load_series(city, service)
    fc, meta = forecast_series(city, service, s, horizon)
    mult = {"aucun": 1.0, "canicule": 1.25, "tempete": 1.40, "fetes": 0.80, "greve": 1.30,
            "campagne_sensibilisation": 0.90}.get(evenement, 1.0)
    affected = set(semaines_evenement or [1, 2])
    rows = []
    for r in fc.itertuples():
        f = (1 + variation_pct / 100) * (mult if r.h in affected else 1.0)
        rows.append({"date": _iso(r.date), "h": int(r.h), "reference": round(float(r.yhat), 2),
                     "scenario": round(float(r.yhat * f), 2), "haut": round(float(r.hi * f), 2)})
    reco = []
    if capacite:
        over = [x for x in rows if x["scenario"] > capacite]
        risk = [x for x in rows if x["haut"] > capacite and x["scenario"] <= capacite]
        for x in over:
            reco.append(f"{x['date']} : dépassement prévu de {x['scenario'] - capacite:,.0f} {svc['unit']} "
                        f"({(x['scenario'] / capacite - 1) * 100:+.0f} %) — envisager un renfort d'équipes."
                        .replace(",", " "))
        for x in risk:
            reco.append(f"{x['date']} : risque de dépassement (borne haute) — prévoir une astreinte.")
        if not over and not risk:
            reco.append("Capacité suffisante sur tout l'horizon, y compris dans le pire cas.")
    total_ref = sum(x["reference"] for x in rows)
    total_sc = sum(x["scenario"] for x in rows)
    return {"ville": city, "service": svc["label"], "unite": svc["unit"], "modele": meta,
            "parametres": {"variation_pct": variation_pct, "evenement": evenement,
                           "multiplicateur": mult, "periodes_touchees": sorted(affected), "capacite": capacite},
            "periodes": rows, "total_reference": round(total_ref, 1), "total_scenario": round(total_sc, 1),
            "ecart_pct": round((total_sc / total_ref - 1) * 100, 1) if total_ref else 0,
            "recommandations": reco,
            "avertissement": "Aide à la décision : ces suggestions doivent être validées par un agent. "
                             "Civitas n'automatise aucune décision publique."}

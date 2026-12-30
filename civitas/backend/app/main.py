"""API Civitas (FastAPI) + service de l'interface web."""
from __future__ import annotations

import io
import threading

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import services
from .auth import admin_user, authenticate, current_user, make_token
from .cities import CITIES, get_service
from .config import FRONTEND_DIR
from .data import load_series, register_custom_cities

app = FastAPI(title="Civitas — Pilotage des services publics", version="1.0.0",
              description="Tableau de bord municipal avec prévision et classification par apprentissage automatique.")

register_custom_cities()


def _404(fn, *a, **k):
    try:
        return fn(*a, **k)
    except KeyError as exc:
        raise HTTPException(404, f"Introuvable : {exc}") from exc


# ------------------------------------------------------------------ auth
class LoginIn(BaseModel):
    login: str
    password: str


@app.post("/api/auth/login")
def login(body: LoginIn):
    u = authenticate(body.login, body.password)
    if not u:
        raise HTTPException(401, "Identifiant ou mot de passe incorrect")
    return {"token": make_token(u["login"], u["role"], u["nom"]), "utilisateur": u}


@app.get("/api/me")
def me(user: dict = Depends(current_user)):
    return {"login": user["sub"], "nom": user["nom"], "role": user["role"]}


@app.get("/api/health")
def health():
    st = services.store()
    return {"statut": "ok", "modeles_charges": st.ready, "villes": len(CITIES),
            "entrainement": st.report.get("date_entrainement")}


# ------------------------------------------------------------------ données
@app.get("/api/cities")
def cities(user: dict = Depends(current_user)):
    out = []
    for cid, c in CITIES.items():
        freqs = sorted({s["freq"] for s in c["services"]})
        out.append({"id": cid, "nom": c["name"], "pays": c["country"], "lat": c["lat"], "lon": c["lon"],
                    "services": len(c["services"]), "frequences": freqs, "importee": bool(c.get("custom"))})
    return out


@app.get("/api/cities/{city}")
def city(city: str, user: dict = Depends(current_user)):
    return _404(services.city_overview, city)


@app.get("/api/cities/{city}/services/{service}")
def service(city: str, service: str, horizon: int | None = None, history: int | None = None,
            user: dict = Depends(current_user)):
    if horizon is not None and not 1 <= horizon <= 12:
        raise HTTPException(422, "horizon entre 1 et 12")
    return _404(services.service_detail, city, service, horizon, history)


@app.get("/api/cities/{city}/alerts")
def alerts(city: str, user: dict = Depends(current_user)):
    return _404(services.city_alerts, city)


@app.get("/api/export/{city}/{service}.csv")
def export_csv(city: str, service: str, user: dict = Depends(current_user)):
    d = _404(services.service_detail, city, service)
    buf = io.StringIO()
    buf.write("date;type;valeur;borne_basse;borne_haute;niveau\n")
    for h in d["historique"]:
        buf.write(f"{h['date']};observe;{h['valeur']};;;{h['niveau'] or ''}\n")
    lv = {x["date"]: x["niveau"] for x in d["niveaux_prevus"]}
    for p in d["prevision"]:
        buf.write(f"{p['date']};prevision;{p['valeur']};{p['bas']};{p['haut']};{lv.get(p['date'], '')}\n")
    buf.seek(0)
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": f"attachment; filename=civitas_{city}_{service}.csv"})


class ScenarioIn(BaseModel):
    ville: str
    service: str
    variation_pct: float = Field(0.0, ge=-50, le=100)
    evenement: str = "aucun"
    periodes_evenement: list[int] = [1, 2]
    capacite: float | None = None
    horizon: int | None = Field(None, ge=1, le=12)


@app.post("/api/scenario")
def scenario(body: ScenarioIn, user: dict = Depends(current_user)):
    return _404(services.scenario, body.ville, body.service, body.variation_pct, body.evenement,
                body.periodes_evenement, body.capacite, body.horizon)


@app.get("/api/models/report")
def models_report(user: dict = Depends(current_user)):
    return services.store().report


# ------------------------------------------------------------------ administration
_train_lock = threading.Lock()


def _retrain():
    from .ml.training import train_all
    with _train_lock:
        train_all(verbose=False)
        services.store().reload()


@app.post("/api/admin/retrain")
def retrain(user: dict = Depends(admin_user)):
    if _train_lock.locked():
        raise HTTPException(409, "Entraînement déjà en cours")
    threading.Thread(target=_retrain, daemon=True).start()
    return {"statut": "entraînement lancé en arrière-plan"}


@app.post("/api/admin/refresh/{city}")
def refresh(city: str, retrain_after: bool = True, user: dict = Depends(admin_user)):
    from .live import refresh_city
    try:
        rep = refresh_city(city)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except OSError as exc:
        raise HTTPException(502, f"Portail open data injoignable : {exc}") from exc
    if retrain_after and not _train_lock.locked():
        threading.Thread(target=_retrain, daemon=True).start()
    return {"ville": city, "resultat": rep, "reentrainement": retrain_after}


@app.post("/api/admin/import")
async def import_data(fichier: UploadFile = File(...), ville: str = Form(...), service: str = Form(...),
                      pays: str = Form(""), lat: float = Form(0.0), lon: float = Form(0.0),
                      unite: str = Form(""), categorie: str = Form("citoyens"),
                      jours_feries: str = Form(""), user: dict = Depends(admin_user)):
    from .importer import import_series
    content = await fichier.read()
    if len(content) > 10_000_000:
        raise HTTPException(413, "Fichier trop volumineux (10 Mo max)")
    try:
        res = import_series(content, ville, service, pays, lat, lon, unite, categorie, jours_feries or None)
    except (ValueError, KeyError) as exc:
        raise HTTPException(422, str(exc)) from exc
    load_series(res["ville"], res["service"])
    get_service(res["ville"], res["service"])
    return res


# ------------------------------------------------------------------ interface web
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(FRONTEND_DIR / "index.html")

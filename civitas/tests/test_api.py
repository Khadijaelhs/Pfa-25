import json
import shutil

import numpy as np
import pandas as pd


def test_health(client):
    assert client.get("/api/health").json()["statut"] == "ok"


def test_auth_required(client):
    assert client.get("/api/cities").status_code == 401
    assert client.post("/api/auth/login", json={"login": "admin", "password": "faux"}).status_code == 401


def test_cities_and_overview(client, agent_headers):
    cities = client.get("/api/cities", headers=agent_headers).json()
    ids = {c["id"] for c in cities}
    assert {"new-york", "chicago", "san-francisco", "rennes", "rouen", "paris"} <= ids
    ov = client.get("/api/cities/rennes", headers=agent_headers).json()
    assert ov["durable"] and ov["profil_energetique"]
    assert client.get("/api/cities/atlantis", headers=agent_headers).status_code == 404


def test_service_detail(client, agent_headers):
    d = client.get("/api/cities/new-york/services/proprete?horizon=4", headers=agent_headers).json()
    assert len(d["prevision"]) == 4 and len(d["niveaux_prevus"]) == 4
    assert d["historique"][-1]["date"] < d["prevision"][0]["date"]


def test_scenario_recommendations(client, agent_headers):
    r = client.post("/api/scenario", headers=agent_headers, json={
        "ville": "chicago", "service": "demandes", "variation_pct": 20, "evenement": "tempete", "capacite": 20000}).json()
    assert r["ecart_pct"] > 20 and r["recommandations"]
    assert "n'automatise aucune décision" in r["avertissement"]


def test_export_csv(client, agent_headers):
    r = client.get("/api/export/san-francisco/demandes.csv", headers=agent_headers)
    assert r.status_code == 200 and "prevision" in r.text


def test_admin_only(client, agent_headers):
    assert client.post("/api/admin/retrain", headers=agent_headers).status_code == 403


def test_import_new_city(client, admin_headers):
    from app.data import CUSTOM
    from app.cities import CITIES
    idx = pd.date_range("2024-01-01", "2025-12-31", freq="D")
    rng = np.random.default_rng(1)
    vals = 1000 + 200 * np.sin(np.arange(len(idx)) / 58) + rng.normal(0, 30, len(idx))
    csv = "date;valeur\n" + "\n".join(f"{d.date()};{v:.1f}" for d, v in zip(idx, vals))
    reg = CUSTOM / "registry.json"
    backup = reg.read_text(encoding="utf-8") if reg.exists() else None
    try:
        r = client.post("/api/admin/import", headers=admin_headers,
                        data={"ville": "Ville Test", "service": "Eau potable", "pays": "Maroc", "unite": "m3", "categorie": "eau"},
                        files={"fichier": ("test.csv", csv.encode(), "text/csv")})
        assert r.status_code == 200, r.text
        res = r.json()
        assert res["frequence"] == "W"
        d = client.get(f"/api/cities/{res['ville']}/services/{res['service']}", headers=admin_headers).json()
        assert len(d["prevision"]) == 8
    finally:
        CITIES.pop("ville-test", None)
        (CUSTOM / "ville-test__eau-potable.csv").unlink(missing_ok=True)
        if backup is None:
            reg.unlink(missing_ok=True)
        else:
            reg.write_text(backup, encoding="utf-8")

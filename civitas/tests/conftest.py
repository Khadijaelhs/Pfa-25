import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


@pytest.fixture(scope="session", autouse=True)
def trained_models():
    from app.config import MODELS_DIR
    if not (MODELS_DIR / "civitas_W.joblib").exists():
        from app.ml.training import train_all
        train_all(verbose=False)


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app)


@pytest.fixture(scope="session")
def admin_headers(client):
    from app.config import ADMIN_PASSWORD, ADMIN_USER
    r = client.post("/api/auth/login", json={"login": ADMIN_USER, "password": ADMIN_PASSWORD})
    assert r.status_code == 200
    return {"Authorization": "Bearer " + r.json()["token"]}


@pytest.fixture(scope="session")
def agent_headers(client):
    r = client.post("/api/auth/login", json={"login": "agent", "password": "agent2026"})
    assert r.status_code == 200
    return {"Authorization": "Bearer " + r.json()["token"]}

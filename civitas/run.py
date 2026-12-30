"""Lance Civitas : entraîne les modèles au premier démarrage puis démarre le serveur web.

    python run.py            ->  http://localhost:8000
    python run.py --port 9000 --retrain
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--retrain", action="store_true", help="réentraîner les modèles avant de démarrer")
    a = p.parse_args()

    from app.config import MODELS_DIR
    if a.retrain or not (MODELS_DIR / "civitas_W.joblib").exists():
        from app.ml.training import train_all
        print("Entraînement des modèles Civitas (≈ 30 s)…")
        train_all()

    import uvicorn
    print(f"\n  Civitas est prêt : http://{'localhost' if a.host in ('127.0.0.1', '0.0.0.0') else a.host}:{a.port}\n")
    uvicorn.run("app.main:app", host=a.host, port=a.port, app_dir=str(Path(__file__).resolve().parent / "backend"))

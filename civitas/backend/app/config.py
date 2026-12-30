"""Configuration (variables d'environnement)."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("CIVITAS_DATA_DIR", ROOT / "data"))
MODELS_DIR = Path(os.getenv("CIVITAS_MODELS_DIR", ROOT / "models"))
REPORTS_DIR = Path(os.getenv("CIVITAS_REPORTS_DIR", ROOT / "reports"))
FRONTEND_DIR = ROOT / "frontend"

# Sécurité : changer ces valeurs en production (fichier .env ou variables d'environnement)
SECRET_KEY = os.getenv("CIVITAS_SECRET_KEY", "change-moi-civitas-secret")
ADMIN_USER = os.getenv("CIVITAS_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("CIVITAS_ADMIN_PASSWORD", "civitas2026")
TOKEN_TTL_HOURS = int(os.getenv("CIVITAS_TOKEN_TTL_HOURS", "12"))

# Horizons de prévision
HORIZON = {"W": 8, "M": 6, "A": 3}     # 8 semaines, 6 mois, 3 ans

for d in (DATA_DIR / "live", DATA_DIR / "custom", MODELS_DIR, REPORTS_DIR):
    d.mkdir(parents=True, exist_ok=True)

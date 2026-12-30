"""Contrôle d'accès minimal : utilisateurs hachés (PBKDF2) + jetons signés HMAC.

Rôles : "admin" (import de données, rafraîchissement, réentraînement)
        "agent" (consultation, scénarios).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import ADMIN_PASSWORD, ADMIN_USER, DATA_DIR, SECRET_KEY, TOKEN_TTL_HOURS

USERS_FILE = DATA_DIR / "users.json"
_bearer = HTTPBearer(auto_error=False)


def _hash(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return base64.b64encode(salt).decode() + "$" + base64.b64encode(dk).decode()


def _verify(password: str, stored: str) -> bool:
    salt_b64, _ = stored.split("$", 1)
    return hmac.compare_digest(_hash(password, base64.b64decode(salt_b64)), stored)


def load_users() -> dict:
    if not USERS_FILE.exists():
        users = {
            ADMIN_USER: {"nom": "Administrateur Civitas", "role": "admin", "hash": _hash(ADMIN_PASSWORD)},
            "agent": {"nom": "Agent municipal", "role": "agent", "hash": _hash("agent2026")},
        }
        USERS_FILE.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
    return json.loads(USERS_FILE.read_text(encoding="utf-8"))


def add_user(login: str, password: str, nom: str, role: str = "agent") -> None:
    users = load_users()
    users[login] = {"nom": nom, "role": role, "hash": _hash(password)}
    USERS_FILE.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def make_token(login: str, role: str, nom: str) -> str:
    payload = _b64(json.dumps({"sub": login, "role": role, "nom": nom,
                               "exp": int(time.time()) + TOKEN_TTL_HOURS * 3600}).encode())
    sig = _b64(hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).digest())
    return f"{payload}.{sig}"


def read_token(token: str) -> dict:
    try:
        payload, sig = token.split(".")
        expected = _b64(hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(sig, expected):
            raise ValueError("signature")
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        if data["exp"] < time.time():
            raise ValueError("expiré")
        return data
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Session invalide ou expirée") from exc


def authenticate(login: str, password: str) -> dict | None:
    u = load_users().get(login)
    if u and _verify(password, u["hash"]):
        return {"login": login, "role": u["role"], "nom": u["nom"]}
    return None


def current_user(cred: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> dict:
    if cred is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentification requise")
    return read_token(cred.credentials)


def admin_user(user: dict = Depends(current_user)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Réservé aux administrateurs")
    return user

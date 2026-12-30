"""Génère dist/civitas-demo.html : une version autonome (un seul fichier) de
l'interface, alimentée par un instantané des VRAIES réponses de l'API.
Utile pour une démonstration sans serveur (soutenance, partage)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


def main() -> None:
    from fastapi.testclient import TestClient
    from app.cities import CITIES
    from app.config import ADMIN_PASSWORD, ADMIN_USER
    from app.main import app

    c = TestClient(app)
    tok = c.post("/api/auth/login", json={"login": ADMIN_USER, "password": ADMIN_PASSWORD}).json()["token"]
    H = {"Authorization": "Bearer " + tok}
    snap = {"/api/health": c.get("/api/health").json(),
            "/api/cities": c.get("/api/cities", headers=H).json(),
            "/api/models/report": c.get("/api/models/report", headers=H).json()}
    for cid, city in CITIES.items():
        snap[f"/api/cities/{cid}"] = c.get(f"/api/cities/{cid}", headers=H).json()
        for s in city["services"]:
            base = f"/api/cities/{cid}/services/{s['id']}"
            snap[base] = c.get(base, headers=H).json()
            for h in {"W": [4, 8, 12], "M": [3, 6, 12], "A": [1, 2, 3]}[s["freq"]]:
                snap[f"{base}?horizon={h}"] = c.get(f"{base}?horizon={h}", headers=H).json()

    fe = ROOT / "frontend"
    html = (fe / "index.html").read_text(encoding="utf-8")
    css = (fe / "css" / "civitas.css").read_text(encoding="utf-8")
    leaflet_css = (fe / "vendor" / "leaflet" / "leaflet.css").read_text(encoding="utf-8")
    js = "\n".join((fe / p).read_text(encoding="utf-8") for p in
                   ["vendor/echarts.min.js", "vendor/leaflet/leaflet.js", "js/api.js", "js/app.js"])
    data = "window.CIVITAS_DEMO=" + json.dumps(snap, ensure_ascii=False, separators=(",", ":")) + ";"

    head_end = html.index("</head>")
    head = html[:html.index('  <link rel="stylesheet" href="/static/vendor/fonts/inter.css">')]
    body = html[head_end:]
    body = body.replace('<script src="/static/js/api.js"></script>', "").replace('<script src="/static/js/app.js"></script>', "")
    js_safe = (data + "\n" + js).replace("</script", "<\\/script")
    out = head + f"<style>{leaflet_css}\n{css}</style>\n" + body.replace("</body>", f"<script>{js_safe}</script>\n</body>")
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    (dist / "civitas-demo.html").write_text(out, encoding="utf-8")
    print(f"dist/civitas-demo.html ({len(out) / 1e6:.1f} Mo, {len(snap)} réponses API)")


if __name__ == "__main__":
    main()

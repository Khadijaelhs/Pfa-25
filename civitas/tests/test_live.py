import urllib.parse

import pandas as pd

from app import live
from app.data import LIVE, clear_cache, load_series


def test_socrata_url():
    u = live.socrata_url("new-york", "agency='DSNY'")
    q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
    assert "date_trunc_ymd(created_date)" in q["$select"][0]
    assert "agency='DSNY'" in q["$where"][0]


def test_refresh_uses_daily_data(monkeypatch):
    days = pd.date_range("2025-01-06", "2026-12-27")
    rows = [{"d": d.strftime("%Y-%m-%dT00:00:00.000"), "n": "100"} for d in days]
    monkeypatch.setattr(live, "fetch_json", lambda url, timeout=120: rows)
    try:
        rep = live.refresh_city("chicago")
        assert rep["demandes"]["jours"] == len(days)
        s = load_series("chicago", "demandes")
        assert (s == 700).all()
    finally:
        (LIVE / "chicago__demandes.csv").unlink(missing_ok=True)
        clear_cache()

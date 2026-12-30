import datetime as dt

import pandas as pd

from app.cities import all_services
from app.data import holidays, load_series, weekly_from_buckets, daily_to_weekly


def test_holidays():
    assert dt.date(2026, 11, 26) in holidays("US", 2026)      # Thanksgiving
    assert dt.date(2026, 4, 6) in holidays("FR", 2026)        # lundi de Pâques
    assert dt.date(2026, 7, 30) in holidays("MA", 2026)       # fête du Trône


def test_weekly_buckets_preserve_total():
    df = pd.DataFrame({"y": [2025] * 52 + [2026] * 52, "w": list(range(1, 53)) * 2, "n": [700] * 104})
    s = weekly_from_buckets(df)
    assert (s.index.weekday == 0).all()
    assert abs(s.median() - 700) < 1


def test_daily_to_weekly_complete_weeks_only():
    d = pd.Series(1.0, index=pd.date_range("2026-01-01", "2026-01-31"))
    w = daily_to_weekly(d)
    assert (w == 7).all()
    assert w.index[0] == pd.Timestamp("2026-01-05")


def test_all_series_load_without_gaps():
    for city, svc in all_services():
        s = load_series(city, svc["id"])
        assert len(s) >= 4, (city, svc["id"])
        assert s.isna().sum() == 0
        assert (s >= 0).all()
        assert s.index.is_monotonic_increasing


def test_rennes_population_matches_source():
    from app.data import waste_table
    assert int(waste_table().loc[2024, "POPULATION"]) == 473973

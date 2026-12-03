"""Tests for local-date moon event grouping."""

from datetime import date, timedelta
from zoneinfo import ZoneInfo

from solarmoonpy.moon import moon_rise_set, moon_rise_set_local, next_moon_phase

LAT = 41.3851
LON = 2.1734
TZ = ZoneInfo("Europe/Madrid")


def test_known_cross_midnight_event_is_assigned_to_local_day():
    """A 00:40 local moonrise on Jan 10 must not be assigned to Jan 9."""
    direct_rise, _ = moon_rise_set(LAT, LON, date(2026, 1, 9))
    assert direct_rise is not None
    assert direct_rise.astimezone(TZ).date() == date(2026, 1, 10)

    local_rise, _ = moon_rise_set_local(LAT, LON, date(2026, 1, 10), TZ)
    assert local_rise is not None
    assert local_rise.astimezone(TZ).date() == date(2026, 1, 10)


def test_local_events_always_match_the_requested_date():
    """Returned events are never outside the requested local calendar day."""
    for offset in range(0, 60):
        local_date = date(2026, 1, 1) + timedelta(days=offset)
        rise, set_ = moon_rise_set_local(LAT, LON, local_date, TZ)
        if rise is not None:
            assert rise.astimezone(TZ).date() == local_date
        if set_ is not None:
            assert set_.astimezone(TZ).date() == local_date


def test_next_moon_phase_dates():
    """The next phase helper returns the expected local dates."""
    next_new = next_moon_phase(date(2026, 11, 28), 0.0)
    next_full = next_moon_phase(date(2026, 11, 28), 180.0)

    # New moon is 2026-12-09 00:53 UTC (01:53 in Madrid), not 2026-12-08.
    assert next_new.astimezone(TZ).date() == date(2026, 12, 9)
    assert next_full.astimezone(TZ).date() == date(2026, 12, 24)

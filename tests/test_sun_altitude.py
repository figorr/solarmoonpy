"""Tests for the solar altitude helpers used by the light bands."""

from datetime import date
from zoneinfo import ZoneInfo

import pytest

from solarmoonpy.location import Location, LocationInfo
from solarmoonpy.sun import sun_position, sun_times_at_altitude

LAT = 41.38197
LON = 1.93564
TZ = ZoneInfo("Europe/Madrid")
DAY = date(2026, 11, 28)


@pytest.fixture()
def events():
    location = Location(
        LocationInfo(
            name="Vallirana",
            region="Spain",
            timezone="Europe/Madrid",
            latitude=LAT,
            longitude=LON,
            elevation=0,
        )
    )
    return location.sun_events(date=DAY)


def _elevation(moment):
    return sun_position(
        LAT,
        LON,
        moment,
        elevation=0,
        timezone=moment.tzinfo,
        with_refraction=False,
    )["elevation"]


def test_light_bands_follow_the_expected_order(events):
    """The light bands of the day are ordered from dawn to dusk."""
    order = [
        "dawn_astronomical",
        "dawn_nautical",
        "dawn_civil",
        "blue_hour_morning_end",
        "sunrise",
        "golden_hour_morning_end",
        "noon",
        "golden_hour_evening_start",
        "sunset",
        "blue_hour_evening_start",
        "dusk_civil",
        "dusk_nautical",
        "dusk_astronomical",
    ]
    moments = [events[key] for key in order]

    assert all(moment is not None for moment in moments)
    assert moments == sorted(moments)
    assert all(moment.astimezone(TZ).date() == DAY for moment in moments)


def test_light_band_events_hit_their_solar_altitude(events):
    """Each boundary happens when the sun reaches its target altitude."""
    targets = {
        "blue_hour_morning_end": -4.0,
        "golden_hour_morning_end": 6.0,
        "golden_hour_evening_start": 6.0,
        "blue_hour_evening_start": -4.0,
    }

    for key, target in targets.items():
        assert _elevation(events[key]) == pytest.approx(target, abs=0.15)


def test_altitude_helper_handles_missing_events():
    """Polar days and nights return None instead of raising."""
    polar_winter = sun_times_at_altitude(78.22, 15.65, date(2026, 12, 21), 6.0, timezone=TZ)
    polar_summer = sun_times_at_altitude(78.22, 15.65, date(2026, 6, 21), -4.0, timezone=TZ)

    assert polar_winter == (None, None)
    assert polar_summer == (None, None)

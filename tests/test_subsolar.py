"""Tests for the subsolar point helper."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from solarmoonpy.sun import subsolar_point, sun_position

TZ = ZoneInfo("Europe/Madrid")


def test_subsolar_point_is_overhead():
    """The sun is at the zenith over the returned point."""
    moment = datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc)
    point = subsolar_point(moment)

    elevation = sun_position(
        point["latitude"],
        point["longitude"],
        moment,
        elevation=0,
        with_refraction=False,
    )["elevation"]

    assert elevation == pytest.approx(90.0, abs=0.1)


def test_subsolar_latitude_follows_the_season():
    """Declination matches the solstices and equinoxes."""
    june = subsolar_point(datetime(2026, 6, 21, 12, 0, tzinfo=timezone.utc))
    december = subsolar_point(datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc))
    equinox = subsolar_point(datetime(2026, 3, 20, 12, 0, tzinfo=timezone.utc))

    assert june["latitude"] == pytest.approx(23.44, abs=0.2)
    assert december["latitude"] == pytest.approx(-23.44, abs=0.2)
    assert equinox["latitude"] == pytest.approx(0.0, abs=0.4)


def test_subsolar_longitude_moves_with_utc_time():
    """One hour of rotation is 15 degrees of longitude."""
    noon = subsolar_point(datetime(2026, 3, 20, 12, 0, tzinfo=timezone.utc))
    later = subsolar_point(datetime(2026, 3, 20, 13, 0, tzinfo=timezone.utc))

    delta = (later["longitude"] - noon["longitude"] + 180.0) % 360.0 - 180.0
    assert delta == pytest.approx(-15.0, abs=0.2)


def test_subsolar_point_accepts_local_time():
    """Aware datetimes in another timezone are converted to UTC."""
    utc = subsolar_point(datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc))
    local = subsolar_point(datetime(2026, 11, 28, 13, 0, tzinfo=TZ))

    assert local["latitude"] == pytest.approx(utc["latitude"], abs=0.01)
    assert local["longitude"] == pytest.approx(utc["longitude"], abs=0.01)

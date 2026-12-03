"""Regression tests for the exact lunar phase search."""

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from solarmoonpy.moon import (
    find_last_phase_exact,
    get_lunation_duration,
    moon_phase,
    next_moon_phase,

)

UTC = timezone.utc
TZ = ZoneInfo("Europe/Madrid")
TOLERANCE = timedelta(minutes=3)


def assert_close(actual: datetime, expected: datetime) -> None:
    assert abs(actual - expected) <= TOLERANCE, f"{actual} != {expected}"


def test_last_first_quarter_never_returns_a_future_phase():
    # Reported: on 2026-12-08 this used to return 2026-12-17 instead of 2026-11-17.
    result = find_last_phase_exact(date(2026, 12, 8), 90.0)
    assert_close(result, datetime(2026, 11, 17, 11, 48, 29, tzinfo=UTC))
    assert result.date() == date(2026, 11, 17)


def test_last_new_moon_before_the_event_day():
    result = find_last_phase_exact(date(2026, 12, 8), 0.0)
    assert result.date() == date(2026, 11, 9)


def test_last_phase_includes_a_phase_later_that_day():
    # New moon 2026-12-09 00:52 UTC, so the 9th already belongs to the new lunation.
    result = find_last_phase_exact(date(2026, 12, 9), 0.0)
    assert result.astimezone(TZ).date() == date(2026, 12, 9)


def test_next_new_moon_is_exact_and_not_a_fixed_synodic_offset():
    # Reported: it used to return 2026-12-08 19:47 UTC instead of 2026-12-09 00:52.
    result = next_moon_phase(date(2026, 12, 3), 0.0)
    assert_close(result, datetime(2026, 12, 9, 0, 52, 32, tzinfo=UTC))
    assert result.astimezone(TZ).date() == date(2026, 12, 9)


def test_next_last_quarter_includes_the_event_later_that_day():
    # The last quarter is 2026-12-01 06:10 UTC, after 00:00, so it counts as next.
    same_day = next_moon_phase(date(2026, 12, 1), 270.0)
    assert_close(same_day, datetime(2026, 12, 1, 6, 9, 14, tzinfo=UTC))
    assert same_day.astimezone(TZ).date() == date(2026, 12, 1)

    result = next_moon_phase(date(2026, 12, 2), 270.0)
    assert_close(result, datetime(2026, 12, 30, 19, 0, 6, tzinfo=UTC))
    assert result.astimezone(TZ).date() == date(2026, 12, 30)


def test_next_moon_phase_is_strictly_in_the_future():
    moment = datetime(2026, 12, 9, 0, 54, tzinfo=UTC)
    result = next_moon_phase(moment, 0.0)
    assert result > moment
    assert result.astimezone(TZ).date() == date(2027, 1, 7)


def test_next_moon_phase_skips_the_event_itself():
    event = find_last_phase_exact(date(2026, 12, 9), 0.0)
    result = next_moon_phase(event + timedelta(milliseconds=200), 0.0)
    assert result.astimezone(TZ).date() == date(2027, 1, 7)


def test_next_moon_phase_accepts_dates_and_datetimes():
    from_date = next_moon_phase(date(2026, 12, 3), 0.0)
    from_aware = next_moon_phase(datetime(2026, 12, 3, tzinfo=UTC), 0.0)
    from_naive = next_moon_phase(datetime(2026, 12, 3), 0.0)
    assert_close(from_aware, from_date)
    assert_close(from_naive, from_date)


def test_lunation_duration_is_not_zero():
    duration = get_lunation_duration(date(2026, 12, 3))
    assert duration == "29d 17h 49m" or duration == "29d 17h 50m", duration


def test_moon_phase_age_is_continuous_at_the_end_of_the_cycle():
    # 2026-12-08 is ~29.5 days after the 2026-11-09 new moon; it used to report ~0.2.
    age = moon_phase(date(2026, 12, 8))
    assert 28.5 <= age <= 30.0


def test_phase_sequence_and_cycle_selection_over_two_years():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    end = datetime(2027, 1, 1, tzinfo=UTC)
    targets = [0.0, 90.0, 180.0, 270.0]
    moment = start
    previous = None
    events = 0
    while moment < end:
        event, target = min(
            (next_moon_phase(moment, item), item) for item in targets
        )
        if previous is not None:
            gap_days = (event - previous).total_seconds() / 86400
            assert 6.3 <= gap_days <= 8.7
        last = find_last_phase_exact(event.date(), target)
        assert last <= event + timedelta(seconds=2)
        previous = event
        events += 1
        moment = event + timedelta(seconds=1)
    assert events >= 95


def test_last_and_next_bracket_every_sampled_date():
    day = date(2025, 1, 1)
    while day < date(2025, 12, 25):
        day_start = datetime(day.year, day.month, day.day, tzinfo=UTC)
        day_end = day_start + timedelta(days=1)
        for target in (0.0, 90.0, 180.0, 270.0):
            last = find_last_phase_exact(day, target)
            following = next_moon_phase(day, target)
            assert last <= day_end
            assert following >= day_start
            # Both helpers may return the same event when it falls that day.
            assert timedelta(seconds=-5) <= following - last <= timedelta(days=31)
        day += timedelta(days=10)

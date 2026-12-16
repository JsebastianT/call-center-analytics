from datetime import date

import pytest

from callcenter import generate, load

DAY = date(2026, 12, 14)


@pytest.fixture
def engine():
    engine = load.get_engine("sqlite:///:memory:")
    load.init_db(engine)
    return engine


def test_load_day_inserts_all_calls(engine):
    calls = generate.generate_calls(DAY)

    assert load.load_day(engine, DAY, calls) == len(calls)
    assert load.count_day(engine, DAY) == len(calls)


def test_reloading_a_day_does_not_duplicate(engine):
    calls = generate.generate_calls(DAY)
    load.load_day(engine, DAY, calls)
    load.load_day(engine, DAY, calls)

    assert load.count_day(engine, DAY) == len(calls)


def test_reloading_one_day_keeps_other_days(engine):
    other = date(2026, 12, 13)
    load.load_day(engine, other, generate.generate_calls(other))
    load.load_day(engine, DAY, generate.generate_calls(DAY))
    load.load_day(engine, DAY, [])

    assert load.count_day(engine, DAY) == 0
    assert load.count_day(engine, other) > 0

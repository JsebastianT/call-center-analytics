from collections import Counter
from datetime import date

from callcenter import generate

MONDAY = date(2026, 12, 14)
SUNDAY = date(2026, 12, 13)


def test_same_day_is_reproducible():
    first = generate.generate_calls(MONDAY)
    second = generate.generate_calls(MONDAY)

    assert [c.call_id for c in first] == [c.call_id for c in second]


def test_different_days_differ():
    assert generate.generate_calls(MONDAY)[0].call_id != generate.generate_calls(SUNDAY)[0].call_id


def test_weekdays_are_busier_than_weekends():
    assert len(generate.generate_calls(MONDAY)) > len(generate.generate_calls(SUNDAY)) * 1.5


def test_values_are_valid():
    calls = generate.generate_calls(MONDAY)

    assert len({c.call_id for c in calls}) == len(calls)
    for call in calls:
        assert call.call_date == MONDAY
        assert call.started_at.date() == MONDAY
        assert call.intent in generate.INTENTS
        assert call.channel in generate.CHANNELS
        assert call.outcome in generate.OUTCOMES
        assert call.duration_seconds > 0
        assert -1 <= call.sentiment_score <= 1


def test_bot_resolves_simple_intents_more_often():
    calls = generate.generate_calls(MONDAY)

    def containment(intent: str) -> float:
        outcomes = Counter(c.outcome for c in calls if c.intent == intent)
        handled = outcomes["resolved_by_bot"] + outcomes["transferred_to_agent"]
        return outcomes["resolved_by_bot"] / handled

    assert containment("order_status") > containment("cancellation")

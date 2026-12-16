"""Generate realistic, reproducible call logs for an AI voicebot contact center.

The same date always produces the same calls (the random generator is seeded
with the date), so pipeline runs and backfills are deterministic and testable.
"""

from __future__ import annotations

import random
import uuid
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta

# intent: (share of traffic, probability the bot resolves it, mean handle time in seconds)
INTENTS: dict[str, tuple[float, float, int]] = {
    "billing_inquiry": (0.24, 0.78, 150),
    "payment": (0.18, 0.88, 110),
    "order_status": (0.16, 0.92, 80),
    "technical_support": (0.15, 0.46, 380),
    "plan_change": (0.11, 0.61, 260),
    "cancellation": (0.07, 0.22, 330),
    "agent_request": (0.09, 0.05, 60),
}

CHANNELS: dict[str, float] = {"phone": 0.72, "whatsapp": 0.28}

# Relative call volume for each hour of the day (0-23), shaped like a contact center.
HOURLY_WEIGHTS = [
    0.2, 0.1, 0.1, 0.1, 0.1, 0.3, 0.8, 1.6, 2.6, 3.4, 3.8, 3.6,
    3.0, 3.2, 3.5, 3.3, 2.9, 2.4, 1.9, 1.5, 1.1, 0.8, 0.5, 0.3,
]  # fmt: skip

WEEKDAY_FACTOR = [1.15, 1.05, 1.0, 1.0, 0.95, 0.6, 0.45]  # Monday ... Sunday
BASE_DAILY_CALLS = 1800
ABANDON_RATE = 0.06

OUTCOMES = ("resolved_by_bot", "transferred_to_agent", "abandoned")


@dataclass(frozen=True)
class Call:
    call_id: str
    call_date: date
    started_at: datetime
    duration_seconds: int
    intent: str
    channel: str
    outcome: str
    sentiment_score: float

    def as_dict(self) -> dict:
        return asdict(self)


def _rng_for(day: date) -> random.Random:
    return random.Random(day.toordinal())


def daily_volume(day: date, rng: random.Random) -> int:
    expected = BASE_DAILY_CALLS * WEEKDAY_FACTOR[day.weekday()]
    return max(0, int(rng.gauss(expected, expected * 0.08)))


def _pick(rng: random.Random, weights: dict[str, float]) -> str:
    return rng.choices(list(weights), weights=list(weights.values()), k=1)[0]


def _make_call(day: date, rng: random.Random) -> Call:
    hour = rng.choices(range(24), weights=HOURLY_WEIGHTS, k=1)[0]
    started_at = datetime.combine(day, datetime.min.time()) + timedelta(
        hours=hour, seconds=rng.randrange(3600)
    )
    intent = _pick(rng, {name: spec[0] for name, spec in INTENTS.items()})
    _, resolve_prob, mean_seconds = INTENTS[intent]

    if rng.random() < ABANDON_RATE:
        outcome = "abandoned"
        duration = int(rng.uniform(5, 45))
        sentiment = rng.uniform(-0.8, 0.1)
    elif rng.random() < resolve_prob:
        outcome = "resolved_by_bot"
        duration = max(20, int(rng.gauss(mean_seconds, mean_seconds * 0.3)))
        sentiment = rng.uniform(0.1, 0.95)
    else:
        outcome = "transferred_to_agent"
        duration = max(30, int(rng.gauss(mean_seconds * 1.8, mean_seconds * 0.4)))
        sentiment = rng.uniform(-0.7, 0.6)

    return Call(
        call_id=str(uuid.UUID(int=rng.getrandbits(128), version=4)),
        call_date=day,
        started_at=started_at,
        duration_seconds=duration,
        intent=intent,
        channel=_pick(rng, CHANNELS),
        outcome=outcome,
        sentiment_score=round(sentiment, 3),
    )


def generate_calls(day: date) -> list[Call]:
    """Return every call for one day, sorted by start time."""
    rng = _rng_for(day)
    calls = [_make_call(day, rng) for _ in range(daily_volume(day, rng))]
    return sorted(calls, key=lambda c: c.started_at)

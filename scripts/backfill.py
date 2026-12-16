"""Generate and load several days of calls without Airflow (local runs and CI).

Usage: python -m scripts.backfill --days 30 [--end 2026-12-15]
"""

from __future__ import annotations

import argparse
import logging
from datetime import date, timedelta

from callcenter import generate, load


def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill synthetic call data")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--end", type=date.fromisoformat, default=date.today() - timedelta(days=1))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    engine = load.get_engine()
    load.init_db(engine)
    total = 0
    for offset in range(args.days - 1, -1, -1):
        day = args.end - timedelta(days=offset)
        total += load.load_day(engine, day, generate.generate_calls(day))
    logging.info("Backfill finished: %d calls over %d days", total, args.days)


if __name__ == "__main__":
    main()

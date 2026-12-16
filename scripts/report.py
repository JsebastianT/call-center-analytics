"""Draw the KPI dashboard image from the dbt marts (light and dark versions).

Usage: python -m scripts.report --out docs/images
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from callcenter import load  # noqa: E402

THEMES = {
    "light": {"surface": "#ffffff", "text": "#1f2328", "muted": "#59636e",
              "grid": "#e6e8eb", "accent": "#257de0", "accent2": "#00b894"},
    "dark": {"surface": "#0d1117", "text": "#e6edf3", "muted": "#9198a1",
             "grid": "#21262d", "accent": "#338ced", "accent2": "#00a888"},
}  # fmt: skip


def _style(ax, t):
    ax.set_facecolor(t["surface"])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(t["grid"])
    ax.tick_params(colors=t["muted"], labelsize=8.5, length=0)
    ax.set_axisbelow(True)


def draw(daily: pd.DataFrame, intents: pd.DataFrame, path: Path, mode: str) -> None:
    t = THEMES[mode]
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(11, 4.2), dpi=150, gridspec_kw={"width_ratios": [1.35, 1]}
    )
    fig.patch.set_facecolor(t["surface"])

    _style(left, t)
    left.bar(daily["call_date"], daily["total_calls"], color=t["accent"], width=0.75)
    left.grid(axis="y", color=t["grid"], linewidth=0.8)
    left.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    left.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    left.set_title("Calls per day", loc="left", color=t["text"], fontsize=11, fontweight="bold")

    _style(right, t)
    ordered = intents.sort_values("containment_rate")
    labels = ordered["intent"].str.replace("_", " ").str.capitalize()
    right.barh(labels, ordered["containment_rate"] * 100, color=t["accent2"], height=0.6)
    right.grid(axis="x", color=t["grid"], linewidth=0.8)
    right.set_xlim(0, 100)
    right.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    right.tick_params(axis="y", colors=t["text"])
    for y, value in enumerate(ordered["containment_rate"] * 100):
        right.text(value + 1.5, y, f"{value:.0f}%", va="center", color=t["muted"], fontsize=8.5)
    right.set_title("Resolved by the bot, by intent", loc="left", color=t["text"],
                    fontsize=11, fontweight="bold")  # fmt: skip

    fig.tight_layout(w_pad=3)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=t["surface"], bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Draw the KPI dashboard image")
    parser.add_argument("--out", type=Path, default=Path("docs/images"))
    args = parser.parse_args()

    engine = load.get_engine()
    daily = pd.read_sql("select * from marts.mart_daily_kpis order by call_date", engine)
    intents = pd.read_sql("select * from marts.mart_intent_performance", engine)
    daily["call_date"] = pd.to_datetime(daily["call_date"])
    for mode in THEMES:
        draw(daily, intents, args.out / f"kpis-{mode}.png", mode)


if __name__ == "__main__":
    main()

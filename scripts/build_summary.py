"""Recompute the headline KPIs and README charts from the flight-level data.

Usage (from the repository root):
    python scripts/build_summary.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "airline_flights.parquet"
OUT = ROOT / "outputs"
FIGURES = OUT / "figures"

ON_TIME_LIMIT = 15  # minutes; an arrival delay below this counts as on time
BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e4e4e4"
CAUSES = {
    "DELAY_DUE_LATE_AIRCRAFT": "Late aircraft",
    "DELAY_DUE_CARRIER": "Carrier",
    "DELAY_DUE_NAS": "National Airspace System",
    "DELAY_DUE_WEATHER": "Weather",
    "DELAY_DUE_SECURITY": "Security",
}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"],
    "font.size": 11,
    "text.color": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
})


def completed_flights(df):
    """Flights that were neither cancelled nor diverted and have arrival data."""
    mask = (df.CANCELLED == 0) & (df.DIVERTED == 0) & df.ARR_DELAY.notna()
    out = df[mask].copy()
    out["on_time"] = out.ARR_DELAY < ON_TIME_LIMIT
    return out


def kpis(df, done):
    flown = df[df.CANCELLED == 0]
    departed = flown[flown.DEP_DELAY.notna()]
    variance = done.ELAPSED_TIME - done.CRS_ELAPSED_TIME
    route = df.ORIGIN_CITY + " > " + df.DEST_CITY
    disrupted = (df.CANCELLED == 1) | (df.DIVERTED == 1)
    rows = [
        ("Total flights", len(df), "flights"),
        ("Airlines", df.AIRLINE.nunique(), "airlines"),
        ("Origin airports", df.ORIGIN.nunique(), "airports"),
        ("Unique city-pair routes", route.nunique(), "routes"),
        ("On-time performance", done.on_time.mean() * 100, "%"),
        ("Severe delay rate (60+ min)", (done.ARR_DELAY >= 60).mean() * 100, "%"),
        ("Average arrival delay", done.ARR_DELAY.mean(), "min"),
        ("Average departure delay", done.DEP_DELAY.mean(), "min"),
        ("Cancellation rate", df.CANCELLED.mean() * 100, "%"),
        ("Diversion rate", df.DIVERTED.mean() * 100, "%"),
        ("Operational disruption rate", disrupted.mean() * 100, "%"),
        ("Early departure rate", (departed.DEP_DELAY < 0).mean() * 100, "%"),
        ("Late departure rate", (departed.DEP_DELAY > 0).mean() * 100, "%"),
        ("Average taxi-out time", flown.TAXI_OUT.mean(), "min"),
        ("Average taxi-in time", flown.TAXI_IN.mean(), "min"),
        ("Average duration variance (actual - scheduled)", variance.mean(), "min"),
    ]
    return pd.DataFrame(rows, columns=["metric", "value", "unit"])


def new_chart(title, subtitle, height=4.6):
    fig, ax = plt.subplots(figsize=(9, height), dpi=160)
    fig.text(0.02, 0.97, title, fontsize=15, fontweight="bold", va="top")
    fig.text(0.02, 0.97 - 0.36 / height, subtitle, fontsize=10.5, color=MUTED, va="top")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, name, height):
    fig.tight_layout(rect=(0.01, 0.01, 0.99, 1 - 0.72 / height))
    fig.savefig(FIGURES / name, facecolor="white")
    plt.close(fig)


def bar_chart(values, title, subtitle, name, height):
    values = values.sort_values()
    fig, ax = new_chart(title, subtitle, height)
    ax.barh(values.index, values, height=0.62, color=BLUE)
    for y, value in enumerate(values):
        ax.text(value + values.max() * 0.01, y, f"{value:.1f}%", va="center", fontsize=10)
    ax.set_xlim(0, values.max() * 1.12)
    ax.set_ylim(-0.6, len(values) - 0.4)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", labelcolor=INK)
    save(fig, name, height)


def line_chart(series, title, subtitle, name, fmt, notes, ylim, height=4.4):
    fig, ax = new_chart(title, subtitle, height)
    ax.plot(series.index, series, color=BLUE, lw=2, solid_capstyle="round")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.yaxis.set_major_formatter(fmt)
    ax.set_ylim(*ylim)
    for x, label, dy in notes:
        ax.plot(x, series[x], "o", ms=8, color=BLUE, mec="white", mew=2)
        ax.annotate(label, (x, series[x]), xytext=(0, dy), textcoords="offset points",
                    ha="center", va="center", fontsize=10)
    return fig, ax, height, name


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(DATA)
    done = completed_flights(df)

    summary = kpis(df, done)
    summary.round(2).to_csv(OUT / "kpi_summary.csv", index=False, lineterminator="\n")
    print(summary.round(2).to_string(index=False))

    airline = done.groupby("AIRLINE").on_time.mean() * 100
    airline.index = (airline.index.str.replace(r" d/b/a aha!$", "", regex=True)
                     .str.replace(r" (Inc\.|Co\.|LLC)$", "", regex=True))
    bar_chart(airline, "On-time performance ranges from 73% to 87% by airline",
              "Completed flights arriving less than 15 minutes late, Jan 2019 - Aug 2023; "
              f"all airlines: {done.on_time.mean() * 100:.1f}%",
              "on_time_by_airline.png", 6.8)

    causes = df[list(CAUSES)].sum().rename(CAUSES)
    bar_chart(causes / causes.sum() * 100,
              "Late aircraft and carrier issues drive most recorded delay",
              "Share of attributed delay minutes; flights without a recorded cause are excluded",
              "delay_causes.png", 3.4)

    monthly = done.groupby(done.FL_DATE.dt.to_period("M").dt.to_timestamp()).on_time.mean() * 100
    best, worst = monthly.idxmax(), monthly.idxmin()
    notes = [(best, f"{best:%b %Y}: {monthly[best]:.1f}%", 14),
             (worst, f"{worst:%b %Y}: {monthly[worst]:.1f}%", -14)]
    fig, _, height, name = line_chart(
        monthly, "Punctuality peaked in 2020, then fell back",
        "Monthly on-time performance, completed flights", "monthly_on_time.png",
        lambda v, _: f"{v:.0f}%", notes, (60, 100))
    save(fig, name, height)

    # Hours with very few scheduled departures give unstable averages.
    hour = (done.CRS_DEP_TIME // 100) % 24
    by_hour = done.groupby(hour).ARR_DELAY.agg(["mean", "size"])
    by_hour = by_hour[by_hour["size"] >= 1000].loc[5:, "mean"]
    peak = by_hour.idxmax()
    fig, ax, height, name = line_chart(
        by_hour, "Arrival delays build through the day",
        "Average arrival delay (minutes) by scheduled departure hour; negative means early",
        "delay_by_departure_hour.png", lambda v, _: f"{v:.0f}",
        [(peak, f"{by_hour[peak]:.1f} min", 14)], (by_hour.min() - 2, by_hour.max() + 3))
    ax.set_yticks(range(-4, 13, 4))
    ax.set_xticks(range(5, 24, 3), [f"{h:02d}:00" for h in range(5, 24, 3)])
    save(fig, name, height)


if __name__ == "__main__":
    main()

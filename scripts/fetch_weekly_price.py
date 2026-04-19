#!/usr/bin/env python3
"""Fetch weekly price + volume data for a ticker and a set of benchmarks.

Used by Workflow B (Weekly Stock News Summary). Output is a JSON blob the
agent can quickly parse into the report's Section 1 (price performance) and
Section 6 (sector / peers) tables.

Example:
    python3 fetch_weekly_price.py \
        --ticker NVDA \
        --start 2026-04-13 \
        --end 2026-04-17 \
        --benchmarks ^GSPC ^IXIC XLK SMH \
        --output tmp/weekly/NVDA/2026-W16/price.json

If --start/--end are omitted, the script defaults to the most recent
ISO week's Monday-Friday in US/Eastern.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

try:
    import yfinance as yf
except ImportError as exc:
    sys.stderr.write(
        "Missing dependency: yfinance. Install via `pip install yfinance`.\n"
    )
    raise SystemExit(1) from exc


ET = ZoneInfo("US/Eastern")


def previous_week_window(today: dt.date | None = None) -> tuple[dt.date, dt.date]:
    """Return (Monday, Friday) of the most recently completed ISO week."""
    today = today or dt.datetime.now(tz=ET).date()
    weekday = today.weekday()  # Monday == 0
    last_friday = today - dt.timedelta(days=weekday + 3) if weekday < 5 else today - dt.timedelta(days=weekday - 4)
    monday = last_friday - dt.timedelta(days=4)
    return monday, last_friday


def fetch_one(ticker: str, start: dt.date, end: dt.date) -> dict[str, Any]:
    """Pull weekly OHLCV plus a few derived metrics for a single symbol."""
    end_inclusive = end + dt.timedelta(days=1)
    bars = yf.download(
        ticker,
        start=start.isoformat(),
        end=end_inclusive.isoformat(),
        interval="1d",
        auto_adjust=False,
        progress=False,
    )

    if bars is None or bars.empty:
        return {
            "ticker": ticker,
            "error": "no data returned",
            "start": start.isoformat(),
            "end": end.isoformat(),
        }

    # yfinance can return MultiIndex columns when given a single ticker;
    # flatten so subsequent indexing is consistent.
    if hasattr(bars.columns, "nlevels") and bars.columns.nlevels > 1:
        bars.columns = bars.columns.get_level_values(0)

    week_open = float(bars["Open"].iloc[0])
    week_high = float(bars["High"].max())
    week_low = float(bars["Low"].min())
    week_close = float(bars["Close"].iloc[-1])
    week_change_pct = (week_close / week_open - 1.0) * 100.0
    week_volume = int(bars["Volume"].sum())
    avg_daily_volume = float(bars["Volume"].mean())

    daily = []
    for ts, row in bars.iterrows():
        daily.append(
            {
                "date": ts.date().isoformat(),
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": int(row["Volume"]),
            }
        )

    # 4-week reference volume (best-effort context) for "vs 4-wk avg" cell.
    ref_start = start - dt.timedelta(days=28)
    ref_bars = yf.download(
        ticker,
        start=ref_start.isoformat(),
        end=start.isoformat(),
        interval="1d",
        auto_adjust=False,
        progress=False,
    )
    if ref_bars is not None and not ref_bars.empty:
        if hasattr(ref_bars.columns, "nlevels") and ref_bars.columns.nlevels > 1:
            ref_bars.columns = ref_bars.columns.get_level_values(0)
        ref_avg_volume = float(ref_bars["Volume"].mean())
    else:
        ref_avg_volume = None

    return {
        "ticker": ticker,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "week_open": round(week_open, 4),
        "week_high": round(week_high, 4),
        "week_low": round(week_low, 4),
        "week_close": round(week_close, 4),
        "week_change_pct": round(week_change_pct, 4),
        "week_volume": week_volume,
        "avg_daily_volume": round(avg_daily_volume, 2),
        "prior_4w_avg_daily_volume": round(ref_avg_volume, 2) if ref_avg_volume else None,
        "volume_vs_4w_pct": (
            round((avg_daily_volume / ref_avg_volume - 1.0) * 100.0, 2)
            if ref_avg_volume
            else None
        ),
        "daily": daily,
        "source": f"https://finance.yahoo.com/quote/{ticker}/history",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ticker", required=True, help="Primary ticker (e.g. NVDA)")
    parser.add_argument("--start", help="Start date YYYY-MM-DD (inclusive). Default: last week's Monday.")
    parser.add_argument("--end", help="End date YYYY-MM-DD (inclusive). Default: last week's Friday.")
    parser.add_argument(
        "--benchmarks",
        nargs="*",
        default=["^GSPC", "^IXIC"],
        help="Benchmark tickers to fetch alongside (default: ^GSPC ^IXIC).",
    )
    parser.add_argument("--output", help="Write JSON to this path (default: stdout).")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.start and args.end:
        start = dt.date.fromisoformat(args.start)
        end = dt.date.fromisoformat(args.end)
    else:
        start, end = previous_week_window()

    if end < start:
        sys.stderr.write("--end must not be before --start\n")
        return 2

    payload: dict[str, Any] = {
        "generated_at": dt.datetime.now(tz=ET).isoformat(),
        "window": {"start": start.isoformat(), "end": end.isoformat(), "tz": "US/Eastern"},
        "primary": fetch_one(args.ticker, start, end),
        "benchmarks": [fetch_one(sym, start, end) for sym in args.benchmarks],
    }

    primary = payload["primary"]
    if "week_close" in primary:
        for bm in payload["benchmarks"]:
            if "week_change_pct" in bm:
                bm["excess_vs_primary_pct"] = round(
                    primary["week_change_pct"] - bm["week_change_pct"], 4
                )

    text = json.dumps(payload, indent=2, ensure_ascii=False)

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        sys.stderr.write(f"Wrote {out} ({os.path.getsize(out)} bytes)\n")
    else:
        sys.stdout.write(text + "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Reusable benchmark helpers for notebook analysis and future app logic."""

from __future__ import annotations

import numpy as np
import pandas as pd


def format_seconds_as_time(seconds: float | int | None) -> str | None:
    """Format seconds as MM:SS or HH:MM:SS for presentation."""
    if seconds is None or pd.isna(seconds):
        return None

    total_seconds = int(round(float(seconds)))
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)

    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def summarize_overall_performance(frame: pd.DataFrame) -> pd.Series:
    """Return a compact set of overall performance summary metrics."""
    return pd.Series(
        {
            "runner_count": int(len(frame)),
            "median_chip_time_sec": float(frame["chip_time_sec"].median()),
            "median_pace_sec_per_km": float(frame["pace_sec_per_km"].median()),
            "best_chip_time_sec": float(frame["chip_time_sec"].min()),
            "slowest_chip_time_sec": float(frame["chip_time_sec"].max()),
        }
    )


def percentile_benchmarks(
    frame: pd.DataFrame,
    top_percentiles: tuple[int, ...] = (1, 5, 10, 25, 50),
) -> pd.DataFrame:
    """Return finish-time and pace benchmarks needed to reach top percentile cutoffs."""
    records: list[dict[str, float | int | str | None]] = []
    chip_times = frame["chip_time_sec"].dropna().sort_values()
    paces = frame["pace_sec_per_km"].dropna().sort_values()

    for pct in top_percentiles:
        quantile = pct / 100.0
        chip_time = float(chip_times.quantile(quantile))
        pace = float(paces.quantile(quantile))
        records.append(
            {
                "top_percentile": pct,
                "chip_time_sec": chip_time,
                "chip_time_label": format_seconds_as_time(chip_time),
                "pace_sec_per_km": pace,
                "pace_label": format_seconds_as_time(pace),
            }
        )

    return pd.DataFrame.from_records(records)


def rank_benchmarks(
    frame: pd.DataFrame,
    ranks: tuple[int, ...] = (100, 500, 1000),
) -> pd.DataFrame:
    """Return chip-time and pace benchmarks at selected finish places."""
    ranked = frame.sort_values("final_place").reset_index(drop=True)
    max_place = int(ranked["final_place"].max())
    records: list[dict[str, float | int | str | None]] = []

    for rank in ranks:
        if rank > max_place:
            continue

        row = ranked.loc[ranked["final_place"].eq(rank)].head(1)
        if row.empty:
            row = ranked.loc[ranked["final_place"].ge(rank)].head(1)
        if row.empty:
            continue

        result = row.iloc[0]
        records.append(
            {
                "target_rank": rank,
                "actual_final_place": int(result["final_place"]),
                "chip_time_sec": float(result["chip_time_sec"]),
                "chip_time_label": format_seconds_as_time(result["chip_time_sec"]),
                "pace_sec_per_km": float(result["pace_sec_per_km"]),
                "pace_label": format_seconds_as_time(result["pace_sec_per_km"]),
            }
        )

    return pd.DataFrame.from_records(records)


def estimate_overall_percentile(frame: pd.DataFrame, chip_time_sec: float) -> float:
    """Estimate a runner's overall percentile from chip time."""
    valid = frame["chip_time_sec"].dropna()
    if valid.empty:
        return float("nan")

    faster_or_equal = float((valid <= chip_time_sec).mean())
    return float(1.0 - faster_or_equal)


def estimate_overall_rank(frame: pd.DataFrame, chip_time_sec: float) -> dict[str, float | int]:
    """Estimate overall rank for a hypothetical runner time."""
    valid = frame["chip_time_sec"].dropna().sort_values()
    total = int(len(valid))
    if total == 0:
        return {"estimated_rank": np.nan, "field_size": 0}

    faster_count = int((valid < chip_time_sec).sum())
    return {"estimated_rank": faster_count + 1, "field_size": total}


def estimate_group_rank(
    frame: pd.DataFrame,
    chip_time_sec: float,
    *,
    gender: str | None = None,
    age_group: str | None = None,
) -> dict[str, float | int]:
    """Estimate group rank for a hypothetical runner time."""
    subset = frame.copy()
    if gender is not None:
        subset = subset.loc[subset["gender"] == gender]
    if age_group is not None:
        subset = subset.loc[subset["age_group"] == age_group]

    valid = subset["chip_time_sec"].dropna().sort_values()
    total = int(len(valid))
    if total == 0:
        return {"estimated_rank": np.nan, "group_total": 0}

    faster_count = int((valid < chip_time_sec).sum())
    return {"estimated_rank": faster_count + 1, "group_total": total}


def benchmark_lookup(
    frame: pd.DataFrame,
    chip_time_sec: float,
    *,
    gender: str | None = None,
    age_group: str | None = None,
) -> dict[str, object]:
    """Return a compact runner-facing benchmark lookup for a hypothetical finish time."""
    overall_rank = estimate_overall_rank(frame, chip_time_sec)
    overall_percentile = estimate_overall_percentile(frame, chip_time_sec)
    sex_rank = estimate_group_rank(frame, chip_time_sec, gender=gender)
    category_rank = estimate_group_rank(
        frame,
        chip_time_sec,
        gender=gender,
        age_group=age_group,
    )

    return {
        "chip_time_sec": chip_time_sec,
        "chip_time_label": format_seconds_as_time(chip_time_sec),
        "overall_percentile": overall_percentile,
        "overall_rank": overall_rank["estimated_rank"],
        "field_size": overall_rank["field_size"],
        "sex_rank": sex_rank["estimated_rank"],
        "sex_total": sex_rank["group_total"],
        "category_rank": category_rank["estimated_rank"],
        "category_total": category_rank["group_total"],
        "gender": gender,
        "age_group": age_group,
    }


def assign_performance_tiers(frame: pd.DataFrame) -> pd.DataFrame:
    """Label runners into simple performance tiers based on final place percentile."""
    derived = frame.copy()
    percentile_rank = derived["final_place"].rank(method="first", pct=True)
    conditions = [
        percentile_rank <= 0.05,
        percentile_rank <= 0.20,
    ]
    labels = ["Elite", "Competitive"]
    derived["performance_tier"] = np.select(
        conditions,
        labels,
        default="Recreational",
    )
    return derived

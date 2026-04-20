"""Data-loading helpers for the Vancouver Sun Run text export."""

from __future__ import annotations

from pathlib import Path
import re

import numpy as np
import pandas as pd


DATA_START_ROW = 10
RESULT_COLUMNS = [
    "final_place",
    "gun_time",
    "chip_time",
    "pace",
    "bib_no",
    "participant_name",
    "city",
    "prov_ctry",
    "place_in_sex",
    "place_in_category",
]

SEX_PATTERN = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*$")
CATEGORY_PATTERN = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s+([A-Z])(\d{2}-\d{2})\s*$")
ROW_PATTERN = re.compile(
    r"^\s*"
    r"(?P<final_place>\d+)\s+"
    r"(?P<gun_time>\d+:\d{2}(?::\d{2})?)\s+"
    r"(?P<chip_time>\d+:\d{2}(?::\d{2})?)\s+"
    r"(?P<pace>\d+:\d{2})\s+"
    r"(?P<bib_no>\d+)\s+"
    r"(?P<participant_name>.*?)\s{2,}"
    r"(?P<city>.*?)\s{2,}"
    r"(?P<prov_ctry>[A-Z]{2,3}(?:\s+[A-Z]{3})?)\s+"
    r"(?P<place_in_sex>\d+/\d+)\s+"
    r"(?P<place_in_category>\d+/\d+\s+[A-Z]\d{2}-\d{2})\s*$"
)


def _normalize_text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().replace({"": pd.NA})


def parse_duration_to_seconds(value: object) -> float:
    """Convert MM:SS or HH:MM:SS strings to seconds."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan

    text = str(value).strip()
    if not text:
        return np.nan

    parts = text.split(":")
    if len(parts) == 2:
        minutes, seconds = parts
        return int(minutes) * 60 + int(seconds)
    if len(parts) == 3:
        hours, minutes, seconds = parts
        return int(hours) * 3600 + int(minutes) * 60 + int(seconds)

    raise ValueError(f"Unsupported duration format: {value!r}")


def parse_sex_placement(value: object) -> tuple[float, float]:
    if value is None or pd.isna(value):
        return (np.nan, np.nan)

    match = SEX_PATTERN.match(str(value))
    if not match:
        return (np.nan, np.nan)

    return (float(match.group(1)), float(match.group(2)))


def parse_category_placement(
    value: object,
) -> tuple[float, float, object, object, object]:
    if value is None or pd.isna(value):
        return (np.nan, np.nan, pd.NA, pd.NA, pd.NA)

    match = CATEGORY_PATTERN.match(str(value))
    if not match:
        return (np.nan, np.nan, pd.NA, pd.NA, pd.NA)

    label = f"{match.group(3)}{match.group(4)}"
    gender = match.group(3)
    age_group = match.group(4)
    return (
        float(match.group(1)),
        float(match.group(2)),
        label,
        gender,
        age_group,
    )


def load_results(path: str | Path) -> pd.DataFrame:
    """Load the Sun Run results text file into a dataframe."""
    records: list[dict[str, object]] = []
    with Path(path).open("r", encoding="utf-8", errors="replace", newline="") as handle:
        for line_number, raw_line in enumerate(handle):
            if line_number < DATA_START_ROW:
                continue

            match = ROW_PATTERN.match(raw_line.rstrip("\r\n"))
            if not match:
                continue

            records.append(match.groupdict())

    frame = pd.DataFrame.from_records(records, columns=RESULT_COLUMNS)

    text_columns = [
        "gun_time",
        "chip_time",
        "pace",
        "bib_no",
        "participant_name",
        "city",
        "prov_ctry",
        "place_in_sex",
        "place_in_category",
    ]
    for column in text_columns:
        frame[column] = _normalize_text(frame[column])

    frame["final_place"] = pd.to_numeric(frame["final_place"], errors="coerce")
    frame["bib_no"] = pd.to_numeric(frame["bib_no"], errors="coerce").astype("Int64")
    frame["km"] = 10
    return frame.reset_index(drop=True)


def add_derived_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Add analysis-friendly columns used by the notebook and later Streamlit app."""
    derived = frame.copy()

    derived["chip_time_sec"] = pd.to_numeric(
        derived["chip_time"].map(parse_duration_to_seconds),
        errors="coerce",
    )
    derived["chip_time_min"] = derived["chip_time_sec"] / 60.0
    derived["pace_sec_per_km"] = pd.to_numeric(
        derived["pace"].map(parse_duration_to_seconds),
        errors="coerce",
    )

    sex_parsed = derived["place_in_sex"].map(parse_sex_placement)
    derived[["sex_rank", "sex_total"]] = pd.DataFrame(
        sex_parsed.tolist(),
        index=derived.index,
    )

    category_parsed = derived["place_in_category"].map(parse_category_placement)
    derived[
        [
            "category_rank",
            "category_total",
            "category_label",
            "gender",
            "age_group",
        ]
    ] = pd.DataFrame(category_parsed.tolist(), index=derived.index)

    derived["sex_rank_pct"] = derived["sex_rank"] / derived["sex_total"]
    derived["category_rank_pct"] = derived["category_rank"] / derived["category_total"]
    max_final_place = derived["final_place"].max()
    derived["performance_percentile"] = (
        1.0 - (derived["final_place"] - 1) / max_final_place
    )

    numeric_columns = [
        "chip_time_sec",
        "chip_time_min",
        "pace_sec_per_km",
        "sex_rank",
        "sex_total",
        "category_rank",
        "category_total",
        "sex_rank_pct",
        "category_rank_pct",
        "performance_percentile",
    ]
    for column in numeric_columns:
        derived[column] = pd.to_numeric(derived[column], errors="coerce")

    return derived

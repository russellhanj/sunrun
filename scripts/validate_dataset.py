"""Quick validation checks for the SunRun2026 text dataset."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sunrun.data import add_derived_columns, load_results


def main() -> None:
    dataset_path = ROOT / "SunRun2026.TXT"
    frame = add_derived_columns(load_results(dataset_path))

    expected_columns = {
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
        "km",
        "chip_time_sec",
        "chip_time_min",
        "pace_sec_per_km",
        "sex_rank",
        "sex_total",
        "sex_rank_pct",
        "category_rank",
        "category_total",
        "category_rank_pct",
        "category_label",
        "gender",
        "age_group",
        "performance_percentile",
    }

    missing_columns = sorted(expected_columns - set(frame.columns))
    assert not missing_columns, f"Missing columns: {missing_columns}"
    assert frame["km"].eq(10).all(), "KM should be fixed at 10"
    assert frame["chip_time_sec"].notna().all(), "Chip Time parsing failed on some rows"
    assert frame["pace_sec_per_km"].notna().all(), "Pace parsing failed on some rows"
    assert frame["sex_rank"].notna().all(), "Place in Sex parsing failed on some rows"
    assert frame["category_rank"].notna().all(), "Place in Category parsing failed on some rows"
    assert frame["performance_percentile"].between(0, 1).all(), (
        "Performance percentile should be between 0 and 1"
    )

    print("Dataset validation passed.")
    print(f"Rows: {len(frame):,}")
    print(f"Columns: {len(frame.columns)}")
    print(
        "Sample fields:",
        frame.loc[0, ["participant_name", "chip_time", "gender", "age_group"]].to_dict(),
    )


if __name__ == "__main__":
    main()

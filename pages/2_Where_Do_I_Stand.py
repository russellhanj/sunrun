from pathlib import Path
import sys

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from app_utils import age_group_options, format_percent, load_app_frame, render_note, render_page_header
from sunrun import benchmark_lookup, percentile_benchmarks


st.set_page_config(page_title="Where Do I Stand?", layout="wide")

render_page_header(
    "Where Do I Stand?",
    "Enter a finish time and comparison group to see how that result would likely land in the full field and within a specific demographic category.",
)

frame = load_app_frame()

controls = st.columns(3)
minutes = controls[0].number_input("Finish Minutes", min_value=20, max_value=180, value=45, step=1)
seconds = controls[1].number_input("Finish Seconds", min_value=0, max_value=59, value=0, step=1)
gender_options = sorted(frame["gender"].dropna().unique().tolist())
gender = controls[2].segmented_control(
    "Gender",
    options=gender_options,
    default=gender_options[0] if gender_options else None,
)

available_age_groups = age_group_options(frame, gender)
age_group = st.selectbox(
    "Age Group",
    options=available_age_groups,
)

chip_time_sec = int(minutes) * 60 + int(seconds)
lookup = benchmark_lookup(frame, chip_time_sec, gender=gender, age_group=age_group)
benchmarks = percentile_benchmarks(frame)

render_note(
    "Enter your finish time to see how it compares with the rest of the field, including your likely overall standing and where you would place within your gender and age group."
)

top_metrics = st.columns(2)
top_metrics[0].metric("Finish Time", lookup["chip_time_label"])
top_metrics[1].metric(
    "Faster Than",
    format_percent(lookup["overall_percentile"]),
    help="This means the share of runners you were faster than overall. For example, 95.5% means you finished ahead of about 95.5% of the field.",
)

bottom_metrics = st.columns(2)
bottom_metrics[0].metric(
    "Overall Rank",
    f"{int(lookup['overall_rank']):,} / {int(lookup['field_size']):,}",
)
bottom_metrics[1].metric(
    "Category Rank",
    f"{int(lookup['category_rank']):,} / {int(lookup['category_total']):,}",
)

detail_cols = st.columns(2)

with detail_cols[0]:
    st.subheader("Your Result Snapshot")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "metric": "Gender Rank",
                    "value": f"{int(lookup['sex_rank']):,} / {int(lookup['sex_total']):,}",
                },
                {
                    "metric": "Category Rank",
                    "value": f"{int(lookup['category_rank']):,} / {int(lookup['category_total']):,}",
                },
                {
                    "metric": "Comparison Group",
                    "value": f"{lookup['gender']} {lookup['age_group']}",
                },
            ]
        ),
        width="stretch",
        hide_index=True,
    )

with detail_cols[1]:
    st.subheader("Field Benchmarks")
    st.dataframe(
        benchmarks[["top_percentile", "chip_time_label", "pace_label"]],
        width="stretch",
        hide_index=True,
    )

nearest_benchmark = benchmarks.loc[benchmarks["chip_time_sec"].sub(chip_time_sec).abs().idxmin()]
st.success(
    f"A {lookup['chip_time_label']} result sits closest to the app's top {int(nearest_benchmark['top_percentile'])}% benchmark, "
    f"which is about {nearest_benchmark['chip_time_label']}."
)

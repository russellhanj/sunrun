from pathlib import Path
import sys

import matplotlib.pyplot as plt
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app_utils import format_seconds_as_time, load_app_frame, render_note, render_page_header


st.set_page_config(page_title="Demographic Insights", layout="wide")

render_page_header(
    "Demographic Insights",
    "See how pace and chip time shift across age groups within each gender. This view helps explain why the same finish time can feel very different depending on the comparison group.",
)

frame = load_app_frame()
gender_options = sorted(frame["gender"].dropna().unique().tolist())
selected_gender = st.segmented_control(
    "Gender View",
    options=gender_options,
    default=gender_options[0] if gender_options else None,
)

summary = (
    frame.groupby(["gender", "age_group"], dropna=True)
    .agg(
        runners=("participant_name", "size"),
        median_chip_time_sec=("chip_time_sec", "median"),
        median_pace_sec_per_km=("pace_sec_per_km", "median"),
    )
    .reset_index()
    .sort_values(["gender", "median_pace_sec_per_km"])
)
summary["median_chip_time"] = summary["median_chip_time_sec"].map(format_seconds_as_time)
summary["median_pace"] = summary["median_pace_sec_per_km"].map(format_seconds_as_time)

if selected_gender:
    summary = summary.loc[summary["gender"] == selected_gender].copy()
summary = summary.sort_values("median_pace_sec_per_km").reset_index(drop=True)

if not summary.empty:
    top_row = summary.iloc[0]
    metric_cols = st.columns(3)
    metric_cols[0].metric("Selected Gender", selected_gender)
    metric_cols[1].metric("Fastest Median Group", top_row["age_group"])
    metric_cols[2].metric("Best Median Pace", top_row["median_pace"])

render_note(
    "A finish time can feel very different depending on who you compare it with. This view helps you see which age groups are quickest within the selected gender."
)

table_col, chart_col = st.columns((1.2, 1))

with table_col:
    st.subheader(f"Median Pace By Group: {selected_gender}")
    st.dataframe(
        summary[["gender", "age_group", "runners", "median_chip_time", "median_pace"]],
        width="stretch",
        hide_index=True,
    )

with chart_col:
    st.subheader(f"Fastest {selected_gender} Groups")
    top_groups = summary.head(12).copy()
    labels = top_groups["gender"] + " " + top_groups["age_group"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(labels, top_groups["median_pace_sec_per_km"] / 60, color="#2f7f72")
    ax.set_facecolor("#fffaf3")
    ax.set_xlabel("Median Pace (minutes per km)")
    ax.set_title("Fastest Median Age Groups")
    ax.spines[["top", "right"]].set_visible(False)
    ax.invert_yaxis()
    st.pyplot(fig)

st.success(
    "The same time can land very differently across age groups, so it helps to compare yourself against the right group instead of only looking at the full field."
)

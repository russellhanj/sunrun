from pathlib import Path
import sys

import matplotlib.pyplot as plt
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app_utils import (
    format_seconds_as_time,
    load_app_frame,
    load_overview_tables,
    render_page_header,
)


st.set_page_config(page_title="Overview", layout="wide")

render_page_header(
    "Overview",
    "A quick read on the size, speed, and benchmark structure of the Vancouver Sun Run field. This page is the fastest way to understand what counts as median, competitive, and front-of-pack performance.",
)

frame = load_app_frame()
summary, percentile_table, rank_table = load_overview_tables()

metric_cols = st.columns(4)
metric_cols[0].metric("Runners", f"{int(summary['runner_count']):,}")
metric_cols[1].metric("Median Chip Time", format_seconds_as_time(summary["median_chip_time_sec"]))
metric_cols[2].metric("Median Pace / km", format_seconds_as_time(summary["median_pace_sec_per_km"]))
metric_cols[3].metric("Winning Chip Time", format_seconds_as_time(summary["best_chip_time_sec"]))

chart_col, table_col = st.columns((1.2, 1))

with chart_col:
    st.subheader("Chip Time Distribution")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(frame["chip_time_min"], bins=40, color="#c84c22", edgecolor="#fff8f0")
    ax.set_facecolor("#fffaf3")
    ax.set_xlabel("Chip Time (minutes)")
    ax.set_ylabel("Runners")
    ax.set_title("How Finish Times Spread Across The Field")
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig)

with table_col:
    st.subheader("Percentile Benchmarks")
    st.dataframe(
        percentile_table[["top_percentile", "chip_time_label", "pace_label"]],
        width="stretch",
        hide_index=True,
    )

st.subheader("Top-Rank Benchmarks")
st.dataframe(
    rank_table[["target_rank", "chip_time_label", "pace_label"]],
    width="stretch",
    hide_index=True,
)

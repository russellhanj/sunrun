from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app_utils import (
    format_seconds_as_time,
    load_classifier_results,
    load_cluster_results,
    render_note,
    render_page_header,
)


st.set_page_config(page_title="ML Insights", layout="wide")

render_page_header(
    "ML Insights",
    "This page tests two different ML ideas: whether simple runner profile details can predict performance tier, and whether the field naturally breaks into clear runner groups.",
)

log_result = load_classifier_results("logistic_regression")
rf_result = load_classifier_results("random_forest")
performance_cluster_result = load_cluster_results("performance")
demographic_cluster_result = load_cluster_results("performance_plus_demographics")

log_report = pd.DataFrame(log_result["classification_report"]).transpose()
rf_report = pd.DataFrame(rf_result["classification_report"]).transpose()

metric_cols = st.columns(3)
metric_cols[0].metric("Logistic Accuracy", f"{float(log_report.loc['accuracy', 'precision']) * 100:.1f}%")
metric_cols[1].metric("Random Forest Accuracy", f"{float(rf_report.loc['accuracy', 'precision']) * 100:.1f}%")
metric_cols[2].metric("Clusters Per View", f"{len(performance_cluster_result['cluster_summary'])}")

render_note(
    "The clearest takeaway on this page is not prediction. The classifiers mostly collapse into the majority recreational group, while the clustering views do a much better job of turning the field into understandable runner segments."
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Logistic Regression Report")
    st.dataframe(
        log_report.round(3),
        width="stretch",
    )

with col2:
    st.subheader("Random Forest Report")
    st.dataframe(
        rf_report.round(3),
        width="stretch",
    )

st.subheader("Performance-Only Clusters")
performance_cluster_summary = performance_cluster_result["cluster_summary"].copy()
performance_cluster_summary["median_chip_time"] = performance_cluster_summary["median_chip_time_sec"].map(format_seconds_as_time)
performance_cluster_summary["median_pace"] = performance_cluster_summary["median_pace_sec_per_km"].map(format_seconds_as_time)
st.dataframe(
    performance_cluster_summary[["cluster", "runners", "median_chip_time", "median_pace", "median_percentile"]],
    width="stretch",
    hide_index=True,
)

st.caption(
    "This version clusters runners only by finish performance. It gives the cleanest fast, mid-pack, and slower grouping without mixing in demographic information."
)

performance_plot_df = performance_cluster_result["assigned_frame"]
fig, ax = plt.subplots(figsize=(8, 5))
scatter = ax.scatter(
    performance_plot_df["chip_time_sec"] / 60,
    performance_plot_df["performance_percentile"] * 100,
    c=performance_plot_df["cluster"],
    cmap="viridis",
    alpha=0.35,
    s=12,
)
ax.set_title("Performance-Only Clusters")
ax.set_xlabel("Chip Time (minutes)")
ax.set_ylabel("Performance Percentile")
ax.spines[["top", "right"]].set_visible(False)
fig.colorbar(scatter, ax=ax, label="Cluster")
st.pyplot(fig)

st.subheader("Performance + Demographic Clusters")
demographic_cluster_summary = demographic_cluster_result["cluster_summary"].copy()
demographic_cluster_summary["median_chip_time"] = demographic_cluster_summary["median_chip_time_sec"].map(format_seconds_as_time)
demographic_cluster_summary["median_pace"] = demographic_cluster_summary["median_pace_sec_per_km"].map(format_seconds_as_time)
st.dataframe(
    demographic_cluster_summary[
        [
            "cluster",
            "runners",
            "median_chip_time",
            "median_pace",
            "median_percentile",
            "top_gender",
            "top_age_group",
        ]
    ],
    width="stretch",
    hide_index=True,
)

st.caption(
    "This second version adds `gender` and `age_group`, so the same broad performance groups remain visible while their dominant demographic shape becomes easier to see."
)

demographic_plot_df = demographic_cluster_result["assigned_frame"]
fig, ax = plt.subplots(figsize=(8, 5))
scatter = ax.scatter(
    demographic_plot_df["chip_time_sec"] / 60,
    demographic_plot_df["performance_percentile"] * 100,
    c=demographic_plot_df["cluster"],
    cmap="plasma",
    alpha=0.35,
    s=12,
)
ax.set_title("Performance + Demographic Clusters")
ax.set_xlabel("Chip Time (minutes)")
ax.set_ylabel("Performance Percentile")
ax.spines[["top", "right"]].set_visible(False)
fig.colorbar(scatter, ax=ax, label="Cluster")
st.pyplot(fig)

st.warning(
    "Overall takeaway: simple profile features do not predict `Elite` and `Competitive` runners well, but clustering does reveal useful field structure. The performance-only view is best for pure speed groupings, while the second view shows how demographic patterns sit inside those same clusters."
)

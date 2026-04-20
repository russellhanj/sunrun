from __future__ import annotations

import os
from pathlib import Path
import sys

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".streamlit" / "mpl-cache"))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sunrun import (  # noqa: E402
    add_derived_columns,
    assign_performance_tiers,
    fit_runner_clusters,
    format_seconds_as_time,
    load_results,
    percentile_benchmarks,
    rank_benchmarks,
    summarize_overall_performance,
    train_performance_classifier,
)


APP_CSS = """
<style>
    .stApp {
        background:
            radial-gradient(circle at top right, rgba(200, 76, 34, 0.14), transparent 26%),
            radial-gradient(circle at top left, rgba(46, 123, 107, 0.10), transparent 22%),
            linear-gradient(180deg, #fbf6ee 0%, #f5eee3 100%);
    }
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2.2rem;
        max-width: 1180px;
    }
    h1, h2, h3 {
        font-family: "Avenir Next", "Trebuchet MS", sans-serif;
        letter-spacing: -0.02em;
    }
    p, li, label, [data-testid="stMetricLabel"], [data-testid="stMarkdownContainer"] {
        font-family: "Avenir Next", "Trebuchet MS", sans-serif;
    }
    .sr-hero {
        padding: 1.35rem 1.5rem 1.15rem 1.5rem;
        border: 1px solid rgba(93, 68, 47, 0.10);
        border-radius: 24px;
        background: linear-gradient(135deg, rgba(255, 248, 238, 0.94), rgba(255, 242, 226, 0.98));
        box-shadow: 0 18px 50px rgba(62, 44, 28, 0.08);
        margin-bottom: 1rem;
    }
    .sr-kicker {
        display: inline-block;
        margin-bottom: 0.55rem;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #9a4524;
    }
    .sr-title {
        margin: 0;
        font-size: 2.55rem;
        line-height: 1.0;
        color: #201714;
    }
    .sr-subtitle {
        margin: 0.85rem 0 0 0;
        max-width: 760px;
        font-size: 1.02rem;
        line-height: 1.55;
        color: #56473f;
    }
    .sr-note {
        padding: 0.95rem 1rem;
        border-left: 4px solid #c84c22;
        background: rgba(255, 249, 242, 0.88);
        border-radius: 14px;
        color: #56473f;
        margin: 0.6rem 0 1rem 0;
    }
    div[data-testid="stMetric"] {
        background: rgba(255, 251, 245, 0.82);
        border: 1px solid rgba(93, 68, 47, 0.09);
        border-radius: 20px;
        padding: 0.9rem 1rem;
        box-shadow: 0 10px 30px rgba(62, 44, 28, 0.04);
    }
    div[data-testid="stMetric"] label {
        color: #7a6456;
        font-size: 0.82rem;
        letter-spacing: 0.03em;
    }
    div[data-testid="stMetricValue"] {
        color: #1f1a17;
        font-size: clamp(1.4rem, 2.3vw, 2.15rem);
        line-height: 1.08;
        white-space: normal;
        overflow-wrap: anywhere;
    }
    div[data-testid="stMetricLabel"] {
        white-space: normal;
    }
    div[data-testid="stDataFrame"] {
        border-radius: 18px;
        overflow: hidden;
        border: none;
        box-shadow: 0 0 0 1px rgba(93, 68, 47, 0.08);
        background: rgba(255, 251, 245, 0.92);
    }
    div[data-testid="stDataFrame"] [data-testid="stDataFrameResizable"] {
        border: none !important;
    }
    div[data-testid="stDataFrame"] [data-testid="stDataFrameGlideDataEditor"] {
        border: none !important;
        box-shadow: none !important;
    }
    div[data-testid="stDataFrame"] [role="grid"] {
        border: none !important;
    }
    .sr-card {
        padding: 1.05rem 1.15rem;
        border-radius: 20px;
        background: rgba(255, 251, 245, 0.82);
        border: 1px solid rgba(93, 68, 47, 0.09);
        box-shadow: 0 10px 30px rgba(62, 44, 28, 0.04);
        min-height: 170px;
    }
    .sr-card h3 {
        margin-top: 0;
        margin-bottom: 0.5rem;
        font-size: 1.1rem;
    }
    .sr-card p {
        margin-bottom: 0.55rem;
        color: #56473f;
        line-height: 1.5;
    }
</style>
"""


@st.cache_data(show_spinner=False)
def load_app_frame() -> pd.DataFrame:
    raw = load_results(PROJECT_ROOT / "SunRun2026.TXT")
    return assign_performance_tiers(add_derived_columns(raw))


@st.cache_data(show_spinner=False)
def load_overview_tables() -> tuple[pd.Series, pd.DataFrame, pd.DataFrame]:
    frame = load_app_frame()
    return (
        summarize_overall_performance(frame),
        percentile_benchmarks(frame),
        rank_benchmarks(frame),
    )


@st.cache_data(show_spinner=False)
def load_cluster_results(feature_mode: str = "performance") -> dict[str, object]:
    return fit_runner_clusters(load_app_frame(), feature_mode=feature_mode, n_clusters=3)


@st.cache_data(show_spinner=False)
def load_classifier_results(model_name: str) -> dict[str, object]:
    return train_performance_classifier(load_app_frame(), model_name=model_name)


def format_percent(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value) * 100:.1f}%"


def age_group_options(frame: pd.DataFrame, gender: str | None = None) -> list[str]:
    subset = frame if gender is None else frame.loc[frame["gender"] == gender]
    return sorted(subset["age_group"].dropna().unique().tolist())


def apply_app_style() -> None:
    st.markdown(APP_CSS, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str, *, kicker: str = "Vancouver Sun Run 2026") -> None:
    apply_app_style()
    st.markdown(
        f"""
        <section class="sr-hero">
            <div class="sr-kicker">{kicker}</div>
            <h1 class="sr-title">{title}</h1>
            <p class="sr-subtitle">{subtitle}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_note(text: str) -> None:
    st.markdown(f'<div class="sr-note">{text}</div>', unsafe_allow_html=True)


def render_info_card(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="sr-card">
            <h3>{title}</h3>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_table(frame: pd.DataFrame) -> None:
    st.table(frame.reset_index(drop=True))

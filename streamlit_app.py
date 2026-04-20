from pathlib import Path
import sys

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT))

from app_utils import load_overview_tables, render_info_card, render_page_header


st.set_page_config(
    page_title="Vancouver Sun Run 2026",
    layout="wide",
)

summary, percentile_table, rank_table = load_overview_tables()

render_page_header(
    "Race Results Turned Into A Runner Tool",
    "Explore the 2026 Vancouver Sun Run through field-wide benchmarks, demographic context, and a runner-facing lookup experience built for deployment rather than scratch analysis.",
)

hero_metrics = st.columns(4)
hero_metrics[0].metric("Runner Field", f"{int(summary['runner_count']):,}")
hero_metrics[1].metric("Median Time", f"{int(summary['median_chip_time_sec'] // 60)}:{int(summary['median_chip_time_sec'] % 60):02d}")
hero_metrics[2].metric("Top 5% Standard", percentile_table.loc[percentile_table["top_percentile"].eq(5), "chip_time_label"].iloc[0])
hero_metrics[3].metric("Top 100 Standard", rank_table.loc[rank_table["target_rank"].eq(100), "chip_time_label"].iloc[0])

col1, col2 = st.columns(2)

with col1:
    render_info_card(
        "Start With The Runner Question",
        "Use `Where Do I Stand?` to enter a finish time, gender, and age group. It estimates how far ahead of the field that result would land, along with likely overall, sex, and category ranking context.",
    )

with col2:
    render_info_card(
        "Explore The Full Picture",
        "Use `Overview` for the big-picture race view, `Demographic Insights` for age-group context, and `ML Insights` for a simple look at how runners naturally group together.",
    )

about_col, creator_col = st.columns(2)

with about_col:
    st.subheader("About The Sun Run")
    st.markdown(
        """
        The Vancouver Sun Run is one of the city's signature running events and brings together a huge range of runners, from competitive racers to first-time participants.
        This app uses the 2026 10K results to turn the race into something easier to explore, compare, and understand.
        """
    )

with creator_col:
    st.subheader("Why I Built This")
    st.markdown(
        """
        I recently took part in the Sun Run myself and got curious about what the full field looked like.
        Since I'm naturally analytical, I wanted to turn the raw results into something more useful than a leaderboard and make it easier to answer questions like where a finish time stands and what different performance levels really look like.

        Creator: [Russell Han Josef](https://www.linkedin.com/in/russellhanjosef/)
        """
    )

st.subheader("Data Source")
st.markdown(
    """
    Data used in this app comes from the **Vancouver Sun Run 2026 results** published at
    [sportstats.one/event/vancouver-sun-run/leaderboard/146265](https://sportstats.one/event/vancouver-sun-run/leaderboard/146265).
    """
)

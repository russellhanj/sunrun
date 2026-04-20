"""Utilities for loading and analyzing Vancouver Sun Run results."""

from .benchmarks import (
    assign_performance_tiers,
    benchmark_lookup,
    estimate_group_rank,
    estimate_overall_rank,
    estimate_overall_percentile,
    format_seconds_as_time,
    percentile_benchmarks,
    rank_benchmarks,
    summarize_overall_performance,
)
from .data import (
    add_derived_columns,
    load_results,
    parse_category_placement,
    parse_duration_to_seconds,
    parse_sex_placement,
)
from .modeling import (
    build_modeling_frame,
    fit_runner_clusters,
    train_performance_classifier,
)

__all__ = [
    "assign_performance_tiers",
    "add_derived_columns",
    "benchmark_lookup",
    "estimate_group_rank",
    "estimate_overall_rank",
    "estimate_overall_percentile",
    "format_seconds_as_time",
    "fit_runner_clusters",
    "load_results",
    "parse_category_placement",
    "parse_duration_to_seconds",
    "parse_sex_placement",
    "percentile_benchmarks",
    "rank_benchmarks",
    "summarize_overall_performance",
    "build_modeling_frame",
    "train_performance_classifier",
]

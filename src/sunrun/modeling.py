"""Lightweight modeling helpers for the Sun Run analysis project."""

from __future__ import annotations

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


CLASSIFIER_FEATURES = ["gender", "age_group", "category_total"]
CLUSTER_NUMERIC_FEATURES = ["chip_time_sec", "performance_percentile"]
CLUSTER_CATEGORICAL_FEATURES = ["gender", "age_group"]


def build_modeling_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a modeling-ready frame with target labels already attached."""
    cluster_columns = CLUSTER_NUMERIC_FEATURES + CLUSTER_CATEGORICAL_FEATURES
    columns = sorted(
        set(CLASSIFIER_FEATURES + cluster_columns + ["pace_sec_per_km", "performance_tier"])
    )
    return frame.loc[:, columns].dropna(subset=cluster_columns + ["performance_tier"]).copy()


def train_performance_classifier(
    frame: pd.DataFrame,
    *,
    model_name: str = "logistic_regression",
    random_state: int = 42,
) -> dict[str, object]:
    """Train a simple classifier to predict performance tier."""
    working = build_modeling_frame(frame)
    X = working[CLASSIFIER_FEATURES]
    y = working["performance_tier"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=random_state,
        stratify=y,
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                ["gender", "age_group"],
            ),
            (
                "num",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scale", StandardScaler()),
                    ]
                ),
                ["category_total"],
            ),
        ]
    )

    if model_name == "random_forest":
        classifier = RandomForestClassifier(
            n_estimators=250,
            random_state=random_state,
            n_jobs=1,
        )
    else:
        classifier = LogisticRegression(
            max_iter=1000,
        )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", classifier),
        ]
    )
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)

    return {
        "pipeline": pipeline,
        "X_test": X_test,
        "y_test": y_test,
        "predictions": predictions,
        "classification_report": classification_report(
            y_test,
            predictions,
            output_dict=True,
            zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(
            y_test,
            predictions,
            labels=sorted(y.unique()),
        ),
        "labels": sorted(y.unique()),
    }


def fit_runner_clusters(
    frame: pd.DataFrame,
    *,
    feature_mode: str = "performance",
    n_clusters: int = 3,
    random_state: int = 42,
) -> dict[str, object]:
    """Fit a basic K-Means model and return assignments with summary stats."""
    working = build_modeling_frame(frame)
    if feature_mode == "performance":
        cluster_feature_columns = CLUSTER_NUMERIC_FEATURES
        preprocessor = ColumnTransformer(
            transformers=[
                (
                    "num",
                    Pipeline(
                        steps=[
                            ("imputer", SimpleImputer(strategy="median")),
                            ("scale", StandardScaler()),
                        ]
                    ),
                    CLUSTER_NUMERIC_FEATURES,
                ),
            ]
        )
    elif feature_mode == "performance_plus_demographics":
        cluster_feature_columns = CLUSTER_NUMERIC_FEATURES + CLUSTER_CATEGORICAL_FEATURES
        preprocessor = ColumnTransformer(
            transformers=[
                (
                    "num",
                    Pipeline(
                        steps=[
                            ("imputer", SimpleImputer(strategy="median")),
                            ("scale", StandardScaler()),
                        ]
                    ),
                    CLUSTER_NUMERIC_FEATURES,
                ),
                (
                    "cat",
                    Pipeline(
                        steps=[
                            ("imputer", SimpleImputer(strategy="most_frequent")),
                            ("onehot", OneHotEncoder(handle_unknown="ignore")),
                        ]
                    ),
                    CLUSTER_CATEGORICAL_FEATURES,
                ),
            ]
        )
    else:
        raise ValueError(f"Unsupported feature_mode: {feature_mode}")

    cluster_input = working[cluster_feature_columns].copy()
    transformed_values = preprocessor.fit_transform(cluster_input)

    model = KMeans(
        n_clusters=n_clusters,
        random_state=random_state,
        n_init=20,
    )
    cluster_labels = model.fit_predict(transformed_values)

    assigned = working.copy()
    assigned["cluster"] = cluster_labels

    summary = (
        assigned.groupby("cluster")
        .agg(
            runners=("cluster", "size"),
            median_chip_time_sec=("chip_time_sec", "median"),
            median_pace_sec_per_km=("pace_sec_per_km", "median"),
            median_percentile=("performance_percentile", "median"),
            top_gender=("gender", lambda s: s.mode().iloc[0] if not s.mode().empty else pd.NA),
            top_age_group=("age_group", lambda s: s.mode().iloc[0] if not s.mode().empty else pd.NA),
        )
        .reset_index()
        .sort_values("median_chip_time_sec")
        .reset_index(drop=True)
    )

    return {
        "model": model,
        "preprocessor": preprocessor,
        "assigned_frame": assigned,
        "cluster_summary": summary,
        "cluster_features": cluster_input,
        "feature_mode": feature_mode,
    }

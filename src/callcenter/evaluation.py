"""Candidate models and leakage-free cross-validated evaluation."""

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import make_scorer
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline

from callcenter.features import build_preprocessor

TOP_FRACTION = 0.10


def precision_at_k(y_true, scores, k: float = TOP_FRACTION) -> float:
    """Share of buyers among the top-k fraction of customers ranked by score."""
    if not 0 < k <= 1:
        raise ValueError("k must be a fraction in (0, 1]")
    y_true = np.asarray(y_true, dtype=float)
    scores = np.asarray(scores, dtype=float)
    n_top = max(1, int(round(len(y_true) * k)))
    cutoff = np.sort(scores)[::-1][n_top - 1]
    above = scores > cutoff
    tied = scores == cutoff
    # Customers tied at the cutoff are picked at random: count their expected value.
    n_from_ties = n_top - above.sum()
    hits = y_true[above].sum() + n_from_ties * y_true[tied].mean()
    return float(hits / n_top)


def lift_at_k(y_true, scores, k: float = TOP_FRACTION) -> float:
    """How many times better than calling customers at random."""
    return precision_at_k(y_true, scores, k) / float(np.mean(y_true))


def build_models(random_state: int = 42) -> dict[str, Pipeline]:
    def pipe(clf):
        return Pipeline([("preprocess", build_preprocessor()), ("model", clf)])

    return {
        "dummy_baseline": pipe(DummyClassifier(strategy="prior")),
        "logistic_regression": pipe(
            LogisticRegression(class_weight="balanced", max_iter=2000)
        ),
        "random_forest": pipe(
            RandomForestClassifier(
                n_estimators=300, min_samples_leaf=20,
                class_weight="balanced_subsample", n_jobs=-1,
                random_state=random_state,
            )
        ),
        "hist_gradient_boosting": pipe(
            HistGradientBoostingClassifier(
                learning_rate=0.05, max_iter=300, early_stopping=True,
                random_state=random_state,
            )
        ),
    }


def scoring() -> dict:
    return {
        "roc_auc": "roc_auc",
        "average_precision": "average_precision",
        "precision_at_10pct": make_scorer(precision_at_k, response_method="predict_proba"),
        "lift_at_10pct": make_scorer(lift_at_k, response_method="predict_proba"),
    }


def evaluate_models(
    models: dict[str, Pipeline], X: pd.DataFrame, y: pd.Series,
    n_splits: int = 5, random_state: int = 42,
) -> pd.DataFrame:
    """Stratified K-fold CV; every preprocessing step is fitted per fold."""
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    rows = {}
    for name, model in models.items():
        res = cross_validate(model, X, y, cv=cv, scoring=scoring(), n_jobs=1)
        rows[name] = {m: res[f"test_{m}"].mean() for m in scoring()}
        rows[name].update({f"{m}_std": res[f"test_{m}"].std() for m in scoring()})
    return pd.DataFrame.from_dict(rows, orient="index").sort_values(
        "average_precision", ascending=False
    )

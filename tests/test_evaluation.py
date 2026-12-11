import numpy as np
import pandas as pd
import pytest

from callcenter import data, evaluation, features


def test_precision_at_k_counts_positives_in_top_fraction():
    y = np.array([1, 0, 1, 0, 0, 0, 0, 0, 0, 0])
    scores = np.array([0.9, 0.8, 0.7, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1])
    assert evaluation.precision_at_k(y, scores, k=0.2) == pytest.approx(0.5)
    assert evaluation.precision_at_k(y, scores, k=0.3) == pytest.approx(2 / 3)


def test_lift_at_k_is_precision_over_base_rate():
    y = np.array([1, 0, 1, 0, 0, 0, 0, 0, 0, 0])
    scores = np.array([0.9, 0.8, 0.7, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1])
    assert evaluation.lift_at_k(y, scores, k=0.2) == pytest.approx(0.5 / 0.2)


def test_precision_at_k_rejects_invalid_fraction():
    with pytest.raises(ValueError):
        evaluation.precision_at_k(np.array([1, 0]), np.array([0.1, 0.2]), k=0)


@pytest.fixture(scope="module")
def sample():
    df = data.clean(data.load_raw()).sample(3000, random_state=0)
    return data.split_features_target(df)


def test_preprocessor_handles_missing_and_unseen_categories(sample):
    X, _ = sample
    pre = features.build_preprocessor().fit(X)
    new = X.head(2).copy()
    new.loc[new.index[0], "profissao"] = "astronauta"
    new.loc[new.index[1], "educacao"] = np.nan
    out = pre.transform(new)
    assert out.shape[0] == 2
    assert not np.isnan(out).any()


def test_evaluate_models_reports_metrics_per_model(sample):
    X, y = sample
    models = evaluation.build_models(random_state=0)
    result = evaluation.evaluate_models(models, X, y, n_splits=3)
    assert set(result.index) == set(models)
    for col in ["roc_auc", "average_precision", "precision_at_10pct", "lift_at_10pct"]:
        assert col in result.columns
    assert result.loc["dummy_baseline", "roc_auc"] == pytest.approx(0.5)
    assert (result["roc_auc"] > 0.6).drop("dummy_baseline").all()


def test_precision_at_k_breaks_ties_at_random_in_expectation():
    y = np.array([1, 0, 0, 0, 1, 0, 0, 0, 0, 0])
    constant = np.zeros(10)
    assert evaluation.precision_at_k(y, constant, k=0.3) == pytest.approx(0.2)
    assert evaluation.lift_at_k(y, constant, k=0.3) == pytest.approx(1.0)

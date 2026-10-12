"""Utility: train on a table, test on the dataset's test split (protocol §7.3).

S52 (binary), S56 (multiclass), S57 (regression) and S58 (the primary utility).
The card's ``target_type`` selects the variant; everything else is identical:

* features are every non-target column, one-hot for categorical columns
  (``handle_unknown="ignore"``) and standard-scaled for numeric ones, both
  fitted on the table being evaluated;
* the test set is always the dataset's test split;
* the same metrics are also computed for the 1,000 real training rows, which is
  the real-data reference.

Nothing here is dataset-specific (§13 G1): the columns, the types, the target
and its classes come from the card.
"""
from __future__ import annotations

import warnings
from typing import Any, Sequence

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_squared_error, r2_score, roc_auc_score
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .cards import Card

ECE_BINS = 15                     # S52/S56: 15 equal-width bins
CALIBRATED_MODELS = ("logistic_regression", "xgboost")   # ECE and Brier only for these


# ------------------------------------------------------------------- metrics
def ece(confidence, correct, n_bins: int = ECE_BINS) -> float:
    """Expected calibration error over ``n_bins`` equal-width bins on [0, 1].

    ``confidence`` is the predicted probability being assessed (P(positive) for
    a binary target, the largest predicted probability for a multiclass one);
    ``correct`` is the matching 0/1 outcome.
    """
    confidence = np.asarray(confidence, dtype=float)
    correct = np.asarray(correct, dtype=float)
    if confidence.size == 0:
        return float("nan")
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    # np.digitize puts a value exactly on an inner edge in the upper bin; the
    # last bin is closed on the right so that confidence 1.0 is counted.
    index = np.clip(np.digitize(confidence, edges[1:-1], right=False), 0, n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        in_bin = index == b
        if not in_bin.any():
            continue
        share = in_bin.mean()
        total += share * abs(confidence[in_bin].mean() - correct[in_bin].mean())
    return float(total)


def brier_binary(probability, y) -> float:
    """Mean squared error of P(positive class)."""
    probability = np.asarray(probability, dtype=float)
    y = np.asarray(y, dtype=float)
    if probability.size == 0:
        return float("nan")
    return float(np.mean((probability - y) ** 2))


def brier_multiclass(proba, y, n_classes: int) -> float:
    """Mean over rows of sum_k (p_k - 1[y = k])^2 (S56)."""
    proba = np.asarray(proba, dtype=float)
    y = np.asarray(y, dtype=int)
    if proba.size == 0:
        return float("nan")
    onehot = np.zeros_like(proba)
    onehot[np.arange(len(y)), y] = 1.0
    return float(np.mean(np.sum((proba - onehot) ** 2, axis=1)))


def macro_ovr_auroc(y, proba, n_classes: int) -> tuple[float, list[int]]:
    """Macro one-vs-rest AUROC, skipping classes absent from the test labels (S56).

    Returns ``(macro, skipped_classes)``.
    """
    y = np.asarray(y, dtype=int)
    proba = np.asarray(proba, dtype=float)
    scores, skipped = [], []
    for k in range(n_classes):
        positive = y == k
        if positive.all() or not positive.any():
            skipped.append(k)
            continue
        scores.append(roc_auc_score(positive.astype(int), proba[:, k]))
    return (float(np.mean(scores)) if scores else float("nan")), skipped


def rmse(y_true, y_pred) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


# ------------------------------------------------------------------- models
def _classifiers(multiclass: bool) -> dict:
    from catboost import CatBoostClassifier
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import GaussianNB
    from sklearn.tree import DecisionTreeClassifier
    from xgboost import XGBClassifier

    return {
        "logistic_regression": LogisticRegression(max_iter=2000),
        "gaussian_nb": GaussianNB(),
        "decision_tree": DecisionTreeClassifier(random_state=0),
        "random_forest": RandomForestClassifier(random_state=0),
        "xgboost": XGBClassifier(
            random_state=0, eval_metric="mlogloss" if multiclass else "logloss"
        ),
        "catboost": CatBoostClassifier(random_seed=0, verbose=0),
    }


def _regressors() -> dict:
    from catboost import CatBoostRegressor
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import LinearRegression
    from sklearn.tree import DecisionTreeRegressor
    from xgboost import XGBRegressor

    return {
        "linear_regression": LinearRegression(),
        "decision_tree": DecisionTreeRegressor(random_state=0),
        "random_forest": RandomForestRegressor(random_state=0),
        "xgboost": XGBRegressor(random_state=0),
        "catboost": CatBoostRegressor(random_seed=0, verbose=0),
    }


# ---------------------------------------------------------------- features
def feature_columns(card: Card) -> tuple[list[str], list[str]]:
    """``(numeric, categorical)`` feature columns: every column but the target."""
    target = card.target
    numeric = [c for c in card.numeric if c != target]
    categorical = [c for c in card.categorical if c != target]
    return numeric, categorical


def _design(card: Card, train: pd.DataFrame, test: pd.DataFrame):
    """Fit the preprocessing on ``train`` (the table being evaluated) and apply it."""
    numeric, categorical = feature_columns(card)
    transformers = []
    if numeric:
        transformers.append(("num", StandardScaler(), numeric))
    if categorical:
        transformers.append(
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical)
        )
    pipeline = ColumnTransformer(transformers)
    frames = []
    for frame in (train, test):
        part = frame[numeric + categorical].copy()
        for col in numeric:
            part[col] = pd.to_numeric(part[col], errors="coerce")
        for col in categorical:
            part[col] = part[col].astype(str)
        frames.append(part)
    x_train = pipeline.fit_transform(frames[0])
    x_test = pipeline.transform(frames[1])
    return np.asarray(x_train, dtype=float), np.asarray(x_test, dtype=float)


# ----------------------------------------------------------------- labels
def legal_classes(card: Card, real: pd.DataFrame) -> list:
    """The target classes a row may carry.

    Multiclass: the card's class order (protocol §7.3). Binary: the positive
    class first, then every other class the real data contains. A row whose
    label is not in this list is dropped and counted.
    """
    target = card.target
    if card.target_type == "multiclass":
        order = card.class_order
        if not order:
            raise ValueError(
                f"card {card.path} is multiclass but gives no class order; "
                f"spell out target_classes (datasets.md §1)"
            )
        return list(order)
    if card.target_type == "binary":
        positive = card.positive_class
        others = [v for v in pd.unique(real[target].astype(object)) if v != positive]
        return [positive, *sorted(others, key=str)]
    raise ValueError(f"legal_classes does not apply to target_type {card.target_type!r}")


def _encode_labels(frame: pd.DataFrame, card: Card, classes: Sequence) -> tuple[np.ndarray, int]:
    """Rows to keep, and labels encoded 0...K-1 in ``classes`` order."""
    index = {value: i for i, value in enumerate(classes)}
    values = frame[card.target].astype(object).map(lambda v: index.get(v))
    keep = values.notna().to_numpy()
    return keep, values[keep].to_numpy(dtype=int)


# ---------------------------------------------------------- classification
def _fit_predict_proba(model, x_train, y_train, x_test, n_classes: int) -> np.ndarray:
    """Fit on labels remapped to 0...m-1 and align the columns to all ``n_classes``.

    A class missing from the training table gets probability 0 (S56).
    """
    present = sorted(set(int(v) for v in y_train))
    remap = {label: i for i, label in enumerate(present)}
    y_fit = np.array([remap[int(v)] for v in y_train], dtype=int)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model.fit(x_train, y_fit)
        proba_present = np.asarray(model.predict_proba(x_test), dtype=float)
    proba = np.zeros((proba_present.shape[0], n_classes), dtype=float)
    for i, label in enumerate(present):
        proba[:, label] = proba_present[:, i]
    return proba


def classification_utility(card: Card, train: pd.DataFrame, test: pd.DataFrame) -> dict:
    """S52 / S56. ``train`` is the table being evaluated, ``test`` the test split."""
    multiclass = card.target_type == "multiclass"
    classes = legal_classes(card, test)
    n_classes = len(classes)

    keep_train, y_train = _encode_labels(train, card, classes)
    keep_test, y_test = _encode_labels(test, card, classes)

    present = sorted(set(int(v) for v in y_train))
    flags: list[str] = []
    missing_classes = [classes[k] for k in range(n_classes) if k not in present]
    if missing_classes:
        flags.append(f"classes missing from the training table: {missing_classes}")
    single_class = len(present) < 2
    if int(keep_train.sum()) == 0:
        # A table with no usable row (a sampler that parsed nothing) is the
        # degenerate single-label case: every model is NaN and flagged, as §7.3
        # already prescribes, instead of the preprocessing raising.
        flags.append("the training table has no row with a label the card lists")
    # The preprocessing is fitted on the training table, so it is built only
    # when a model will actually be fitted.
    x_train = x_test = None
    if not single_class:
        x_train, x_test = _design(card, train.loc[keep_train], test.loc[keep_test])

    models: dict[str, dict] = {}
    for name, model in _classifiers(multiclass).items():
        entry: dict[str, Any] = {}
        if single_class:
            entry["auroc"] = float("nan")
            entry["flag"] = "the training table has a single class"
        else:
            proba = _fit_predict_proba(model, x_train, y_train, x_test, n_classes)
            if multiclass:
                macro, skipped = macro_ovr_auroc(y_test, proba, n_classes)
                entry["auroc"] = macro
                if skipped:
                    entry["classes_absent_from_test"] = [classes[k] for k in skipped]
            else:
                positive = 0                      # legal_classes puts the positive class first
                entry["auroc"] = float(roc_auc_score((y_test == positive).astype(int),
                                                     proba[:, positive]))
            if name in CALIBRATED_MODELS:
                if multiclass:
                    top = proba.argmax(axis=1)
                    entry["ece"] = ece(proba.max(axis=1), (top == y_test).astype(float))
                    entry["brier"] = brier_multiclass(proba, y_test, n_classes)
                else:
                    entry["ece"] = ece(proba[:, 0], (y_test == 0).astype(float))
                    entry["brier"] = brier_binary(proba[:, 0], (y_test == 0).astype(float))
        models[name] = entry

    values = [entry["auroc"] for entry in models.values()]
    finite = [v for v in values if np.isfinite(v)]
    primary = float(np.mean(values)) if len(finite) == len(values) else float("nan")
    if len(finite) != len(values):
        flags.append("the primary utility is undefined: at least one model's AUROC is NaN")

    return {
        "target_type": card.target_type,
        "metric": "macro_ovr_auroc" if multiclass else "auroc",
        "classes": [str(c) for c in classes],
        "class_order_source": "card target_classes" if multiclass else "card positive_class first",
        "rows": {
            "train_used": int(keep_train.sum()),
            "train_dropped_bad_label": int(len(train) - keep_train.sum()),
            "test_used": int(keep_test.sum()),
            "test_dropped_bad_label": int(len(test) - keep_test.sum()),
        },
        "train_class_counts": {
            str(classes[k]): int((y_train == k).sum()) for k in range(n_classes)
        },
        "models": models,
        "primary": primary,
        "flags": flags,
    }


# -------------------------------------------------------------- regression
def regression_utility(card: Card, train: pd.DataFrame, test: pd.DataFrame) -> dict:
    """S57."""
    target = card.target
    y_train_raw = pd.to_numeric(train[target], errors="coerce")
    y_test_raw = pd.to_numeric(test[target], errors="coerce")
    keep_train = y_train_raw.notna().to_numpy()
    keep_test = y_test_raw.notna().to_numpy()
    y_train = y_train_raw[keep_train].to_numpy(dtype=float)
    y_test = y_test_raw[keep_test].to_numpy(dtype=float)
    # No usable row (a sampler that parsed nothing): every model is NaN and
    # flagged, instead of the preprocessing raising.
    usable = int(keep_train.sum()) > 0
    x_train = x_test = None
    if usable:
        x_train, x_test = _design(card, train.loc[keep_train], test.loc[keep_test])

    models: dict[str, dict] = {}
    for name, model in _regressors().items():
        if not usable:
            models[name] = {
                "r2": float("nan"),
                "rmse": float("nan"),
                "flag": "the training table has no row with a numeric target",
            }
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model.fit(x_train, y_train)
            prediction = np.asarray(model.predict(x_test), dtype=float)
        models[name] = {"r2": float(r2_score(y_test, prediction)), "rmse": rmse(y_test, prediction)}

    values = [entry["r2"] for entry in models.values()]
    finite = [v for v in values if np.isfinite(v)]
    return {
        "target_type": card.target_type,
        "metric": "r2",
        "rows": {
            "train_used": int(keep_train.sum()),
            "train_dropped_bad_label": int(len(train) - keep_train.sum()),
            "test_used": int(keep_test.sum()),
            "test_dropped_bad_label": int(len(test) - keep_test.sum()),
        },
        "models": models,
        "primary": float(np.mean(values)) if len(finite) == len(values) else float("nan"),
        "flags": [] if len(finite) == len(values) else ["at least one model's R2 is NaN"],
    }


def score_utility(card: Card, train: pd.DataFrame, test: pd.DataFrame) -> dict:
    """§7.3 for the card's target type. ``primary`` is S58."""
    if card.target_type == "regression":
        return regression_utility(card, train, test)
    return classification_utility(card, train, test)

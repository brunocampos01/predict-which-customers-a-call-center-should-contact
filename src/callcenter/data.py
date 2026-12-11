"""Load and clean the call-center marketing dataset."""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "callcenter_marketing.csv"

TARGET = "resultado"
TARGET_LABELS = {"nao": 0, "sim": 1}

# Known only after the call ends, so it cannot be used to decide whom to call.
LEAKY_COLUMNS = ("duracao",)

NEVER_CONTACTED = 999


def load_raw(path: str | Path = RAW_PATH) -> pd.DataFrame:
    """Read the raw CSV; empty fields become NaN."""
    return pd.read_csv(path, index_col=0, encoding="utf-8")


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Drop duplicate rows, encode the target and fix the 999 sentinel.

    Missing categorical values are kept as NaN: imputation belongs inside the
    model pipeline so it is fitted on training folds only.
    """
    out = df.drop_duplicates().copy()

    unknown = set(out[TARGET].dropna().unique()) - set(TARGET_LABELS)
    if unknown or out[TARGET].isna().any():
        raise ValueError(f"Unexpected values in column {TARGET!r}: {sorted(map(str, unknown))}")
    out[TARGET] = out[TARGET].map(TARGET_LABELS).astype("int8")

    # 999 means "never contacted"; keep that as an explicit flag instead of
    # mixing it with "contacted 0 days ago".
    never = out["dias_ultimo_contato"] == NEVER_CONTACTED
    out["contatado_antes"] = (~never).astype("int8")
    out.loc[never, "dias_ultimo_contato"] = 0

    return out.reset_index(drop=True)


def split_features_target(
    df: pd.DataFrame, drop_leaky: bool = True
) -> tuple[pd.DataFrame, pd.Series]:
    """Return (X, y). Leaky columns are removed unless drop_leaky is False."""
    drop = [TARGET, *(LEAKY_COLUMNS if drop_leaky else ())]
    return df.drop(columns=drop), df[TARGET]

"""Feature preprocessing shared by every model."""

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

CATEGORICAL = [
    "profissao", "estado_civil", "educacao", "inadimplente",
    "emprestimo_moradia", "emprestimo_pessoal", "meio_contato",
    "mes", "dia_da_semana", "campanha_anterior",
]
# Right-skewed counts: log1p brings them closer to symmetric.
SKEWED = ["qtd_contatos_campanha", "qtd_contatos_total", "dias_ultimo_contato"]
NUMERIC = [
    "idade", "contatado_antes", "indice_precos_consumidor",
    "indice_confianca_consumidor", "euribor3m", "numero_empregados",
]
MISSING_LABEL = "desconhecido"


def build_preprocessor() -> ColumnTransformer:
    """One-hot categoricals (missing -> own category), log1p + scale numerics."""
    categorical = make_pipeline(
        SimpleImputer(strategy="constant", fill_value=MISSING_LABEL),
        OneHotEncoder(handle_unknown="ignore", sparse_output=False),
    )
    skewed = make_pipeline(
        FunctionTransformer(np.log1p, feature_names_out="one-to-one"),
        StandardScaler(),
    )
    return ColumnTransformer(
        [
            ("categorical", categorical, CATEGORICAL),
            ("skewed", skewed, SKEWED),
            ("numeric", StandardScaler(), NUMERIC),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )

import numpy as np
import pandas as pd
import pytest

from callcenter import data


def _raw(**overrides):
    row = {
        "idade": 40, "profissao": "admin.", "estado_civil": "casado",
        "educacao": "ensino_medio", "inadimplente": "nao",
        "emprestimo_moradia": "sim", "emprestimo_pessoal": "nao",
        "meio_contato": "celular", "mes": "mai", "dia_da_semana": "seg",
        "duracao": 120, "qtd_contatos_campanha": 1, "dias_ultimo_contato": 999,
        "qtd_contatos_total": 0, "campanha_anterior": "nao_existente",
        "indice_precos_consumidor": 93.994, "indice_confianca_consumidor": -36.4,
        "euribor3m": 4.857, "numero_empregados": 5191.0, "resultado": "nao",
    }
    row.update(overrides)
    return row


def test_clean_maps_target_to_binary():
    df = pd.DataFrame([_raw(resultado="sim"), _raw(resultado="nao", idade=30)])
    out = data.clean(df)
    assert out[data.TARGET].tolist() == [1, 0]


def test_clean_rejects_unknown_target_label():
    with pytest.raises(ValueError, match="resultado"):
        data.clean(pd.DataFrame([_raw(resultado="talvez")]))


def test_clean_drops_exact_duplicates():
    df = pd.DataFrame([_raw(), _raw(), _raw(idade=50)])
    assert len(data.clean(df)) == 2


def test_clean_separates_never_contacted_from_zero_days():
    df = pd.DataFrame([_raw(dias_ultimo_contato=999), _raw(dias_ultimo_contato=0, idade=30)])
    out = data.clean(df)
    assert out["contatado_antes"].tolist() == [0, 1]
    assert out["dias_ultimo_contato"].tolist() == [0, 0]


def test_clean_keeps_missing_categories_as_nan():
    df = pd.DataFrame([_raw(inadimplente=np.nan)])
    assert data.clean(df)["inadimplente"].isna().all()


def test_split_features_target_drops_target_and_leaky_duration():
    out = data.clean(pd.DataFrame([_raw(), _raw(idade=30, resultado="sim")]))
    X, y = data.split_features_target(out)
    assert data.TARGET not in X.columns
    assert "duracao" not in X.columns
    assert y.tolist() == [0, 1]


def test_split_features_target_can_keep_duration_for_analysis():
    out = data.clean(pd.DataFrame([_raw()]))
    X, _ = data.split_features_target(out, drop_leaky=False)
    assert "duracao" in X.columns


def test_load_raw_reads_the_committed_dataset():
    df = data.load_raw()
    assert "Unnamed: 0" not in df.columns
    assert len(df) == 41188
    assert df["profissao"].isna().sum() > 0

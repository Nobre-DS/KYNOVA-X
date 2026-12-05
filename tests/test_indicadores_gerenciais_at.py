from pathlib import Path
import sys
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.indicadores_gerenciais_at import (
    DadosInvalidos, csv_seguro, frequencia_termos, ler_upload_csv,
    qualidade_da_amostra, resumo_amostral, validar_tabela,
)


def tabela():
    return pd.DataFrame([{"sexo": "Homens", "localizacao": "Próstata", "casos": 77920, "ano": 2026},
                         {"sexo": "Mulheres", "localizacao": "Mama feminina", "casos": 78610, "ano": 2026}])


def test_csv_valido():
    assert len(ler_upload_csv(tabela().to_csv(index=False).encode("utf-8"))) == 2


@pytest.mark.parametrize("coluna,valor", [("casos", -1), ("casos", "abc"),
                                          ("casos", 3.5), ("ano", 1800),
                                          ("sexo", "Outro"), ("localizacao", "")])
def test_rejeita_valores_invalidos(coluna, valor):
    df = tabela().astype(object)
    df.loc[0, coluna] = valor
    with pytest.raises(DadosInvalidos):
        validar_tabela(df)


def test_rejeita_coluna_ausente():
    with pytest.raises(DadosInvalidos):
        validar_tabela(tabela().drop(columns=["ano"]))


def test_rejeita_duplicatas():
    with pytest.raises(DadosInvalidos):
        validar_tabela(pd.concat([tabela(), tabela()], ignore_index=True))


def test_linhas_limites_e_arquivo_vazio():
    with pytest.raises(DadosInvalidos):
        ler_upload_csv(b"")
    with pytest.raises(DadosInvalidos):
        ler_upload_csv(b"a" * (2 * 1024 * 1024 + 1))


def test_qualidade_completa():
    q = qualidade_da_amostra(tabela())
    assert q["completude_pct"] == 100.0 and q["duplicatas"] == 0


def test_agregacao_sem_generalizar():
    res = resumo_amostral(tabela())
    assert res["casos"].tolist() == [77920, 78610]


def test_segura_formula_csv():
    b = csv_seguro(pd.DataFrame({"nome": ["=2+2", "@SUM(A1)", "Normal"]}))
    assert b"'=2+2" in b and b"'@SUM(A1)" in b


def test_contagem_textos():
    df = pd.DataFrame({"texto": ["Câncer e informações oficiais. Informações consistentes."]})
    r = frequencia_termos(df)
    assert r.iloc[0]["termo"] == "informações"
    assert r.iloc[0]["frequencia"] == 2

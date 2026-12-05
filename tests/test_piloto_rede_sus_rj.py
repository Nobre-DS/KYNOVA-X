import io
import pytest
import pandas as pd
from src.piloto_rede_sus_rj import (
    validar_acesso, calcular_acesso, validar_cnes,
    contar_estabelecimentos, importar_csv, linha_base_inca,
)


def exemplo_acesso():
    return pd.DataFrame([
        {"ano": "2025", "uf": "RJ", "localizacao": "Mama feminina", "faixa_tempo": "Até 30 dias", "casos": "20", "criterio_territorial": "residencia"},
        {"ano": "2025", "uf": "RJ", "localizacao": "Mama feminina", "faixa_tempo": "31 a 60 dias", "casos": "30", "criterio_territorial": "residencia"},
        {"ano": "2025", "uf": "RJ", "localizacao": "Mama feminina", "faixa_tempo": "Mais de 60 dias", "casos": "50", "criterio_territorial": "residencia"},
        {"ano": "2025", "uf": "RJ", "localizacao": "Mama feminina", "faixa_tempo": "Sem informação", "casos": "10", "criterio_territorial": "residencia"},
    ])


def exemplo_cnes():
    return pd.DataFrame([
        {"competencia": "202510", "uf": "RJ", "cnes": "0012345", "servico_codigo": "132", "servico_descricao": "Oncologia", "atendimento_sus": "Sim"},
        {"competencia": "202510", "uf": "RJ", "cnes": "0012345", "servico_codigo": "132", "servico_descricao": "Oncologia clínica", "atendimento_sus": "Sim"},
        {"competencia": "202510", "uf": "RJ", "cnes": "0012346", "servico_codigo": "132", "servico_descricao": "Oncologia", "atendimento_sus": "Não informado"},
    ])


def test_percentual_ate_60_nao_inclui_sem_informacao():
    r = calcular_acesso(exemplo_acesso(), 2025)
    assert r["percentual_ate_60"] == 50
    assert r["sem_informacao"] == 10
    assert r["tratados_com_tempo_conhecido"] == 100


def test_sem_ano_gera_erro():
    with pytest.raises(ValueError, match="período"):
        calcular_acesso(exemplo_acesso(), 2024)


def test_mistura_residencia_tratamento_bloqueada():
    df = exemplo_acesso()
    df.loc[1, "criterio_territorial"] = "tratamento"
    with pytest.raises(ValueError, match="misture"):
        validar_acesso(df)


def test_quantidade_negativa_bloqueada():
    df = exemplo_acesso()
    df.loc[0, "casos"] = "-1"
    with pytest.raises(ValueError, match="negativa"):
        validar_acesso(df)


def test_duplicata_faixa_bloqueada():
    df = pd.concat([exemplo_acesso(), exemplo_acesso().iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="duplicadas"):
        validar_acesso(df)


def test_uf_invalida_bloqueada():
    df = exemplo_acesso()
    df.loc[0, "uf"] = "SP"
    with pytest.raises(ValueError, match="RJ"):
        validar_acesso(df)


def test_cnes_conta_estabelecimento_unico():
    r = contar_estabelecimentos(exemplo_cnes(), "202510")
    assert r["estabelecimentos_com_servico_132"] == 2
    assert r["estabelecimentos_com_sus_declarado"] == 1


def test_cnes_competencia_invalida():
    d = exemplo_cnes()
    d.loc[0, "competencia"] = "202513"
    with pytest.raises(ValueError, match="Mês"):
        validar_cnes(d)


def test_cnes_servico_diferente_bloqueado():
    d = exemplo_cnes()
    d.loc[0, "servico_codigo"] = "131"
    with pytest.raises(ValueError, match="132"):
        validar_cnes(d)


def test_cnes_nao_elimina_zero_esquerda():
    assert validar_cnes(exemplo_cnes()).loc[0, "cnes"] == "0012345"


def test_csv_importa_colunas():
    arquivo = io.BytesIO(b"ano;uf;localizacao;faixa_tempo;casos;criterio_territorial\n2025;RJ;Mama feminina;Ate 30 dias;10;residencia\n")
    df = importar_csv(arquivo)
    assert len(df) == 1 and len(df.columns) == 6


def test_fonte_inca_uma_linha():
    from pathlib import Path
    caminho = Path(__file__).resolve().parents[1] / "data" / "piloto_sus_rj" / "estimativa_inca_rj_mama.csv"
    r = linha_base_inca(caminho)
    assert int(r["casos_estimados_por_ano"]) == 10360

"""Testes isolados da extensão de fontes oficiais da KYNOVA-X."""
import io
import zipfile
from unittest.mock import Mock

import pandas as pd
import pytest

from src.fontes_oficiais_sus import (
    analisar_populacao_ibge, consultar_ibge, consultar_cnes_api,
    extrair_servicos_oncologicos_cnes, validar_producao_sus, FalhaFonte,
)

DADOS_IBGE = [{"id": "6579", "resultados": [{"series": [
    {"localidade": {"id": "33", "nome": "Rio de Janeiro"},
     "serie": {"2023": "16000000", "2024": "16100000", "2025": "16200000", "2026": "..."}},
    {"localidade": {"id": "35"}, "serie": {"2025": "45000000"}},
]}]}]


def test_ibge_respeita_uf_e_anos_disponiveis():
    df = analisar_populacao_ibge(DADOS_IBGE, "RJ")
    assert df["Ano"].tolist() == [2023, 2024, 2025]
    assert df.iloc[-1]["População residente estimada"] == 16200000


def test_ibge_nao_aceita_uf_invalida():
    with pytest.raises(FalhaFonte):
        consultar_ibge("XX")


def test_ibge_endpoint_usa_filtro_de_uf():
    sessao = Mock()
    sessao.get.return_value.json.return_value = DADOS_IBGE
    sessao.get.return_value.raise_for_status.return_value = None
    assert len(consultar_ibge("RJ", sessao)) == 3
    assert sessao.get.call_args.kwargs["params"]["localidades"] == "N3[33]"


def test_cnes_api_nao_inventa_total():
    sessao = Mock()
    sessao.get.return_value.json.return_value = {"estabelecimentos": [
        {"codigo_cnes": "0000123", "nome_fantasia": "Unidade Teste"},
    ]}
    df = consultar_cnes_api("RJ", sessao=sessao)
    assert len(df) == 1
    assert df.iloc[0]["CNES"] == "0000123"
    assert sessao.get.call_args.kwargs["params"]["limit"] == 20


def _zip_csv(text: str):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("base.csv", text.encode("utf-8-sig"))
    return b.getvalue()


def test_cnes_filtra_oncologia_e_sus_por_competencia():
    linhas = ("COMPETENCIA;UF;MUNICIPIO;CNES;NOME_FANTASIA;SERVICO;SERV_AMB_SUS;SERV_HOSP_SUS\n"
              "202601;RJ;NITERÓI;12345;Unidade A;132 - ONCOLOGIA;SIM;NAO\n"
              "202601;RJ;NITERÓI;12346;Unidade B;105 - NEUROLOGIA;SIM;SIM\n"
              "202601;RJ;RIO DE JANEIRO;12347;Unidade C;132-ONCOLOGIA;NAO;NAO\n"
              "202601;SP;SÃO PAULO;12348;Unidade D;132-ONCOLOGIA;SIM;NAO\n")
    d = extrair_servicos_oncologicos_cnes(_zip_csv(linhas), "RJ")
    assert len(d) == 2
    assert d["atende_sus"].sum() == 1
    assert "0000123" not in d["cnes"].tolist()


def test_cnes_csv_sem_colunas_necessarias_recusado():
    with pytest.raises(FalhaFonte):
        extrair_servicos_oncologicos_cnes(b"codigo;nome\n1;A\n")


def test_sia_sih_procedimentos_nao_pacientes():
    csv = b"ano;uf;sistema;procedimento;quantidade\n2025;RJ;SIA/SUS;Quimioterapia;48\n2025;RJ;SIH/SUS;Cirurgia;12\n"
    d = validar_producao_sus(csv)
    assert d["quantidade"].sum() == 60


def test_producao_rejeita_sistema_invalido():
    with pytest.raises(FalhaFonte):
        validar_producao_sus(b"ano;uf;sistema;procedimento;quantidade\n2025;RJ;Outro;Quimioterapia;1\n")


def test_cnes_csv_importacao_direta():
    dados = b"COMPETENCIA,UF,CNES,SERVICO,SERV_AMB_SUS,SERV_HOSP_SUS\n202601,RJ,1000,132-ONCOLOGIA,SIM,NAO\n"
    assert len(extrair_servicos_oncologicos_cnes(dados)) == 1

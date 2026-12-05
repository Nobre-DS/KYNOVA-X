"""Piloto de indicadores para planejamento da rede oncológica do SUS no RJ."""
from pathlib import Path
import pandas as pd
import streamlit as st
from src.piloto_rede_sus_rj import (
    FONTE_INCA,
    COLUNAS_ACESSO,
    COLUNAS_CNES,
    importar_csv,
    linha_base_inca,
    calcular_acesso,
    contar_estabelecimentos,
    validar_acesso,
    validar_cnes,
)

st.title("Planejamento da rede oncológica do SUS")
st.write("Análise inicial do câncer de mama feminina no estado do Rio de Janeiro.")

base = Path(__file__).resolve().parents[1] / "data" / "piloto_sus_rj"
try:
    inca = linha_base_inca(base / "estimativa_inca_rj_mama.csv")
except (ValueError, FileNotFoundError, KeyError) as exc:
    st.error(f"Não foi possível carregar a referência oficial do INCA: {exc}")
    st.stop()

st.subheader("Incidência estimada")
periodo = st.selectbox("Período de referência", ["2026", "2027", "2028", "2026 a 2028"])
st.metric("Novos casos estimados por ano", f"{int(inca['casos_estimados_por_ano']):,}".replace(",", "."))
st.caption(
    "Estimativa anual do INCA para o estado do Rio de Janeiro, aplicável a cada ano "
    "de 2026 a 2028. A seleção do período não representa valores anuais distintos."
)
st.link_button("Consultar a fonte oficial do INCA", FONTE_INCA)

st.subheader("Acesso ao primeiro tratamento")
st.write(
    "Importe uma tabela agregada do PAINEL-Oncologia, com as faixas de tempo e o "
    "critério territorial identificados. Os indicadores só serão calculados após validar os dados."
)
st.download_button(
    "Baixar modelo de dados de acesso",
    data=pd.DataFrame(columns=COLUNAS_ACESSO).to_csv(index=False).encode("utf-8-sig"),
    file_name="modelo_acesso_painel_oncologia.csv",
    mime="text/csv",
)
arquivo_acesso = st.file_uploader("Arquivo de acesso em CSV", type="csv", key="piloto_acesso")
if arquivo_acesso:
    try:
        tabela = validar_acesso(importar_csv(arquivo_acesso))
        st.dataframe(tabela, hide_index=True, width="stretch")
        anos_disponiveis = sorted(tabela["ano"].unique())
        ano = st.selectbox("Ano dos registros de tratamento", anos_disponiveis)
        resultado = calcular_acesso(tabela, int(ano))
        c1, c2, c3 = st.columns(3)
        c1.metric("Tratamentos com tempo informado", f"{resultado['tratados_com_tempo_conhecido']:,}".replace(",", "."))
        c2.metric("Até 60 dias", "Sem cálculo" if resultado["percentual_ate_60"] is None else f"{resultado['percentual_ate_60']:.1f}%".replace(".", ","))
        c3.metric("Sem informação de tratamento", resultado["sem_informacao"])
        st.caption(
            "O percentual considera apenas os casos tratados com tempo conhecido. "
            f"Referência territorial declarada: {resultado['criterio_territorial']}. "
            "Não representa a cobertura de toda a demanda estimada pelo INCA."
        )
    except (ValueError, KeyError) as exc:
        st.error(str(exc))
else:
    st.info("Nenhum registro do PAINEL-Oncologia foi importado.")

st.subheader("Serviços de oncologia cadastrados")
st.write("Importe registros oficiais do CNES padronizados para o serviço especializado 132, Oncologia.")
st.download_button(
    "Baixar modelo de dados do CNES",
    data=pd.DataFrame(columns=COLUNAS_CNES).to_csv(index=False).encode("utf-8-sig"),
    file_name="modelo_servicos_cnes.csv",
    mime="text/csv",
)
arquivo_cnes = st.file_uploader("Arquivo do CNES em CSV", type="csv", key="piloto_cnes")
if arquivo_cnes:
    try:
        tabela_cnes = validar_cnes(importar_csv(arquivo_cnes))
        competencia = st.selectbox("Competência do CNES", sorted(tabela_cnes["competencia"].unique()))
        indicadores = contar_estabelecimentos(tabela_cnes, competencia)
        col1, col2 = st.columns(2)
        col1.metric("Estabelecimentos com serviço 132", indicadores["estabelecimentos_com_servico_132"])
        col2.metric("Com atendimento SUS declarado", indicadores["estabelecimentos_com_sus_declarado"])
        st.dataframe(tabela_cnes[tabela_cnes["competencia"].eq(competencia)], hide_index=True, width="stretch")
        st.caption(
            "O cadastro de serviços não demonstra quantidade de vagas, equipamentos em operação "
            "ou capacidade efetiva de atendimento."
        )
    except (ValueError, KeyError) as exc:
        st.error(str(exc))
else:
    st.info("Nenhum registro do CNES foi importado.")

st.divider()
st.caption(
    "Os dados do INCA, do PAINEL-Oncologia e do CNES têm coberturas e unidades de "
    "análise diferentes. A apresentação conjunta não estabelece relação causal "
    "nem permite calcular automaticamente déficit de serviços."
)

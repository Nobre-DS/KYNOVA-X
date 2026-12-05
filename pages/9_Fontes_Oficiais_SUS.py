"""Consulta de fontes oficiais complementares para gestores do SUS."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from src.fontes_oficiais_sus import (
    ARQUIVO_CNES_2026, PORTAL_CNES, PORTAL_CNES_ESTABELECIMENTOS,
    PORTAL_PAINEL, PORTAL_PRODUCAO,
    UF_CODIGO, FalhaFonte, consultar_ibge, consultar_cnes_api,
    extrair_servicos_oncologicos_cnes, baixar_cnes_oficial, validar_producao_sus,
)
from src.piloto_rede_sus_rj import COLUNAS_ACESSO, importar_csv, validar_acesso, calcular_acesso

st.title("Fontes oficiais para a gestão do SUS")
st.write(
    "Consulte informações populacionais e de estabelecimentos de saúde, ou importe "
    "dados assistenciais extraídos dos sistemas oficiais. Cada resultado mantém sua fonte e período."
)
st.caption(
    "As estimativas do INCA, a população, os serviços cadastrados e os procedimentos realizados "
    "representam indicadores diferentes. Não são somados entre si."
)

uf = st.selectbox("Unidade da Federação", options=sorted(UF_CODIGO),
                  index=sorted(UF_CODIGO).index("RJ"))

tab_ibge, tab_cnes, tab_acesso, tab_producao = st.tabs(
    ["População do IBGE", "Serviços do CNES", "Acesso ao tratamento", "Produção do SUS"]
)

with tab_ibge:
    st.subheader("População residente estimada")
    st.caption("Fonte: IBGE, tabela SIDRA 6579, variável 9324. População total, sem divisão por sexo.")
    @st.cache_data(ttl=3600, show_spinner=False)
    def obter_ibge(uf_codigo: str):
        return consultar_ibge(uf_codigo)
    if st.button("Consultar IBGE", key="btn_ibge"):
        try:
            st.session_state["ibge_dados"] = (uf, obter_ibge(uf))
        except (FalhaFonte, ValueError) as exc:
            st.error(str(exc))
    if "ibge_dados" in st.session_state and st.session_state["ibge_dados"][0] == uf:
        dados = st.session_state["ibge_dados"][1]
        if not dados.empty:
            periodo = st.selectbox("Ano disponível no IBGE", sorted(dados["Ano"].tolist(), reverse=True))
            registro = dados[dados["Ano"] == periodo].iloc[0]
            st.metric("População total estimada", f"{int(registro['População residente estimada']):,}".replace(",", "."))
            st.dataframe(dados.sort_values("Ano", ascending=False), hide_index=True, width="stretch")
            st.download_button("Baixar população em CSV", data=dados.to_csv(index=False).encode("utf-8-sig"),
                               file_name=f"populacao_ibge_{uf}.csv", mime="text/csv")
            st.caption("A série exibida contém apenas anos retornados pela fonte. Não se estima população de anos ausentes.")
    st.link_button("Consultar a tabela do IBGE", "https://sidra.ibge.gov.br/tabela/6579")

with tab_cnes:
    st.subheader("Serviços e estabelecimentos cadastrados")
    st.write("Há duas opções: consulta rápida dos estabelecimentos ou análise de serviços especializados por arquivo oficial do CNES.")
    st.caption("A consulta rápida usa a API de dados abertos do Ministério da Saúde. O resultado é parcial e não representa o total estadual.")
    if st.button("Consultar estabelecimentos", key="btn_cnes_api"):
        try:
            st.session_state["cnes_api"] = (uf, consultar_cnes_api(uf))
        except FalhaFonte as exc:
            st.error(f"Consulta à API indisponível: {exc} Use o arquivo oficial de serviços especializados abaixo.")
    if "cnes_api" in st.session_state and st.session_state["cnes_api"][0] == uf:
        d = st.session_state["cnes_api"][1]
        st.caption(f"Foram retornadas {len(d)} linhas desta página de consulta. Não corresponde à contagem estadual de serviços oncológicos.")
        st.dataframe(d, hide_index=True, width="stretch")

    st.divider()
    st.subheader("Serviços especializados em oncologia")
    st.write("Utilize a base oficial de serviços especializados para identificar unidades cadastradas com o serviço 132, Oncologia.")
    st.link_button("Baixar arquivo oficial do CNES (2026)", ARQUIVO_CNES_2026)
    st.link_button("Ver catálogo e dicionário do CNES", PORTAL_CNES)
    st.link_button("Consultar estabelecimentos no CNES", PORTAL_CNES_ESTABELECIMENTOS)
    st.caption("O arquivo anual pode ser grande. A importação considera apenas os registros com serviço 132 na UF selecionada.")
    arquivo = st.file_uploader("Arquivo oficial CNES em CSV ou ZIP", type=["csv", "zip"], key="cnes_zip")
    usar_download = st.button("Buscar diretamente o arquivo oficial", key="cnes_download")
    if usar_download or arquivo is not None:
        try:
            if usar_download:
                with st.spinner("Consultando a base pública do CNES"):
                    conteudo = baixar_cnes_oficial()
            else:
                conteudo = arquivo.getvalue()
            resultado = extrair_servicos_oncologicos_cnes(conteudo, uf)
            if resultado.empty:
                st.info("A fonte foi lida, mas não há registros do serviço 132 no recorte selecionado.")
            else:
                competencias = sorted(resultado["competencia"].unique().tolist(), reverse=True)
                competencia = st.selectbox("Competência do cadastro", competencias, key="comp_cnes")
                r = resultado[resultado["competencia"] == competencia].copy()
                c1, c2 = st.columns(2)
                c1.metric("Estabelecimentos com oncologia cadastrada", int(r["cnes"].nunique()))
                c2.metric("Com atendimento SUS declarado", int(r.loc[r["atende_sus"], "cnes"].nunique()))
                tabela = r.rename(columns={"competencia":"Competência", "uf":"UF", "municipio":"Município",
                                            "cnes":"CNES", "nome_fantasia":"Estabelecimento", "atende_sus":"Atende ao SUS"})
                st.dataframe(tabela, hide_index=True, width="stretch")
                st.download_button("Baixar registros CNES", tabela.to_csv(index=False).encode("utf-8-sig"),
                                   file_name=f"cnes_oncologia_{uf}_{competencia}.csv", mime="text/csv")
                st.caption("O cadastro não comprova vagas disponíveis, funcionamento contínuo ou capacidade assistencial efetiva.")
        except (FalhaFonte, ValueError, OSError) as exc:
            st.error(str(exc))

with tab_acesso:
    st.subheader("Tempo até o primeiro tratamento")
    st.caption("Fonte: PAINEL-Oncologia do DATASUS. Integração por importação de um extrato oficial agregado e padronizado.")
    st.link_button("Consultar o PAINEL-Oncologia", PORTAL_PAINEL)
    st.write("Para evitar indicadores incorretos, a importação inicial está limitada a câncer de mama feminina no Rio de Janeiro.")
    modelo = pd.DataFrame(columns=COLUNAS_ACESSO)
    st.download_button("Baixar modelo de importação", modelo.to_csv(index=False).encode("utf-8-sig"),
                       file_name="modelo_painel_oncologia_rj.csv", mime="text/csv")
    arquivo = st.file_uploader("CSV oficial padronizado do PAINEL-Oncologia", type="csv", key="painel_zip")
    if arquivo is not None:
        try:
            dados = validar_acesso(importar_csv(arquivo))
            anos = sorted(dados["ano"].unique().tolist(), reverse=True)
            ano = st.selectbox("Ano dos registros", anos, key="ano_painel")
            if uf != "RJ":
                st.warning("A primeira versão desta análise só aceita dados de residência ou tratamento do RJ. Selecione RJ acima.")
            else:
                resumo = calcular_acesso(dados, ano)
                c1, c2, c3 = st.columns(3)
                c1.metric("Com tempo de tratamento conhecido", resumo["tratados_com_tempo_conhecido"])
                c2.metric("Tratamento até 60 dias", "Sem informação" if resumo["percentual_ate_60"] is None
                          else f"{resumo['percentual_ate_60']:.1f}%".replace(".", ","))
                c3.metric("Sem informação de tratamento", resumo["sem_informacao"])
                st.dataframe(dados[dados["ano"] == ano], hide_index=True, width="stretch")
                st.caption(f"Critério territorial da fonte: {resumo['criterio_territorial']}. O percentual considera apenas casos tratados com tempo conhecido.")
        except (ValueError, KeyError) as exc:
            st.error(f"O arquivo não passou na validação: {exc}")
    else:
        st.info("Nenhuma extração oficial foi importada. A aplicação não utiliza valores de exemplo como indicadores assistenciais.")

with tab_producao:
    st.subheader("Produção ambulatorial e hospitalar")
    st.caption("Fonte: DATASUS, SIA/SUS e SIH/SUS. Importação de dados públicos tabulados, sem informações pessoais.")
    st.link_button("Consultar dados no DATASUS", PORTAL_PRODUCAO)
    cols = ["ano", "uf", "sistema", "procedimento", "quantidade"]
    st.download_button("Baixar modelo de produção", pd.DataFrame(columns=cols).to_csv(index=False).encode("utf-8-sig"),
                       file_name="modelo_producao_sus.csv", mime="text/csv")
    arq = st.file_uploader("Arquivo CSV ou ZIP de produção tabulada", type=["csv", "zip"], key="producao")
    if arq:
        try:
            d = validar_producao_sus(arq.getvalue())
            d = d[d["uf"].str.upper() == uf].copy()
            if d.empty:
                st.info("Nenhum registro foi encontrado para a UF selecionada.")
            else:
                ano = st.selectbox("Ano da produção", sorted(d["ano"].unique().astype(int).tolist(), reverse=True))
                recorte = d[d["ano"] == ano]
                st.metric("Procedimentos informados no arquivo", f"{int(recorte['quantidade'].sum()):,}".replace(",", "."))
                st.dataframe(recorte, hide_index=True, width="stretch")
                st.caption("Quantidade de procedimentos não corresponde ao número de pacientes únicos nem à capacidade instalada.")
        except (FalhaFonte, ValueError) as exc:
            st.error(str(exc))
    else:
        st.info("Importe um extrato oficial do SIA/SUS ou SIH/SUS para visualizar a produção.")

st.divider()
st.caption(
    "O painel informa a origem e o recorte dos dados. Não há previsão automatizada, "
    "diagnóstico de déficit assistencial ou recomendação de investimento sem validação de fontes e métodos."
)

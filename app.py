
import streamlit as st
import pandas as pd
from pathlib import Path


@st.cache_data
def carregar_csv(caminho):
    return pd.read_csv(caminho)


st.set_page_config(
    page_title="KYNOVA-X",
    layout="wide"
)


# Apresentação da plataforma

st.title("KYNOVA-X")

st.subheader(
    "Inteligência de dados para o planejamento da atenção oncológica"
)


# Contexto

st.header("Contexto")

st.write(
    "As informações epidemiológicas e assistenciais estão distribuídas "
    "entre diferentes fontes oficiais, o que dificulta sua consulta "
    "integrada e utilização no planejamento da atenção oncológica."
)


# Finalidade da plataforma

st.header("Finalidade da plataforma")

st.write(
    "A KYNOVA-X foi desenvolvida para organizar e apresentar "
    "informações de fontes oficiais, facilitando a análise de dados "
    "e contribuindo para o planejamento da atenção oncológica no Brasil."
)

st.write(
    "Esta versão utiliza uma seleção de registros das Estimativas "
    "de Câncer 2026 a 2028 do Instituto Nacional de Câncer (INCA). "
    "Os dados apresentados não representam o conjunto completo "
    "das estimativas nacionais."
)


# Fontes e referências

st.header("Fontes e referências")

st.link_button(
    "Instituto Nacional de Câncer (INCA)",
    "https://www.gov.br/inca/pt-br"
)

st.link_button(
    "ODS 3: Saúde e Bem-Estar",
    "https://brasil.un.org/pt-br/sdgs/3"
)


# Estimativas de câncer

st.header("Estimativas de câncer do INCA")

arquivo = Path("data/raw/estimativas_inca_2026_amostra.csv")

if arquivo.exists():
    df = carregar_csv(arquivo)

    st.subheader("Estimativas por sexo")

    if "sexo_selecionado" not in st.session_state:
        st.session_state.sexo_selecionado = "Todos"

    sexo_selecionado = st.selectbox(
        "Selecione o sexo:",
        ["Todos", "Homens", "Mulheres"],
        key="sexo_selecionado"
    )

    if sexo_selecionado == "Todos":
        df_filtrado = df
    else:
        df_filtrado = df[df["sexo"] == sexo_selecionado]

    st.dataframe(
        df_filtrado,
        width="stretch"
    )

else:
    st.warning(
        "O arquivo de estimativas não foi encontrado. "
        "Verifique se está disponível na pasta data/raw."
    )


# Conteúdo institucional do INCA

st.header("Conteúdo institucional do INCA")

arquivo_web = Path("data/raw/conteudo_inca_web.csv")

if arquivo_web.exists():
    df_web = carregar_csv(arquivo_web)

    st.dataframe(
        df_web,
        width="stretch"
    )

else:
    st.warning(
        "O arquivo com o conteúdo institucional do INCA "
        "não foi encontrado na pasta data/raw."
    )


# Importação e exportação de dados

st.header("Importação e exportação de dados")

arquivo_enviado = st.file_uploader(
    "Selecione um arquivo CSV para complementar os dados:",
    type=["csv"]
)

if arquivo_enviado is not None:
    dados_adicionais = pd.read_csv(arquivo_enviado)

    colunas_esperadas = [
        "sexo",
        "localizacao",
        "casos",
        "ano"
    ]

    if all(
        coluna in dados_adicionais.columns
        for coluna in colunas_esperadas
    ):
        dados_adicionais = dados_adicionais[colunas_esperadas]

        if arquivo.exists():
            dados_completos = pd.concat(
                [df, dados_adicionais],
                ignore_index=True
            )

            st.dataframe(
                dados_completos,
                width="stretch"
            )

            st.download_button(
                "Baixar dados em CSV",
                data=dados_completos.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="dados_completos_kynova.csv",
                mime="text/csv"
            )

    else:
        st.warning(
            "O arquivo CSV deve conter as colunas: "
            "sexo, localizacao, casos e ano."
        )

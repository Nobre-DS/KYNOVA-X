"""Painel de consulta e qualidade dos dados oncológicos.

Os resultados representam exclusivamente os registros selecionados para a aplicação.
"""
from pathlib import Path
import pandas as pd
import streamlit as st
from src.indicadores_gerenciais_at import (
    DadosInvalidos, MAX_UPLOAD_BYTES, validar_tabela, ler_upload_csv,
    qualidade_da_amostra, resumo_amostral, frequencia_termos, csv_seguro,
)

RAIZ = Path(__file__).resolve().parents[1]
AMOSTRA = RAIZ / "data" / "raw" / "estimativas_inca_2026_amostra.csv"
TEXTOS = RAIZ / "data" / "raw" / "conteudo_inca_web.csv"

st.title("Planejamento da atenção oncológica")
st.warning("A consulta utiliza dez registros selecionados das estimativas do INCA para 2026 a 2028. "
           "Os dados não representam a incidência nacional completa e não permitem "
           "dimensionar a rede de serviços ou avaliar resultados assistenciais.")
st.caption("Consulte os registros, confira sua qualidade "
           "e explore informações que poderão apoiar o planejamento do SUS.")

@st.cache_data(show_spinner=False)
def carregar_amostra(arquivo: str, modificacao: float) -> pd.DataFrame:
    return pd.read_csv(arquivo)

try:
    brutos = carregar_amostra(str(AMOSTRA), AMOSTRA.stat().st_mtime)
    df = validar_tabela(brutos)
except (OSError, DadosInvalidos, pd.errors.ParserError) as erro:
    st.error(f"Não foi possível carregar os dados: {erro}")
    st.stop()

q = qualidade_da_amostra(brutos)
a, b, c, d = st.columns(4)
a.metric("Registros disponíveis", q["linhas"])
b.metric("Campos preenchidos", f'{q["completude_pct"]:.1f}%')
c.metric("Registros sem lacunas", q["linhas_completas"])
d.metric("Registros duplicados", q["duplicatas"])
st.caption("Os indicadores mostram a qualidade dos registros utilizados e não avaliam o desempenho dos serviços. "
           "Fonte: INCA, estimativas anuais para 2026 a 2028. Registros selecionados.")

aba_exploracao, aba_textos, aba_csv, aba_planejamento = st.tabs([
    "Estimativas selecionadas", "Conteúdo coletado", "Importar dados", "Apoio ao planejamento"
])
with aba_exploracao:
    ano = st.selectbox("Ano identificado nos registros", sorted(df["ano"].unique().tolist()),
                       key="gestao_ano_at")
    sexos = st.multiselect("Sexo", ["Homens", "Mulheres"],
                           default=["Homens", "Mulheres"], key="gestao_sexo_at")
    subset = df[(df["ano"] == ano) & df["sexo"].isin(sexos)]
    st.dataframe(subset, hide_index=True, use_container_width=True)
    if subset.empty:
        st.info("Nenhum registro corresponde aos filtros escolhidos.")
    else:
        resumo = resumo_amostral(subset)
        try:
            import altair as alt
            grafico = (alt.Chart(resumo).mark_bar().encode(
                x=alt.X("casos:Q", title="Casos estimados na seleção"),
                y=alt.Y("localizacao:N", sort="-x", title="Localização do câncer"),
                color=alt.Color("sexo:N", title="Sexo"),
                tooltip=["sexo:N", "localizacao:N", "ano:O", "casos:Q"]
            ).properties(height=370))
            st.altair_chart(grafico, use_container_width=True)
        except ImportError:
            st.bar_chart(resumo.set_index("localizacao")["casos"])
        st.download_button("Baixar dados selecionados", csv_seguro(
            resumo.assign(fonte="INCA, registros selecionados")),
            file_name="kynova_estimativas_selecionadas.csv", mime="text/csv")
        st.info("Os registros permitem realizar comparações descritivas, mas não são suficientes "
                "para definir investimentos ou dimensionar a assistência.")

with aba_textos:
    try:
        textos = pd.read_csv(TEXTOS)
        top = frequencia_termos(textos)
        if top.empty:
            st.info("Não há texto disponível para análise.")
        else:
            st.bar_chart(top.set_index("termo")[["frequencia"]])
            st.dataframe(top, hide_index=True)
            try:
                from wordcloud import WordCloud
                import matplotlib.pyplot as plt
                nuvem = WordCloud(width=900, height=350, background_color="white",
                                  collocations=False).generate_from_frequencies(
                    dict(zip(top["termo"], top["frequencia"])))
                fig, ax = plt.subplots(figsize=(9, 3.5))
                ax.imshow(nuvem, interpolation="bilinear")
                ax.axis("off")
                st.pyplot(fig)
                plt.close(fig)
                st.caption("Termos identificados no conteúdo institucional consultado.")
            except ImportError:
                st.caption("A nuvem de palavras está indisponível. O gráfico de frequência continua disponível. "
                           "Para utilizá-la, instale as bibliotecas opcionais indicadas na documentação.")
        st.caption("Frequência de termos presentes no texto institucional coletado do INCA. "
                   "A frequência dos termos não avalia a qualidade dos resumos produzidos pela IA.")
    except (OSError, pd.errors.ParserError):
        st.warning("Não foi possível carregar o texto coletado.")

with aba_csv:
    st.write("Importe um CSV com as colunas sexo, localizacao, casos e ano. "
             "São aceitos arquivos de até 2 MB e 10 mil registros. "
             "O sistema verifica campos obrigatórios, valores e duplicações.")
    arquivo = st.file_uploader("Selecionar arquivo CSV", type="csv", key="at_upload_gerencial")
    if arquivo:
        try:
            adicionais = ler_upload_csv(arquivo.getvalue())
            st.success(f"Arquivo validado: {len(adicionais)} registros.")
            st.dataframe(adicionais, hide_index=True, use_container_width=True)
            st.download_button("Baixar arquivo validado", csv_seguro(
                adicionais.assign(origem="CSV enviado pelo usuário; não oficial")),
                file_name="kynova_dados_validados.csv", mime="text/csv")
            st.info("Os dados importados são apresentados separadamente e não alteram as estimativas do INCA.")
        except DadosInvalidos as erro:
            st.error(f"O arquivo não pôde ser importado: {erro}")

with aba_planejamento:
    st.subheader("Questões para o planejamento")
    st.dataframe(pd.DataFrame([
        {"Pergunta de gestão": "Quais tipos de câncer merecem análise mais detalhada?",
         "Dados necessários": "INCA e dados populacionais do IBGE", "Situação": "Análise inicial com os registros selecionados"},
        {"Pergunta de gestão": "Qual é o tempo até o primeiro tratamento?",
         "Dados necessários": "Painel-Oncologia (DATASUS)", "Situação": "Fonte ainda não integrada"},
        {"Pergunta de gestão": "A oferta de serviços acompanha a demanda?",
         "Dados necessários": "CNES e registros de produção e agendamento", "Situação": "Fonte ainda não integrada"},
        {"Pergunta de gestão": "Como a demanda poderá evoluir nos próximos anos?",
         "Dados necessários": "Séries históricas e modelos preditivos validados", "Situação": "Análise preditiva ainda não implementada"},
    ]), hide_index=True, use_container_width=True)
    st.caption("O detalhamento dos indicadores, suas metas e limitações está disponível "
               "na documentação técnica do projeto.")

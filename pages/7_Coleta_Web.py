"""Compara a coleta direta de HTML com a renderização por navegador."""
import pandas as pd
import streamlit as st
from src.coleta_web_dinamica_at import (
    executar_coleta_oficial_inca, executar_teste_local, URL_INCA,
    FonteBloqueada,
)

st.title("Coleta de dados da web")
st.info("A coleta original da KYNOVA-X utiliza HTML estático. Esta página permite "
        "comparar o conteúdo antes e depois da execução de JavaScript. "
        "O teste local não comprova que o site do INCA disponibilize dados adicionais dessa forma.")

modo = st.radio("Fonte para consulta", ["Exemplo local de teste",
                                        "Página oficial do INCA"],
                key="coleta_at_modo")
with st.expander("Configuração necessária para executar a coleta"):
    st.code("python -m pip install -r requirements_dinamico_at.txt\n"
            "python -m playwright install chromium", language="bash")

if st.button("Iniciar coleta", type="primary"):
    try:
        with st.spinner("Carregando e analisando a página..."):
            if modo == "Exemplo local de teste":
                resultado = executar_teste_local()
            else:
                resultado = executar_coleta_oficial_inca(URL_INCA)
        c1, c2, c3 = st.columns(3)
        c1.metric("Trechos antes do JavaScript", len(resultado["sem_js"]))
        c2.metric("Trechos após o JavaScript", len(resultado["com_js"]))
        c3.metric("Novos trechos encontrados", len(resultado["novos_apos_js"]))
        if resultado["exemplo_tecnico"]:
            st.info("O exemplo utiliza conteúdo fictício para verificar o funcionamento da coleta.")
        elif resultado["novos_apos_js"]:
            st.success("A página apresentou trechos adicionais após a execução de JavaScript. "
                       "Confira a origem e a relevância dos dados antes de utilizá-los.")
        else:
            st.info("Não foram encontrados trechos adicionais após a execução de JavaScript.")
        st.write("Fonte consultada:", resultado["origem"])
        st.dataframe(pd.DataFrame(resultado["com_js"]), use_container_width=True, hide_index=True)
    except (FonteBloqueada, RuntimeError, OSError, ValueError) as exc:
        st.error(str(exc))
    except Exception:
        st.error("Não foi possível concluir a coleta. Verifique a conexão e as dependências instaladas.")

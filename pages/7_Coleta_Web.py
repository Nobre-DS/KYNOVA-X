"""Compara a coleta direta de HTML com a renderização por navegador."""
import pandas as pd
import streamlit as st
from src.coleta_web_dinamica_at import (
    executar_coleta_oficial_inca, executar_teste_local, URL_INCA,
    FonteBloqueada,
)

st.title("Coleta de dados da web")
st.info("A coleta original utiliza conteúdo HTML disponível na página do INCA. Esta ferramenta compara "
        "o conteúdo inicial com o resultado obtido após o processamento de JavaScript. "
        "O exemplo local verifica o funcionamento do processo, mas não comprova a existência de novos dados no site do INCA.")

modo = st.radio("Fonte para consulta", ["Exemplo local de teste",
                                        "Página oficial do INCA"],
                key="coleta_at_modo")
with st.expander("Configuração da coleta"):
    st.code("python -m pip install -r requirements_dinamico_at.txt\n"
            "python -m playwright install chromium", language="bash")

if st.button("Iniciar coleta", type="primary"):
    try:
        with st.spinner("Consultando a página..."):
            if modo == "Exemplo local de teste":
                resultado = executar_teste_local()
            else:
                resultado = executar_coleta_oficial_inca(URL_INCA)
        c1, c2, c3 = st.columns(3)
        c1.metric("Trechos antes do JavaScript", len(resultado["sem_js"]))
        c2.metric("Trechos após o JavaScript", len(resultado["com_js"]))
        c3.metric("Novos trechos encontrados", len(resultado["novos_apos_js"]))
        if resultado["exemplo_tecnico"]:
            st.info("O exemplo utiliza dados simulados para testar a renderização da página.")
        elif resultado["novos_apos_js"]:
            st.success("A página apresentou trechos adicionais após a execução de JavaScript. "
                       "Verifique a procedência e a pertinência dos dados antes de utilizá-los.")
        else:
            st.info("Não foram encontrados trechos adicionais após a execução de JavaScript.")
        st.write("Página consultada:", resultado["origem"])
        st.dataframe(pd.DataFrame(resultado["com_js"]), use_container_width=True, hide_index=True)
    except (FonteBloqueada, RuntimeError, OSError, ValueError) as exc:
        st.error(str(exc))
    except Exception:
        st.error("Não foi possível concluir a coleta. Verifique a conexão e as dependências instaladas.")

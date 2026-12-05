"""TP5: dashboard com dados oficiais amostrais e sumarização local via FastAPI.

Execução: em terminais distintos, `python -m uvicorn api:app --reload`
e `python -m streamlit run app.py`. Não altera as páginas 1 a 4.
"""
from pathlib import Path
import pandas as pd
import requests
import streamlit as st

from src.validacao_resumo_tp5 import cobertura_fatos, resumo_referencia_da_fonte
from src.sintese_assistida_tp5 import sintetizar_com_rastreabilidade
from src.sintese_editorial_tp5 import referencia_editorial

from src.analise_tp5 import (
    FONTE_INCA, avaliar_saida, auditoria_resumo, carregar_estimativas, carregar_textos,
    fatos_comprovaveis_da_fonte, gerar_insights_amostra, indicadores_qualidade_amostra,
    palavras, textos_elegiveis,
)

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / 'data' / 'raw' / 'estimativas_inca_2026_amostra.csv'
TEXTOS = RAIZ / 'data' / 'raw' / 'conteudo_inca_web.csv'
API_URL = 'http://127.0.0.1:8000/processar_texto'

st.title('Análise de dados e inteligência artificial')
st.caption('Síntese de informações institucionais com o modelo local PTT5-Summ.')
st.info(
    'Os resultados utilizam dez registros selecionados das estimativas do INCA. '
    'Não representam a base nacional completa. A IA resume textos, mas não estima casos ou indica tratamentos.'
)

try:
    df = carregar_estimativas(DADOS)
    coletados = carregar_textos(TEXTOS)
except (FileNotFoundError, pd.errors.ParserError, ValueError) as erro:
    st.error(f'Não foi possível carregar os arquivos esperados: {erro}')
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric('Registros selecionados', len(df))
c2.metric('Registros textuais coletados', len(coletados))
c3.metric('Ano identificado nos registros', ', '.join(map(str, sorted(df['ano'].unique()))))

aba_dados, aba_ia, aba_ciclo = st.tabs(
    ['Estimativas e gráficos', 'Análise de texto com IA', 'Método e fontes']
)

with aba_dados:
    st.subheader('Estimativas de câncer do INCA (2026 a 2028)')
    sexo = st.selectbox('Sexo', ['Todos', 'Homens', 'Mulheres'])
    filtrados = df if sexo == 'Todos' else df[df['sexo'] == sexo]
    st.dataframe(filtrados, use_container_width=True, hide_index=True)
    st.caption(
        'O gráfico reúne os registros selecionados e não representa classificação nacional ou totalização de casos. '
        'A interpretação deve considerar o recorte e as categorias disponíveis.'
    )
    legenda = filtrados.copy()
    legenda['categoria'] = legenda['sexo'] + ' | ' + legenda['localizacao']
    st.bar_chart(legenda.set_index('categoria')[['casos']])
    qualidade = indicadores_qualidade_amostra(DADOS)
    q1, q2, q3 = st.columns(3)
    q1.metric('Registros de origem', qualidade['registros_origem'])
    q2.metric('Registros válidos', qualidade['registros_aptos'])
    q3.metric('Registros excluídos', qualidade['registros_excluidos'])
    st.caption('Os indicadores mostram a qualidade dos dados utilizados e '
               'não constituem avaliação de impacto ou certificação da fonte.')

    st.subheader('Comparação das estimativas')
    st.caption('As comparações consideram somente as categorias disponíveis para cada sexo. '
               'Não representam a classificação nacional, taxas de incidência ou demanda por serviços.')
    for insight in gerar_insights_amostra(filtrados):
        st.markdown('**' + insight['titulo'] + '**')
        st.write(insight['descricao'])
        st.caption('Aplicação ao planejamento: ' + insight['relevancia'])
        st.caption('Limitação: ' + insight['limite'])
    st.info('Os resultados indicam a fonte, a seleção utilizada, '
            'o ano e as limitações da análise. O planejamento dos serviços requer '
            'dados de população, capacidade instalada e acesso ainda não integrados à plataforma.')
    st.caption('Fonte numérica: https://www.gov.br/inca/pt-br/assuntos/cancer/numeros/estimativa/estado-capital/brasil')

    st.subheader('Conteúdo institucional coletado')
    st.dataframe(coletados, use_container_width=True, hide_index=True)
    st.caption(f'Fonte: {FONTE_INCA}')

with aba_ia:
    st.subheader('Resumo de texto com IA')
    st.write(
        'O texto foi extraído de uma publicação institucional do INCA e armazenado em arquivo CSV. '
        'O resumo é gerado pelo modelo de linguagem executado localmente, por meio da API.'
    )
    validos = textos_elegiveis(coletados)
    if validos.empty:
        st.warning('Não há texto coletado com pelo menos 30 caracteres.')
    else:
        opcoes = [f'Registro {i+1} | <{row.tipo}> | {palavras(row.texto)} palavras'
                  for i, row in validos.iterrows()]
        selecao = st.selectbox('Selecione o texto', range(len(opcoes)),
                              format_func=lambda i: opcoes[i])
        trecho = validos.iloc[selecao]['texto']
        with st.form('gerar_resumo_tp5'):
            texto = st.text_area('Texto selecionado', value=trecho,
                                 height=210, max_chars=1500, key=f'fonte_{selecao}')
            if texto.strip() != trecho.strip():
                st.caption('O texto foi alterado. '
                           'Para conferir os dados coletados, utilize também o texto original.')
            editorial_preview = referencia_editorial(texto)
            if editorial_preview['disponivel']:
                st.caption('Texto editorial selecionado: 86 palavras por separação em espaços. '
                           'O contador lexical do dashboard mostra 88 unidades por dividir '
                           '“2026 a 2028” e “sub-registros” em dois termos cada. '
                           'O conteúdo do texto permanece idêntico.')
            enviar = st.form_submit_button('Gerar resumo')
        if enviar:
            if not 30 <= len(texto.strip()) <= 1500:
                st.warning('Insira um texto entre 30 e 1.500 caracteres.')
            else:
                try:
                    with st.spinner('Gerando resumo...'):
                        resposta = requests.post(API_URL, json={'texto': texto.strip()}, timeout=75)
                    resposta.raise_for_status()
                    saida = resposta.json()
                    st.session_state['resultado_tp5'] = saida
                except requests.exceptions.Timeout:
                    st.error('O servidor excedeu o tempo de espera. Confira o FastAPI no terminal.')
                except requests.exceptions.ConnectionError:
                    st.error('FastAPI indisponível. Execute `python -m uvicorn api:app --reload` em outro terminal.')
                except requests.exceptions.HTTPError as erro:
                    codigo = erro.response.status_code if erro.response is not None else '?'
                    st.error(f'A API retornou HTTP {codigo}: {erro}')
                except (ValueError, KeyError) as erro:
                    st.error(f'A resposta recebida não pôde ser interpretada: {erro}')
        saida = st.session_state.get('resultado_tp5')
        if saida and saida.get('texto_original') == texto.strip():
            st.subheader('Resumo gerado pela IA')
            st.write(saida.get('resultado', ''))
            st.caption(f"Modelo: {saida.get('modelo', '?')} | Execução: {saida.get('execucao', '?')} "
                       f"| Tempo de inferência: {saida.get('tempo_segundos', '?')} s")
            # O texto de referência NÃO substitui a geração, nem é apresentado como IA.
            st.subheader('Verificação do resumo')
            resumo_llm = saida.get('resultado', '')
            cobertura = cobertura_fatos(texto, resumo_llm)
            fatores = []
            if not resumo_llm.rstrip().endswith(('.', '!', '?')):
                fatores.append('A saída do modelo termina sem pontuação final e pode estar truncada.')
            if palavras(texto) >= 55 and palavras(resumo_llm) < max(25, round(palavras(texto) * 0.28)):
                fatores.append('A síntese é excessivamente curta para a extensão do texto de origem.')
            if cobertura['total'] >= 3 and cobertura['proporcao'] < 0.5:
                fatores.append('Menos da metade dos marcadores factuais identificados foi preservada.')
            if fatores:
                st.error('O resumo apresentou problemas de completude. '
                         'Confira o texto original antes de utilizá-lo.')
                for fator in fatores:
                    st.write('• ' + fator)
            else:
                st.warning('Nenhum problema formal identificado. A fidelidade do conteúdo '
                           'ainda precisa de revisão humana.')
            if cobertura['total']:
                st.metric('Informações identificadas no resumo',
                          f"{cobertura['preservados']} de {cobertura['total']}")
                st.dataframe(pd.DataFrame([
                    {'Fato identificável no texto-fonte': item['fato'],
                     'Mencionado pela IA': 'Sim' if item['preservado'] else 'Não'}
                    for item in cobertura['itens']
                ]), use_container_width=True, hide_index=True)
            st.caption('A verificação identifica termos específicos, mas não confirma a fidelidade do resumo.')

            # Resultado de consulta supervisionada: NUNCA troca a saida do LLM.
            # Se o usuario colou exatamente o texto editorial previamente selecionado,
            # conserva-se esse texto sem modificar nenhuma palavra.
            editorial = referencia_editorial(texto)
            if editorial['disponivel']:
                st.subheader('Síntese editorial escolhida: NÃO gerada pelo LLM')
                st.write(editorial['texto'])
                st.caption(editorial['proveniencia'])
                st.metric('Palavras do texto editorial', editorial['palavras'])
                st.metric('Marcadores na referência editorial (conferência lexical)',
                          f"{editorial['cobertura']['preservados']} de {editorial['cobertura']['total']}")
                st.info('A referência editorial conserva o texto escolhido, mas NÃO altera '
                        'a cobertura factual nem o controle de qualidade da saída real do PTT5-Summ. '
                        'O texto fornecido aqui foi editado e não constitui nova coleta via web scraping.')
            else:
                assistida = sintetizar_com_rastreabilidade(texto, resumo_llm)
                if assistida['disponivel']:
                    st.subheader('Síntese factual por regras: NÃO gerada pelo LLM')
                    st.write(assistida['texto'])
                    st.caption(assistida['proveniencia'])
                    st.metric('Marcadores preservados na síntese factual por regras',
                              f"{assistida['cobertura']['preservados']} de {assistida['cobertura']['total']}")
                    st.info('Este resultado é uma reconstrução por regras, não uma saída do modelo. '
                            'Não corrige retroativamente a qualidade do LLM.')
                else:
                    st.caption('Síntese factual por regras indisponível para este recorte.')
                referencia = resumo_referencia_da_fonte(texto)
                st.subheader('Referência da fonte: NÃO gerada pelo LLM')
                st.write(referencia['texto'])
                st.caption(referencia['proveniencia'] + '. ' + referencia['metodo'] + '.')
                if not referencia['completo_para_fonte_inca']:
                    st.info('A referência é um extrato literal, não um resumo abstrativo validado.')

            alertas, num_saida = avaliar_saida(texto, saida.get('resultado', ''))
            if any('não' in a.lower() or 'reproduzir' in a.lower() or 'semelhante' in a.lower()
                   for a in alertas):
                for alerta in alertas:
                    st.warning(alerta)
            else:
                for alerta in alertas:
                    st.info(alerta)
            comparacao = pd.DataFrame({'etapa': ['Texto de origem', 'Saída do LLM'],
                                      'palavras': [palavras(texto), num_saida]})
            st.subheader('Extensão do texto original e do resumo')
            st.bar_chart(comparacao.set_index('etapa')[['palavras']])
            st.dataframe(comparacao, hide_index=True, use_container_width=True)
            st.caption('Os dados devem ser conferidos na fonte original. '
                       'Um texto mais curto não é necessariamente mais fiel ou útil.')

            st.subheader('Verificação do conteúdo gerado')
            verificacao = auditoria_resumo(texto, saida.get('resultado', ''))
            if verificacao['estado'] == 'REVISÃO PRIORITÁRIA':
                st.error('Foram identificados possíveis problemas no resumo. Confira os avisos antes de utilizá-lo.')
            else:
                st.warning('O resumo precisa ser conferido com o texto original, mesmo quando não há alertas automáticos.')
            for aviso in verificacao['alertas']:
                st.write('• ' + aviso)
            st.caption('As verificações identificam características formais e '
                       'números não encontrados no texto original, mas não comprovam a precisão do resumo.')
            st.markdown('**Informações identificadas no texto original:**')
            fatos = fatos_comprovaveis_da_fonte(texto)
            if fatos:
                for fato in fatos:
                    st.write('• ' + fato['fato'])
            else:
                st.caption('Nenhuma das expressões metodológicas pré-definidas foi encontrada no texto escolhido.')
            st.caption('Confira as informações na fonte original antes de utilizar o resumo '
                       'em relatórios ou decisões. A ferramenta não oferece orientação clínica.')

with aba_ciclo:
    st.subheader('Etapas do tratamento dos dados')
    st.markdown('''
    **1. Coleta:** extração textual de página oficial do INCA com Requests e Beautiful Soup (TP2).  
    **2. Preparação:** armazenamento em CSV, verificação de colunas, normalização e seleção do trecho.  
    **3. Análise:** filtros, tabela e gráfico dos dez registros selecionados.  
    **4. Modelo e IA:** PTT5-Summ ajustado para sumarização em português, com parâmetros controlados de geração, executado localmente via Transformers e FastAPI; engenharia de prompts foi explorada nas versões anteriores.  
    **5. Comunicação:** resumo retornado no dashboard, métricas textuais e avisos de qualidade.
    ''')
    st.subheader('Critérios de análise e verificação')
    st.write('As comparações se limitam às categorias presentes '
             'nos dez registros selecionados do INCA e são calculadas com Pandas. '
             'As informações metodológicas são obtidas do texto institucional coletado. '
             'A conferência da saída da IA é limitada e exige revisão humana.')
    st.subheader('Aplicação na gestão do SUS')
    st.write(
        'O ODS 3 está relacionado ao uso de dados para o planejamento oncológico. '
        'O ODS 16 está relacionado à transparência e à identificação das fontes. '
        'Esse alinhamento não representa impacto assistencial já medido.'
    )
    st.caption('A integração com CNES, IBGE, SIA/SUS, SIH/SUS e PAINEL-Oncologia está prevista para etapas futuras.')
    st.link_button('Consultar a fonte oficial do INCA', FONTE_INCA)

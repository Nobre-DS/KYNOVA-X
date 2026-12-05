# Project Charter - KYNOVA-X

## 1. Identificação do Projeto

**Nome do projeto:** KYNOVA-X

**Área de aplicação:** Ciência de Dados e Inteligência Artificial aplicada à saúde.

**Finalidade:** Apoio ao planejamento e à gestão da atenção oncológica.

**Fonte inicial de dados:** Estimativas de Câncer 2026–2028 do Instituto Nacional de Câncer (INCA).

## 2. Problema de Negócio

O problema central é a fragmentação de informações epidemiológicas e assistenciais em diferentes bases oficiais de dados, o que dificulta a consulta integrada e a utilização dessas informações no planejamento e na gestão em saúde.

## 3. Objetivo Geral

Desenvolver a KYNOVA-X como uma plataforma de inteligência de dados capaz de reunir, organizar e apresentar informações epidemiológicas e assistenciais provenientes de diferentes fontes oficiais, facilitando consultas e análises que apoiem o planejamento e a gestão da atenção oncológica no Brasil.

## 4. Escopo do Projeto

**Escopo inicial - TP1:**

Desenvolvimento de uma aplicação demonstrativa em Python com Streamlit, utilizando uma amostra das Estimativas de Câncer 2026–2028 do Instituto Nacional de Câncer (INCA).

**Evolução prevista do projeto:**

Integração gradual de informações provenientes do CNES, SIA/SUS, SIH/SUS, IBGE e Painel-Oncologia, permitindo consultas e análises epidemiológicas e assistenciais em um único ambiente.

**Limitação do projeto:**

A KYNOVA-X será uma ferramenta de apoio à análise e ao planejamento da atenção oncológica, não sendo apresentada como um sistema de previsão automática da demanda por tratamentos.

## 5. Stakeholders (Partes Interessadas)

**Stakeholders principais:**

Gestores de saúde pública, profissionais envolvidos no planejamento e na gestão dos serviços de saúde, pesquisadores e epidemiologistas.

**Stakeholders secundários:**

Profissionais da área oncológica, docentes e estudantes interessados em epidemiologia, pesquisa e saúde pública.

## 6. Evolução do Projeto - TP2

Nesta segunda etapa, a aplicação KYNOVA-X foi aprimorada com novas funcionalidades, mantendo o objetivo inicial de facilitar o acesso e a organização de informações relacionadas à atenção oncológica.

As melhorias desenvolvidas foram:

- **Controle de versão:** configuração do Git e criação do repositório KYNOVA-X no GitHub.
- **Interface interativa:** implementação de um filtro por sexo, permitindo consultar separadamente os registros masculinos e femininos das estimativas do INCA.
- **Extração de conteúdo da web:** utilização da biblioteca Beautiful Soup para coletar informações textuais de uma página oficial do INCA, com armazenamento em arquivo CSV.
- **Visualização dos dados extraídos:** apresentação das informações coletadas em uma tabela na aplicação Streamlit.
- **Cache:** implementação do `st.cache_data` para reutilizar os dados carregados dos arquivos CSV.
- **Estado de sessão:** utilização do `st.session_state` para manter a seleção do filtro durante as interações do usuário.
- **Upload e download:** implementação de recursos para enviar arquivos CSV, complementar temporariamente os registros apresentados e baixar os dados combinados.

As funcionalidades foram desenvolvidas utilizando Python e Streamlit, preservando os arquivos e a organização inicial do projeto.

Nesta etapa, a KYNOVA-X continua utilizando as estimativas do INCA como fonte principal. A integração das demais bases oficiais permanece prevista para as próximas fases do desenvolvimento.

**Repositório do projeto:** https://github.com/Nobre-DS/KYNOVA-X

## 7. Evolução do Projeto - TP3

A aplicação ganhou quatro páginas Streamlit (`pages/`) para consultar estimativas, texto extraído, recursos de upload/download e a API. O FastAPI implementou GET `/estimativas` e POST `/estimativas` para registros adicionais; estes são armazenados separadamente dos dados oficiais. Requests e Beautiful Soup permaneceram suficientes para coletar o texto da página institucional do INCA, sem Selenium. A utilização de LLMs foi planejada, mas não implementada nessa etapa.


## 8. Evolução do Projeto - TP4 (verificada em 20/11/2026)

- Modelo: `google/flan-t5-small`, baixado da Hugging Face e executado localmente em CPU com Transformers e PyTorch; ambiente macOS ARM64, Python 3.11.9.
- Backend: rota `POST /processar_texto`, incorporada ao `api.py` existente por `APIRouter`, com validação Pydantic e respostas estruturadas.
- Evidências do TP4: HTTP 200 com JSON contendo a saída, HTTP 422 para entrada curta, sete testes automatizados simulados aprovados, inferência média de 1,345 s e RAM ao final de 570,1 MB na medição documentada.
- Limitação real: o modelo repetiu a instrução e parte do texto; o sucesso HTTP não atesta boa sumarização. Cenários 503/504/500 foram avaliados em testes simulados.

## 9. Consolidação do TP5 (execução local verificada em 20/11/2026)

### 9.1. Proposta e justificativa de negócio

**Problema preservado:** informações epidemiológicas e textuais estão dispersas e podem demandar consultas separadas por gestores e pesquisadores. A KYNOVA-X organiza uma amostra rastreável de dados do INCA e permite visualizar o conteúdo textual coletado e solicitar uma síntese em interface única. Não se afirma que a aplicação substitui bases completas nem que produza decisões assistenciais automáticas.

**Opção selecionada:** Opção 2 - automação de sumarização de textos usando LLM local; as opções de memória conversacional e agentes inteligentes não foram implementadas porque o enunciado exige somente uma.

**Como o prompt engineering agrega valor:** entrada baseada em conteúdo previamente extraído da fonte; instruções em português delimitam escopo, formato e vedam acréscimo de números e recomendações clínicas. A resposta é apresentada com a origem, a duração e avisos quando o texto reproduz a instrução ou não diminui de extensão. A fidelidade factual continua exigindo revisão humana.

### 9.2. Entregas e responsabilidades

| Entrega | Evidência e localização | Situação |
|---|---|---|
| Dados tabulares | `data/raw/estimativas_inca_2026_amostra.csv` (10 linhas) | Existente TP1 |
| Extração textual | `data/raw/conteudo_inca_web.csv` (2 linhas), `src/extrair_inca.py` | Existente TP2 |
| API com estimativas | `api.py`, GET e POST `/estimativas` | Existente TP3 |
| LLM local | `llm_local.py`, `rotas_llm.py`, POST `/processar_texto` | Testado TP4 |
| Dashboard com IA | `pages/5_Dashboard_IA.py`, `src/analise_tp5.py` | Executado localmente no Streamlit: tabela, gráfico e sumarização via FastAPI |
| Testes/documentação | `tests/test_analise_tp5.py`, `tests/test_rotas_llm.py` e artefatos TDSP | 14 testes automatizados aprovados, com 1 aviso de depreciação; evidências registradas em capturas locais |

**Responsável pelo projeto:** estudante autora da KYNOVA-X. **Usuários de interesse:** gestores, pesquisadores, docentes e estudantes, em cenário demonstrativo.

### 9.3. Ciclo TDSP e correspondência com Ciência de Dados

1. **Entendimento do negócio:** melhorar organização e consulta de informações relacionadas ao planejamento oncológico.
2. **Aquisição e entendimento:** amostra tabular selecionada da publicação oficial do INCA e coleta textual via Requests/Beautiful Soup; registrar proveniência e limitações.
3. **Preparação:** CSVs com esquema explícito, leitura via Pandas, verificação de colunas, tipos numéricos e remoção de entradas inválidas para visualização.
4. **Modelagem:** geração de texto com FLAN-T5-small local e prompt restritivo, sem fornecer ao LLM a tarefa de calcular casos ou inferir decisões clínicas.
5. **Avaliação:** testes de esquema, execução local, avaliação humana da fidelidade, avisos sobre ecos do prompt, gráficos e rotas com HTTP apropriado.
6. **Operacionalização/comunicação:** painel Streamlit, FastAPI, README, versionamento Git e relatório acadêmico. Não há hospedagem pública ou operação em produção.

### 9.4. Indicadores de acompanhamento (sem metas de impacto inventadas)

- Quantidade de registros amostrais exibidos e quantidade de textos coletados.
- Tempo de inferência da API e sucesso/falha das requisições.
- Contagem de palavras antes/depois da síntese, exclusivamente como métrica de extensão.
- Frequência de alertas heurísticos de eco/reprodução (não corresponde a índice de acurácia).
- Comprovação da rastreabilidade dos dados e separação de registros não oficiais.

### 9.5. ESG e ODS - alinhamento sem extrapolações

**E (ambiental):** a versão atual não mede emissões, recursos nem impactos ambientais. **S (social):** organização de informações relacionadas à saúde pública; alinhamento conceitual ao ODS 3 (Saúde e Bem-Estar). **G (governança):** transparência sobre proveniência, limitações, respostas de IA e distinção entre registros oficiais e testes; relação conceitual com o ODS 16 (instituições eficazes e responsáveis). A aplicação não foi testada para impacto causal em saúde ou pontuação ESG institucional.

### 9.6. Riscos, premissas e limites

- Fonte tabular reduzida (10 linhas), texto web reduzido (2 linhas, somente 1 elegível para resumo no limite atual); não atende ainda a processamento real de grandes volumes.
- Uma saída de LLM não deve ser interpretada como resumo correto sem confrontação com a fonte.
- Requisição ocorre em `localhost`, após download do modelo. O processamento não envia o conteúdo para API online, mas a validação offline requer teste específico se for alegada.
- Não combinar registros enviados pelos usuários com estatísticas oficiais sem identificar sua procedência.
- A página TP5 foi aberta e testada no Mac em 20/11/2026: exibiu dez registros tabulares, dois registros textuais, gráficos e o resultado do LLM local. Na captura, o texto de origem tinha 86 palavras e a saída 46; o resultado ainda reproduziu instruções de sumarização, portanto **não** se atestou qualidade semântica satisfatória. A redução de palavras não demonstra precisão.
- Após ajuste local de compatibilidade das bibliotecas (NumPy 2.2.6 e Pandas 2.2.3), a interface carregou sem o erro anterior do PyArrow. A correção deverá ser registrada no arquivo de dependências.
- A execução offline, a escala em grandes volumes e impacto assistencial/ESG não foram avaliados; não devem ser alegados.

**Referências:** INCA (Estimativas 2026-2028); Nações Unidas (ODS 3 e 16); Hugging Face (modelo FLAN-T5-small); código em https://github.com/Nobre-DS/KYNOVA-X; uso do ChatGPT (OpenAI) como ferramenta de apoio ao desenvolvimento, mediante validação do usuário.

---

## 10. Adendo de consolidação do Assessment (05/12/2026)

**Este adendo atualiza o estado corrente do projeto. Referências anteriores a FLAN-T5-small, 14 testes e publicação pendente descrevem etapas históricas do TP4/TP5, não o estado final da versão AT.**

### 10.1. Produto final, escopo e entrega

KYNOVA-X é um **protótipo local de apoio informacional** à organização de estimativas oncológicas do INCA. Integra cinco páginas do Streamlit, gráficos descritivos, filtros, dados tabulares e textuais, serviço FastAPI e sumarização com modelo local de linguagem. Mantém o compromisso com o pilar **S (social)** do ESG e o **ODS 3 (Saúde e Bem-Estar)**, complementado pela governança de dados e rastreabilidade (ODS 16). Não mede impacto real em saúde, não prevê a demanda por tratamento e não possui validação para decisões clínicas.

### 10.2. LLM vigente e engenharia de prompts

O protótipo TP4 utilizou `google/flan-t5-small` com instruções explícitas de formato e restrição factual, mas a geração em português apresentou eco, omissões e truncamento. A versão final do TP5 migrou para `recogna-nlp/ptt5-base-summ`, especializado em sumarização em português. O desenvolvimento comparou instruções, limites de tokens, tempo e cobertura informativa. A interface distingue três resultados: **saída real do LLM**, **síntese determinística por regras** e **síntese editorial de referência**, cada qual identificado segundo sua origem. O PTT5-Summ apresentou **4 de 7 marcadores** em um teste com texto oficial do INCA; 7/7 corresponde somente às sínteses não geradas pelo LLM. Esta diferença é preservada como controle de integridade acadêmica.

### 10.3. Indicadores e metas realistas

| Indicador | Evidência observada | Meta para aprimoramento / interpretação |
|---|---|---|
| Escopo tabular | 10 registros selecionados | Manter 100% de transparência sobre o recorte e origem da amostra. |
| Textos web | 2 registros textuais, 1 elegível para demonstração de resumo | Expandir para vários textos com data, URL e método de extração documentados. |
| Testes automatizados | 47 testes aprovados, 1 aviso, conforme capturas locais anteriores | Reexecutar testes após integração do AT; nenhuma regressão conhecida. |
| Cobertura de marcadores do LLM | 4/7 em ensaio ilustrativo | Meta de pelo menos 6/7 em conjunto representativo de textos, ainda **não alcançada**. |
| Avaliação de fidelidade | Revisão humana indispensável | Definir protocolo com avaliação cega antes de uso em rotina de planejamento. |
| Tempo de inferência | Exemplos locais de aproximadamente 5,9 a 8,5 s | Monitorar latência por texto e plataforma; desempenho não generalizável. |
| Indicador ESG/ODS | Alinhamento conceitual; nenhuma causalidade medida | Definir indicadores assistenciais somente com dados de oferta, acesso e população adequados. |

### 10.4. Reprodutibilidade, responsáveis e restrições

Código versionado em `https://github.com/Nobre-DS/KYNOVA-X`, com Git e fluxo multipágina; avaliação executável localmente pelo guia `README_AT_EXECUCAO.md`. Ambiente demonstrado em Python 3.11/macOS ARM64; o modelo PTT5 requer download separado de pesos de aproximadamente 900 MB; a incompatibilidade real de Protobuf foi resolvida com `protobuf==7.36.1`. A hospedagem pública não foi validada, pois o backend FastAPI e o modelo local exigem infraestrutura dedicada. Responsável: estudante autora; uso de ChatGPT/OpenAI como apoio à redação, à documentação e à revisão de código, com verificação humana obrigatória.

**Documentos associados:** `docs/data_summary_report.md` (versão AT), `docs/CRISP_DM_AT.md`, `docs/MATRIZ_RUBRICA_AT.md` e `README_AT_EXECUCAO.md`.

## 11. Perspectiva de evolução - Inteligência preditiva aplicada à gestão oncológica

Como evolução futura, a KYNOVA-X pretende integrar dados epidemiológicos, assistenciais e populacionais para desenvolver modelos preditivos capazes de identificar tendências da demanda oncológica e projetar necessidades de atendimento. A proposta inclui análises da capacidade instalada, da produção assistencial e do acesso aos serviços, utilizando fontes oficiais como INCA, CNES, DATASUS e IBGE. Essas funcionalidades dependerão da integração de novas bases, da disponibilidade de séries históricas e da validação dos modelos, não fazendo parte da implementação atual. Essa evolução busca ampliar o potencial da plataforma como instrumento de apoio ao planejamento e à tomada de decisão gerencial, em alinhamento ao ODS 3.

<!-- KYNOVA_PUBLICO_SUS_AT_INICIO -->
## Público-alvo definido para o Assessment

A KYNOVA-X tem como público-alvo exclusivo os gestores do Sistema Único de Saúde (SUS), nas esferas federal, estadual e municipal, com atribuições de planejamento, organização, monitoramento e avaliação da atenção oncológica.

A plataforma busca facilitar a consulta e a interpretação de informações epidemiológicas oficiais que possam subsidiar o planejamento da rede pública de atenção oncológica. No estágio atual, apresenta um recorte selecionado das estimativas do INCA e recursos de análise textual; não realiza dimensionamento de serviços nem oferece recomendações automáticas de alocação de recursos.

A integração de dados populacionais e assistenciais, indicadores de acesso e capacidade instalada e análises preditivas constitui uma perspectiva de evolução. Essas funcionalidades dependem de novas fontes, de validação metodológica e da avaliação de gestores do SUS antes de qualquer utilização na tomada de decisão.

As menções a outros públicos nas seções históricas dos TPs registram as etapas anteriores do desenvolvimento e não alteram o público-alvo exclusivo estabelecido para o Assessment.
<!-- KYNOVA_PUBLICO_SUS_AT_FIM -->

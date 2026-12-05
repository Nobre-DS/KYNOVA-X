# CRISP-DM - Consolidação metodológica do Assessment KYNOVA-X

## 1. Entendimento do negócio

**Problema:** a consulta a informações epidemiológicas oncológicas e materiais explicativos oficiais envolve fontes e formatos distintos. Gestores, estudantes e pesquisadores podem precisar de uma interface demonstrativa para explorar registros e documentação, preservando origem e limites. **Pilar ESG predominante: Social** (informação para saúde pública); a governança informacional é uma dimensão complementar. **ODS principal: ODS 3**, com referência secundária ao ODS 16.

**Objetivo implementado:** organizar uma amostra oficial selecionada, apresentar gráficos descritivos e permitir a solicitação de resumo textual via modelo local. A KYNOVA-X não dimensiona a rede, não prevê demanda assistencial nem comprova impacto em saúde.

**Critérios observáveis:** 10 registros tabulares exibidos, 2 registros textuais coletados, rotas API respondendo, testes automatizados, fonte e limites acessíveis na interface. **Metas para evolução** (não resultados alcançados): preservar ao menos 6/7 marcadores textuais no resumo do LLM em ensaios controlados; manter 100% das referências de origem nos indicadores; alcançar revisão factual humana satisfatória em amostra maior e previamente definida.

## 2. Entendimento dos dados

**Tabulares:** `data/raw/estimativas_inca_2026_amostra.csv`, 10 registros de estimativas selecionadas (sexo, localização, casos, ano). Os números não representam uma base nacional exaustiva. **Textuais:** `data/raw/conteudo_inca_web.csv`, 2 entradas obtidas por Requests e Beautiful Soup em página oficial do INCA, uma das quais elegível para a demonstração de sumarização. **Coleta:** o web scraping demonstrado é de conteúdo HTML de página estática, não de uma aplicação dinâmica renderizada em JavaScript. **Dados adicionais:** a aplicação admite arquivos CSV enviados pelo usuário, mantidos como dados externos/demonstrativos.

## 3. Preparação dos dados

Armazenamento em CSV, verificação de colunas e tipos, seleção de registros aptos, filtros por sexo, organização de campos de origem e texto. O carregamento usa Pandas, com cache e estado de sessão em páginas Streamlit. Dados importados pelo usuário não são confundidos com os valores oficiais sem identificação de procedência.

## 4. Modelagem

Análises descritivas determinísticas com Pandas e gráficos no Streamlit; para linguagem natural, rota `POST /processar_texto` em FastAPI/Pydantic. A primeira experiência utilizou `google/flan-t5-small` e prompts delimitados; o TP5 passou a `recogna-nlp/ptt5-base-summ`, com inferência em português e pesos baixados localmente. O painel distingue: texto real gerado pelo LLM; síntese extrativa/estruturada por regras; texto de referência editorial revisado com apoio de IA.

## 5. Avaliação

Testes de validação, HTTP, rotas, estrutura e heurísticas. O último registro apresentado pela autora foi de **47 testes aprovados e 1 aviso** no ambiente macOS; não é um resultado reexecutado neste documento. O PTT5-Summ mostrou cobertura lexical parcial, em um ensaio 4/7 marcadores; a síntese por regras e a referência editorial apresentaram 7/7, mas **não são saídas do LLM**. Contagem lexical não equivale a qualidade semântica. Não foram aferidos indicadores de impacto real em atendimento, prevenção ou gestão hospitalar.

## 6. Implantação e comunicação

Repositório público GitHub, documentação de rotas `/docs`, painel multipágina, artefatos TDSP, instruções de instalação local, restrição de dados pessoais e arquivo PDF de links para o Moodle. Sem hospedagem pública validada em razão da arquitetura com FastAPI e modelo local relativamente pesado. A apresentação em aula ou em gravação deve mostrar o ciclo de dados, a execução e as limitações.

## Correspondência com TDSP

- Entendimento do negócio = Project Charter.
- Aquisição/entendimento dos dados = Data Summary Report e fontes originais.
- Modelagem e engenharia = módulos `src/`, FastAPI, Streamlit e LLM.
- Avaliação = `tests/`, indicadores e validação humana.
- Implantação/comunicação = README AT, GitHub, PDF de links e apresentação.

## Referências

INCA (2026), *Estimativas de Câncer 2026–2028*; Nações Unidas, ODS 3 e 16; Hugging Face, `recogna-nlp/ptt5-base-summ`; documentação do repositório KYNOVA-X; OpenAI/ChatGPT, auxílio com redação, revisão de código e estruturação documental, sujeito a validação.

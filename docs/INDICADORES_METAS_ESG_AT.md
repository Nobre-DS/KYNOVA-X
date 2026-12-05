# KYNOVA-X — Indicadores mensuráveis, metas e aplicação gerencial (AT)

**Escopo:** complemento acadêmico. O protótipo usa apenas dez registros tabulares selecionados e dois registros textuais do INCA. Não há indicadores de produção, oferta, acesso ou resultado clínico coletados até esta etapa.

## 1. Linha de base verificável — amostra selecionada

A verificação executada sobre `data/raw/estimativas_inca_2026_amostra.csv` registrou:

| Indicador | Definição | Valor conferido na amostra | Interpretação |
|---|---|---:|---|
| Registros tabulares | Quantidade de linhas no CSV | 10 | Quantidade do recorte, NÃO casos totais nacionais |
| Completude | Registros sem campos obrigatórios ausentes ÷ 10 × 100 | 100% (10/10) | Qualidade de preenchimento das quatro colunas obrigatórias |
| Duplicatas exatas | Linhas repetidas integralmente no CSV | 0 | Não exclui outras inconsistências ou duplicidade epidemiológica |
| Colunas essenciais disponíveis | `sexo`, `localizacao`, `casos`, `ano` | 4/4 | Esquema mínimo do protótipo |
| Registros textuais | Linhas do CSV de scraping | 2 | Uma linha de título e uma de parágrafo; NÃO base textual exaustiva |

**Não interpretar:** a soma dos casos das categorias da amostra não corresponde à incidência total do Brasil. Não há dados populacionais nem da rede assistencial para calcular indicadores de impacto real.

## 2. Metas técnicas e medidas de acompanhamento

| Objetivo de qualidade | Indicador e fórmula | Meta proposta | Situação | Ação gerencial/técnica associada |
|---|---|---|---|---|
| Completar campos obrigatórios | Registros completos / registros avaliados × 100 | ≥95% | 100% na amostra de 10 registros | Sinalizar arquivos incompletos antes da visualização |
| Evitar inconsistência de esquema | Uploads com esquema válido / uploads avaliados × 100 | 100% dos uploads aceitos aderentes ao esquema | Testes automatizados; validar na UI do Mac | Rejeitar upload inválido com mensagem explicativa |
| Preservar proveniência | Dados de usuário apresentados como oficiais após importação | 0 ocorrências | Implementado na nova página, a testar localmente | Não concatenar CSV enviado com amostra oficial |
| Melhorar reprodutibilidade | Execução dos testes / execução bem-sucedida em máquina limpa | Execução sem erro | 47 testes históricos aprovados; suíte complementar ainda precisa ser executada no Mac | Repetir instruções do `README_AT_EXECUCAO.md` |
| Verificar resumo por IA | Cobertura de marcadores de origem encontrados na saída | ≥6/7 como meta exploratória | 4/7 no ensaio documentado do LLM; 7/7 das sínteses não LLM | Revisão humana; comparação com baseline determinístico |

As metas acima são **propostas técnicas**, não comprovação de impacto clínico. Resultados futuros devem ser coletados antes de alegar cumprimento das metas.

## 3. Matriz de evolução para indicadores assistenciais

| Dimensão | Indicador futuro | Fonte potencial | Exemplo de decisão (não automatizada) |
|---|---|---|---|
| Perfil epidemiológico | Incidência estimada por localização e território | INCA + IBGE | Selecionar regiões para estudo aprofundado |
| Acesso | Proporção com primeiro tratamento até 60 dias | PAINEL-Oncologia | Avaliar fluxos de regulação e tempo até tratamento |
| Oferta | Serviços/equipamentos cadastrados e capacidade real | CNES + unidades | Planejar investigações sobre insuficiência operacional |
| Produção | Procedimentos realizados por período | SIA/SUS, SIH/SUS | Comparar produção e demanda em base temporal compatível |
| Operações | Solicitações pendentes e capacidade de agenda | Dados internos autorizados | Avaliar pontos de espera e reprogramação |
| Predição | Erro de previsão em série temporal retida | Série histórica validada | Dimensionar necessidade futura, com incerteza quantificada |

**Condição:** CNES, IBGE, DATASUS e PAINEL-Oncologia ainda não foram integrados. Nenhum modelo preditivo foi treinado ou validado. A arquitetura deve preservar unidade de análise, período, origem e qualidade de cada fonte.

## 4. ESG e ODS — limites honestos

- **Social (S), ODS 3:** acesso mais organizado a dados oncológicos e possibilidade futura de avaliar necessidades. Efeitos no tempo de acesso, filas, morbidade ou mortalidade **não medidos**.
- **Governança (G), ODS 16 (relação conceitual):** transparência de origem, validação de upload, divulgação das limitações e da qualidade da sumarização do LLM.
- **Ambiental (E):** não existem métricas ambientais na versão atual. Não atribuir contribuição ambiental não verificada.

## 5. Protocolo de validação

Cada indicador futuro terá: definição operacional, numerador, denominador, fonte, data de atualização, recorte, possíveis vieses, linha de base e responsável pela revisão. A aplicação pode sinalizar uma hipótese, mas não toma decisões clínicas nem recomenda distribuição automática de recursos.

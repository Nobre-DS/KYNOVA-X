# Evidências complementares e pendências remanescentes - Assessment KYNOVA-X

**Situação deste pacote:** arquivos produzidos como complemento local, **não publicados automaticamente** no GitHub. Revisar resultados no Mac e publicar somente após testes.

## Aula de 03/12/2026 - registro conferido na transcrição

O professor Renan destacou a continuidade de Project Charter/Data Summary Report; o ciclo coleta → análise → visualização → LLM; o contraste entre modelo e *baseline* determinístico; métricas de avaliação; rastreabilidade das fontes; barreiras em código e revisão humana para operações sensíveis. O professor indicou apresentação como etapa distinta e extensão do prazo do projeto para domingo. A aula **não torna obrigatório** substituir o resumo por agente e não exige modelo preditivo.

## Correspondência com os pontos questionados

| Item da rubrica | Complemento preparado | Evidência real possível | Limitação atual |
|---|---|---|---|
| 1, 3 — insights ESG/ODS e problema de negócio | Painel gerencial, descrição de decisão apoiada, qualidade de dados | Qualidade e completude verificadas nos dez registros | Não prova impacto assistencial/ESG causal ou benefício operacional |
| 4 — metas específicas mensuráveis | `docs/INDICADORES_METAS_ESG_AT.md` | 10/10 registros completos, 0 duplicatas exatas; metas de validação | Objetivos de impacto ainda não possuem série histórica/base assistencial |
| 5, 13 — reprodutibilidade | Instalação atual documentada e testes novos | Rodar suíte completa no Mac; ensaio em venv limpo ainda necessário | Ambiente externo independente ainda não testado |
| 6 — exploração visual | `pages/6_Planejamento_Gerencial_AT.py` | Gráfico de barras com tooltip, filtros, contagem textual, nuvem opcional de palavras e CSV | Continua recorte pequeno; não há inferência estatística populacional |
| 7 — estado/cache | Página nova usa `st.cache_data`, novos filtros e estado de sessão | Mostrar no Streamlit | Desempenho não medido quantitativamente |
| 8 — upload/download robusto | `src/indicadores_gerenciais_at.py` e página nova | Validações de campos, faixa numérica, tamanho, duplicatas, CSV exportado seguro | Necessita uso real na interface antes de declarar demonstrado |
| 12 — páginas web dinâmicas | `src/coleta_web_dinamica_at.py` e `pages/7_Coleta_Dinamica_AT.py` | Teste local sintético JS; coleta oficial apenas com autorização robots.txt e resultado verificável | **Não equivale a evidência de dados novos em fonte oficial dinâmica** se a página não acrescentar elementos após JS |
| 17 — LLM eficiente | Mantida auditoria real do TP5 e baseline existente | Comparar explicitamente 4/7 (LLM) × 7/7 (regras/editorial) | Qualidade não é automaticamente suficiente para decisões |
| 19 — TDSP | Preservados os documentos versionados; nova matriz de KPIs | Documentação suplementar a incorporar no GitHub | Não alterar histórico/afirmar execução de fases novas sem teste |

## Conclusão

As melhorias elevam a qualidade demonstrativa e evidenciável do protótipo sem criar previsões, novos números assistenciais ou impactos ESG fictícios. O professor é o responsável pela avaliação binária final. Se não houver evidência em página pública dinâmica e uma instalação externa, esses critérios **devem continuar com ressalva**.

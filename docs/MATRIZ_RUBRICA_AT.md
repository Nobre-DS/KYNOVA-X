# Assessment - Auditoria dos itens da rubrica (20 entradas; um item duplicado)

**Evidência institucional recebida:** na rubrica do TP5 avaliada pelo professor Renan Silva Santos, em 27/11/2026, os oito itens foram assinalados como "Demonstrou o item de rubrica". Isso comprova o resultado do TP5, **não** a aprovação antecipada dos critérios adicionais do AT.

**Estados:** FAVORÁVEL = há evidência objetiva de demonstração; RESSALVA = evidência parcial ou validação necessária; NÃO COMPROVADO = requisito específico não demonstrado. Esses estados não são uma nota do professor nem garantem aprovação.

| # | Critério da rubrica (síntese fiel) | Situação | Evidência / risco |
|---|---|---|---|
| 1 | Dados de APIs/web scraping para insights ESG/ODS | RESSALVA | Scraping INCA + Pandas; contexto ESG/ODS é conceitual e amostra pequena. |
| 2 | Ciclo completo com rigor e narrativa | FAVORÁVEL | Fonte, CSV, Pandas, gráficos, API, LLM, auditoria e documentos CRISP-DM/TDSP. |
| 3 | Solução do problema de negócio e impacto ESG/ODS | RESSALVA | Potencial apoio informacional; impacto real não aferido. |
| 4 | Metas e KPIs de sucesso mensuráveis | RESSALVA | Métricas técnicas existem; metas de resultado formalizadas no AT como prospectivas. |
| 5 | Git e ambiente reproduzível / deploy | RESSALVA | Repositório público; reproduzir instalação com requirements AT e download do modelo no avaliador. |
| 6 | Dados e gráficos dinâmicos, como nuvens/estatísticas | FAVORÁVEL | Tabelas, gráficos e filtros demonstrados; nuvem de palavras não foi necessária ao protótipo. |
| 7 | Cache e session_state | FAVORÁVEL | Recursos documentados e incorporados às páginas da aplicação. |
| 8 | Upload/download robustos | RESSALVA | Recursos de CSV documentados no TP2; exigir demonstração na versão final. |
| 9 | Navegação multipágina | FAVORÁVEL | Menu do Streamlit + páginas de dados/API/IA. |
| 10 | API FastAPI complexa, rotas e compatibilidade | FAVORÁVEL | GET/POST `/estimativas`; POST `/processar_texto`; `/docs`. |
| 11 | API FastAPI complexa (repetição literal do critério 10) | FAVORÁVEL | Mesma evidência, sem criar uma segunda API desnecessariamente. |
| 12 | Scraping ético de páginas web dinâmicas | NÃO COMPROVADO | Requests + Beautiful Soup em página estática; não alegar scraping de JS ou páginas dinâmicas. |
| 13 | Integração LLM local, ambiente/hardware documentados | RESSALVA | Mac/ARM64 Python 3.11, transformers, torch e correção Protobuf documentados; validação em outra máquina pendente. |
| 14 | Response Models do FastAPI | FAVORÁVEL | `response_model=TextoSaida` em `rotas_llm.py`, validação Pydantic. |
| 15 | HTTP errors robustos | FAVORÁVEL | 422 em entrada inválida; 503/504/500 em exceções apropriadas; cenários simulados testados. |
| 16 | Escolha do LLM justificada (desempenho/custo/acesso) | FAVORÁVEL | TP4 FLAN-T5-small -> TP5 PTT5-Summ, local/sem chave, desempenho e limitações. |
| 17 | LLM eficiente e pertinente à proposta | RESSALVA | Integração real funciona, mas resumo PTT5-Summ mostrou omissões; não confundir com sínteses por regras. |
| 18 | Dashboard claro e organizado | FAVORÁVEL | Guias com filtros, gráficos, resultado IA e avisos. |
| 19 | Artefatos TDSP completos e atualizados | RESSALVA | Project Charter e Data Summary Report finalizados neste pacote; precisam ser publicados no GitHub. |
| 20 | Interface intuitiva e fluida | FAVORÁVEL | Navegação e botão de geração observados em testes locais. |

## Prioridades para o AT

1. Adicionar e publicar `requirements_at.txt`, `README_AT_EXECUCAO.md`, documentação CRISP-DM e os dois artefatos TDSP atualizados; conferir `git status` e `git push`.
2. Executar instalação e teste novamente no Mac após mesclar os arquivos, para registrar reprodutibilidade com o novo manifesto.
3. Mostrar upload/download e cache/estado durante apresentação para que itens 7 e 8 sejam inequivocamente demonstrados.
4. Não declarar web scraping dinâmico, hospedagem pública, ganho ESG medido nem precisão validada da saída LLM sem ensaios específicos.

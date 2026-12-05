# KYNOVA-X — complemento AT para critérios com ressalvas

**Objetivo:** ampliar evidências gerenciais e qualidade da coleta/importação, preservando os cinco TPs (sem substituir `app.py`, `api.py`, `llm_local.py`, `requirements.txt` ou as páginas 1 a 5).

## 1. Conteúdo dos arquivos

- `pages/6_Planejamento_Gerencial_AT.py`: nova página com qualidade mensurável, gráficos e comparações amostrais, importação CSV validada e matriz de decisões futuras.
- `src/indicadores_gerenciais_at.py`: funções testáveis de validação de esquema/valores, limites, qualidade de dados, contagem textual e exportação segura.
- `tests/test_indicadores_gerenciais_at.py`: testes das funções.
- `pages/7_Coleta_Dinamica_AT.py`, `src/coleta_web_dinamica_at.py`, `src/dinamica_exemplo_at.html`: experimento **opcional e isolado** de HTML renderizado com JavaScript.
- `tests/test_coleta_web_dinamica_at.py`: testes de extração, segurança de URL e exemplo sintético.
- `requirements_dinamico_at.txt`: dependência OPCIONAL (Playwright). Não modifica o ambiente principal.
- `requirements_visuais_at.txt`: dependências OPCIONAIS da nuvem de palavras, mantendo o gráfico de barras como alternativa.
- `docs/INDICADORES_METAS_ESG_AT.md`: matriz de indicadores, metas propostas, resultados medidos na amostra e perspectiva assistencial.
- `docs/EVIDENCIAS_COMPLEMENTARES_RUBRICA_AT.md`: mapeamento dos itens e transparência das limitações.

## 2. Como inserir no repositório local (Mac)

No VS Code, com o terminal já aberto na pasta `projeto_cancer`, e após baixar este ZIP em Downloads:

```bash
unzip -n ~/Downloads/KYNOVA_X_AT_PENDENCIAS_IMPLEMENTADAS.zip -d .
```

`-n` impede substituir arquivos existentes; esse pacote contém somente nomes novos. Se o ZIP estiver em outro lugar, informe o caminho correto.

## 3. Validar sem mexer na versão aprovada

```bash
python -m pytest tests/ -q
python -m pip check
python -m streamlit run app.py
```

Abra a nova página **Planejamento Gerencial AT** pelo menu lateral. Confira que a amostra carrega, o gráfico é mostrado e um CSV de teste válido pode ser importado e baixado. Não misture dados de usuário com o arquivo oficial.

**Nuvem de palavras opcional:**

```bash
python -m pip install -r requirements_visuais_at.txt
```

**Teste opcional da renderização JS:**

```bash
python -m pip install -r requirements_dinamico_at.txt
python -m playwright install chromium
python -m pytest tests/test_coleta_web_dinamica_at.py -q
```

Abra a nova página **Coleta Dinamica AT**, execute primeiro o exemplo fictício, depois (se permitido e tecnicamente possível) a página oficial. Se não houver parágrafos novos após JS, a técnica foi exercitada, mas **não há comprovação de conteúdo oficial dinâmico**. A checagem `robots.txt` é conservadora: pode impedir a coleta.

## 4. Versionar depois dos testes

Os arquivos do pacote precisam ser publicados por você no seu GitHub; a preparação deste ZIP não modifica remotamente o repositório. Confira `git status --short` e só publique após os testes e a demonstração visual. Como comandos seguros, use:

```bash
git add pages/6_Planejamento_Gerencial_AT.py pages/7_Coleta_Dinamica_AT.py src/indicadores_gerenciais_at.py src/coleta_web_dinamica_at.py src/dinamica_exemplo_at.html tests/test_indicadores_gerenciais_at.py tests/test_coleta_web_dinamica_at.py docs/INDICADORES_METAS_ESG_AT.md docs/EVIDENCIAS_COMPLEMENTARES_RUBRICA_AT.md README_MELHORIAS_RUBRICA_AT.md requirements_dinamico_at.txt requirements_visuais_at.txt
git diff --cached --stat
```

Não use `git add .` se houver ambientes virtuais, downloads ou outros arquivos temporários. O commit/push somente depois da conferência.

## 5. Avisos de integridade acadêmica

- Os testes complementares executados na preparação deste pacote não equivalem à execução no Mac do avaliador.
- O modelo preditivo permanece apenas como proposta de evolução.
- A página de teste local de JavaScript utiliza dados fictícios, não dados do INCA.
- Os indicadores assistenciais de acesso, oferta e produção ainda não foram integrados nem medidos.
- Antes de reenviar ao Moodle, atualize o PDF final para incluir as novas evidências **apenas depois que os arquivos estiverem publicados e testados**.

# Checklist objetivo de conclusão do Assessment KYNOVA-X

## 1. Complementar os arquivos no Mac

1. Salve uma cópia dos documentos `docs/project_charter.md` e `docs/data_summary_report.md` que já existem.
2. Descompacte `KYNOVA_X_AT_COMPLEMENTO_GITHUB.zip`.
3. Copie o conteúdo para a pasta **raiz** `projeto_cancer` (aquela que contém `app.py` e `api.py`).
4. **SUBSTITUA SOMENTE** `docs/project_charter.md` e `docs/data_summary_report.md` pelas versões atualizadas no ZIP.
5. **ADICIONE** `requirements_at.txt`, `README_AT_EXECUCAO.md`, `CHECKLIST_AT_FINAL.md`, os dois arquivos `docs/CRISP_DM_AT.md` e `docs/MATRIZ_RUBRICA_AT.md`, e `extras/ROTEIRO_APRESENTACAO_AT.md`.
6. Não exclua códigos, dados, modelos, testes ou READMEs anteriores.

## 2. Conferir o ambiente e o software

Abra o terminal em `projeto_cancer` e execute **um comando por vez**:

```bash
source .venv_tp4/bin/activate
python -m pip install -r requirements_at.txt
python -m pip check
python -m pytest tests/ -q
```

Se aparecer incompatibilidade no `pip check`, não continue para o commit; verifique o problema. O registro anterior é de **47 testes aprovados**; valide a contagem atual e as mensagens de saída. A entrega do AT não inclui qualquer alteração nos códigos já validados.

## 3. Versionar só os documentos necessários

No mesmo terminal:

```bash
git status --short
```

Confirme que `.venv`, `modelos/`, arquivos `.env`, backups e diretórios duplicados **não** serão incluídos.

```bash
git add README_AT_EXECUCAO.md CHECKLIST_AT_FINAL.md requirements_at.txt docs/project_charter.md docs/data_summary_report.md docs/CRISP_DM_AT.md docs/MATRIZ_RUBRICA_AT.md extras/ROTEIRO_APRESENTACAO_AT.md
git diff --cached --stat
git commit -m "AT - consolidacao CRISP-DM TDSP e guia de execucao"
git push origin main
```

**Não utilizar `git add .` neste processo.** Se um comando reportar `pathspec ... did not match any files`, confira o caminho e confirme que copiou todos os arquivos na pasta correta antes de repetir.

## 4. Verificar links públicos

Confirme no navegador, sem estar logado, se os endereços abaixo abrem:

- https://github.com/Nobre-DS/KYNOVA-X
- https://github.com/Nobre-DS/KYNOVA-X/blob/main/README_AT_EXECUCAO.md
- https://github.com/Nobre-DS/KYNOVA-X/blob/main/docs/project_charter.md
- https://github.com/Nobre-DS/KYNOVA-X/blob/main/docs/data_summary_report.md
- https://github.com/Nobre-DS/KYNOVA-X/blob/main/docs/CRISP_DM_AT.md
- https://github.com/Nobre-DS/KYNOVA-X/blob/main/docs/MATRIZ_RUBRICA_AT.md

Se algum desses links novos retornar erro, a publicação do pacote AT ainda não está concluída.

## 5. Entregar o PDF no Moodle

Depois de conferir a publicação, anexar **somente o PDF** `Francisca_Nobre_PB_AT.pdf` à atividade de Assessment do Projeto de Bloco. O professor informou na aula de 03/12 intenção de prorrogar o projeto até domingo, **06/12/2026**; conferir se essa data está atualizada no Moodle. Não anexar ZIP ou códigos no Moodle.

## 6. Apresentação em aula ou gravada

O professor indicou 10 ou 17/12 para apresentações sorteadas, com 10-15 minutos. Quem não apresentar ao vivo deve gravar e enviar link quando o professor divulgar o prazo. Não é necessário inventar/entregar URL de vídeo antes de existir.

## 7. Integridade acadêmica

Apresente ChatGPT/OpenAI como ferramenta de apoio, conforme permissão da disciplina. **Não** atribua 7/7 marcadores ao PTT5-Summ: a saída real do modelo foi parcialmente fiel (4/7 no ensaio ilustrativo). Separe o resultado do LLM das sínteses por regras e da referência editorial.

# KYNOVA-X - Guia de reprodução do Assessment (AT)

**Projeto:** Plataforma de Inteligência de Dados para o Planejamento da Atenção Oncológica  
**Repositório:** https://github.com/Nobre-DS/KYNOVA-X  
**Escopo:** protótipo acadêmico local, não implantado em produção.  
**Versão do código anteriormente publicada:** commit `523bca5`. O pacote AT deverá ser versionado em um novo commit antes da entrega final.

**Resultado do TP5:** retorno da avaliação do professor de 27/11/2026 com os 8 critérios assinalados como demonstrados; a rubrica do Assessment contém requisitos adicionais que exigem comprovação própria.

## O que o professor encontrará

- Painel multipágina em Streamlit, com filtros, tabela, gráfico e upload/download de CSV (funcionalidade já demonstrada nos TPs).
- Dados tabulares selecionados de estimativas do INCA: 10 registros acadêmicos; texto obtido de página oficial por Requests e Beautiful Soup: 2 registros.
- FastAPI com GET/POST `/estimativas` e POST `/processar_texto`, documentação interativa em `/docs`.
- LLM local `recogna-nlp/ptt5-base-summ`, com pesos armazenados fora do Git; resposta original exibida separadamente de uma síntese factual por regras e uma referência editorial.
- Artefatos TDSP e CRISP-DM na pasta `docs/`, testes automatizados em `tests/` e arquivos CSV em `data/raw/`.

## Requisitos de hardware e software

- Python **3.11** recomendado; ambiente demonstrado em macOS com processador Apple Silicon ARM64.
- A máquina do avaliador deve ter memória e armazenamento suficientes para instalar dependências e aproximadamente **900 MB** de pesos do modelo (mais bibliotecas, ambiente Python e cache).
- Internet necessária **na primeira instalação** para pacotes e para baixar pesos no Hugging Face.
- Nenhuma chave de API é exigida para a inferência local demonstrada.
- Outros sistemas operacionais não foram validados nesta entrega; a compatibilidade final depende das bibliotecas e do hardware.

## Execução limpa, a partir do GitHub

No terminal, executar um comando por vez:

```bash
git clone https://github.com/Nobre-DS/KYNOVA-X.git
cd KYNOVA-X
python3.11 -m venv .venv_at
source .venv_at/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements_at.txt
python -m pip check
python baixar_modelo_pt_tp5.py
python -m pytest tests/ -q
```

Para Windows, a ativação do ambiente é `.venv_at\\Scripts\\activate` e o comando para criar o ambiente pode ser `py -3.11 -m venv .venv_at`.

**Terminal 1 - API:**

```bash
source .venv_at/bin/activate
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

**Terminal 2 - Streamlit:**

```bash
source .venv_at/bin/activate
python -m streamlit run app.py
```

Acessar `http://127.0.0.1:8000/docs` para documentação da API e `http://localhost:8501` (ou porta informada no terminal) para o painel. Na barra lateral, abrir **Dashboard IA** e gerar resumo com o texto INCA. Manter os dois servidores ativos simultaneamente.

## Como conferir a entrega

1. Na página inicial, confirmar filtro por sexo, upload/download CSV e acesso às páginas adicionais.
2. Na página de IA, confirmar os 10 registros amostrais, 2 registros textuais, gráfico, métricas e insights calculados com Pandas.
3. Acionar `Gerar resumo local` sobre o texto oficial. Conferir nome do modelo, tempo de execução e resposta textual.
4. Observar que a **saída do PTT5-Summ não está validada semanticamente**. A aplicação sinaliza lacunas; os resultados da síntese por regras e da referência editorial **não são atribuídos ao modelo**.
5. Executar os testes automatizados. Foram **47 testes aprovados (1 warning)** em registro anterior no Mac; número de testes da versão publicada deve ser conferido novamente após o commit do AT.

## Problemas conhecidos e solução

| Sintoma | Causa provável / solução |
|---|---|
| `Address already in use` na porta 8000 | Outro Uvicorn está em execução; parar a instância anterior e iniciar apenas uma. |
| Streamlit informa que FastAPI está indisponível | API não iniciada. Executar Uvicorn no terminal 1. |
| `Protobuf Gencode/Runtime` incompatível ou HTTP 500 | Usar `protobuf==7.36.1` do `requirements_at.txt` e executar `python -m pip check`. |
| Modelo PTT5-Summ ausente | Executar `python baixar_modelo_pt_tp5.py` com acesso à internet. |
| Interface inicia em 8502 ou 8503 | Streamlit informa a porta realmente usada; abrir esse endereço. |
| Resumo com pouca cobertura factual | Limitação de qualidade conhecida; apresentar a saída com auditoria, sem usar como decisão clínica. |
| Falha de dependência ou arquitetura | Conferir Python 3.11, CPU, `pip check`, versões e saída do terminal; evitar alterar o código apenas para ocultar o erro. |

## Implantação online

**Não existe URL pública de deploy validada nesta entrega.** O requisito de hospedagem é condicionado à viabilidade. O painel depende da API local e de pesos do modelo de aproximadamente 900 MB; publicar apenas o front-end no Streamlit Community Cloud não disponibilizaria automaticamente o backend e o modelo. A execução local documentada é a modalidade de correção suportada.

## Segurança e integridade científica

Não enviar `.venv*`, `modelos/`, caches, arquivos `.env`, chaves, nem dados pessoais ao GitHub. A amostra de 10 linhas não mede a realidade completa da incidência de câncer no país. Não utilizar resumos gerados sem revisão humana como base clínica ou decisão sobre pacientes.

## Documentos metodológicos

- `docs/project_charter.md` - propósito, escopo, metas e riscos do TDSP.
- `docs/data_summary_report.md` - origens, preparação e limites das bases.
- `docs/CRISP_DM_AT.md` - seis fases de Ciência de Dados com rastreabilidade.
- `docs/MATRIZ_RUBRICA_AT.md` - demonstração e ressalvas item a item da rubrica.
- `extras/ROTEIRO_APRESENTACAO_AT.md` - roteiro de 10-15 minutos para apresentação ao vivo ou gravação.

## Fontes e apoio de IA

INCA (estimativas de câncer 2026-2028); fonte textual INCA, repositório GitHub; modelo Hugging Face `recogna-nlp/ptt5-base-summ`; uso do ChatGPT/OpenAI como apoio à documentação, revisão de código e redação, sob verificação humana.

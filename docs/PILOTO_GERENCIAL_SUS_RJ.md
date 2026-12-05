# Piloto gerencial da KYNOVA-X

## Público e recorte

Gestores do SUS. Estado do Rio de Janeiro. Câncer de mama feminina.

## Dados efetivamente incluídos

A base `data/piloto_sus_rj/estimativa_inca_rj_mama.csv` contém uma referência oficial verificada do INCA: **10.360 casos novos estimados por ano** para o estado do RJ, aplicáveis a cada ano de **2026 a 2028**, com taxa bruta de 114,57 e taxa ajustada de 53,34 por 100 mil mulheres. Fonte: [INCA, Rio de Janeiro, estimativas de incidência](https://www.gov.br/inca/pt-br/assuntos/cancer/numeros/estimativa/estado-capital/rio-de-janeiro/rio-de-janeiro). Conferência: 05/12/2026.

**Atenção:** a estimativa anual não é a quantidade de pacientes do SUS, de procedimentos realizados ou de vagas necessárias. A seleção de 2026, 2027 ou 2028 não gera valores distintos, pois a publicação apresenta a mesma estimativa anual para o triênio. O piloto não soma automaticamente três anos.

## Integrações assistenciais preparadas, ainda sem dados incorporados

**PAINEL-Oncologia:** acesse [TABNET DATASUS](https://datasus.saude.gov.br/informacoes-de-saude-tabnet/) e procure `Tempo até o início do tratamento oncológico`. Exporte uma tabela com os seguintes filtros documentados: RJ, câncer de mama feminina, um ano, critério territorial definido (residência **ou** tratamento, não ambos), e tempo entre diagnóstico e primeiro tratamento. Padronize o CSV com estas colunas, nesta ordem:

`ano,uf,localizacao,faixa_tempo,casos,criterio_territorial`

- `ano`: ano correspondente ao recorte exportado, sem misturar ano do diagnóstico e ano do tratamento;
- `uf`: `RJ`;
- `localizacao`: `Mama feminina`;
- `faixa_tempo`: `Até 30 dias`, `31 a 60 dias`, `Mais de 60 dias` ou `Sem informação`;
- `casos`: quantidade de registros na faixa, inteira e não negativa;
- `criterio_territorial`: `residencia` ou `tratamento`, uniforme no arquivo.

A porcentagem de casos com início em até 60 dias usa como denominador **apenas os casos com tratamento e tempo conhecido**. O total sem informação de tratamento é mostrado separadamente. Não assuma que o Painel oferece cobertura integral dos pacientes.

**CNES:** fonte: [Dados Abertos do SUS, serviços especializados cadastrados](https://dadosabertos.saude.gov.br/dataset/cnes_servicos_especializados); veja também [dicionário de dados](https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/saes/drac/pdf/CNES_Relacao_servicos_especializados.pdf). O serviço especializado **132** corresponde a Oncologia (Portaria SAES/MS nº 3.695/2026, texto republicado). O CSV padronizado usa:

`competencia,uf,cnes,servico_codigo,servico_descricao,atendimento_sus`

- `competencia`: ano e mês `AAAAMM`;
- `uf`: `RJ`;
- `cnes`: código de 7 dígitos como texto, preservando zeros iniciais;
- `servico_codigo`: `132`;
- `servico_descricao`: denominação do serviço ou classificação;
- `atendimento_sus`: `Sim`, `Não` ou `Não informado` **apenas se a documentação da fonte permitir identificar corretamente esse atributo**. Na dúvida, use `Não informado`; não deduza o vínculo pelo nome do hospital.

O indicador conta estabelecimentos distintos (CNES único) por competência. Um mesmo estabelecimento pode ter várias linhas ou classificações; não as conte como unidades diferentes. Registro cadastral **não comprova oferta ativa, quantidade de vagas ou capacidade operacional**.

## Uso do painel

1. Copie apenas os arquivos deste pacote para as mesmas pastas do `projeto_cancer`; não substitua arquivos anteriores.
2. Ative o ambiente virtual e execute `python -m pytest tests/ -q`.
3. Execute `python -m streamlit run app.py`.
4. Abra a nova página `Planejamento Rede SUS`.
5. Selecione o período do INCA e, se disponível, importe os dois CSVs previamente obtidos das fontes oficiais.

A ausência de arquivos externos aparece como **dados não importados**, nunca como valores estimados ou zerados artificialmente. O navegador não faz coleta automática dessas bases neste piloto. A transformação inicial de exportações para o modelo de CSV requer conferência metodológica.

## Restrições metodológicas

Não se deve calcular diretamente a razão de casos novos estimados / serviços cadastrados como medida de déficit da rede. Para planejamento real, seria preciso relacionar território de residência, referência assistencial, capacidade efetiva, linhas de cuidado, estadiamento e período. Também será necessário avaliar a comparabilidade dos recortes e o nível de qualidade dos dados antes de uma análise preditiva.

Este pacote é uma **evolução independente** da KYNOVA-X. Não modifica os cinco TPs, a API, o modelo LLM nem os indicadores previamente implementados.

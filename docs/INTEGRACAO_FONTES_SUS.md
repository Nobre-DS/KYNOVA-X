# KYNOVA-X: consulta de fontes oficiais para gestores do SUS

## O que foi implementado

A página `9_Fontes_Oficiais_SUS.py` acrescenta quatro fontes, sem alterar arquivos anteriores:

1. **IBGE:** consulta automática à API pública de Agregados, tabela 6579, variável 9324, para a população residente total estimada da UF. O sistema mostra apenas os períodos efetivamente retornados pela fonte.
2. **CNES:** consulta rápida à API pública DEMAS para estabelecimentos (no máximo 20 por solicitação, sem pretensão de cobertura completa) e leitura de arquivo oficial CSV/ZIP de serviços especializados. Há um botão para buscar o ZIP de 2026 e opção de importá-lo manualmente, se for muito grande ou o portal estiver indisponível. Ao importar a base oficial, a aplicação filtra o serviço 132, Oncologia, e separa estabelecimentos com atendimento ao SUS declarado.
3. **PAINEL-Oncologia:** aceita arquivo agregado e padronizado exportado da fonte oficial, validado pelas regras do piloto anterior. Ainda não existe coleta automática da base bruta DBC.
4. **SIA/SUS e SIH/SUS:** aceita exportações oficiais já tabuladas, com identificação de sistema, período, UF, procedimento e quantidade. Não considera procedimentos como pessoas únicas.

## Como usar

1. Extraia o ZIP na pasta `projeto_cancer` com `unzip -n ~/Downloads/KYNOVA_X_FONTES_SUS_ADICIONAIS.zip -d .`.
2. Execute `python -m pytest tests/ -q` e inicie `python -m streamlit run app.py`.
3. Abra `Fontes Oficiais SUS` no menu lateral e selecione a UF.
4. Na aba IBGE, clique **Consultar IBGE**. A aplicação precisa de internet.
5. Na aba CNES, teste a consulta rápida ou utilize a base nacional de serviços especializados de 2026. Se a API exigir autorização, não haverá dados inventados: use o ZIP público de serviços.
6. Para acesso e produção, extraia os dados nos canais do DATASUS, prepare uma agregação sem dados pessoais e importe o arquivo. O aplicativo verifica o esquema e os valores.

## Fontes e referência

- IBGE, SIDRA tabela 6579: https://sidra.ibge.gov.br/tabela/6579
- API IBGE: https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/-1/variaveis/9324?localidades=N3%5B33%5D
- Portal CNES de serviços especializados: https://dadosabertos.saude.gov.br/dataset/cnes_servicos_especializados
- CSV/ZIP CNES 2026: https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/saes/drac/CNES_Servico_Espec/csv/cnes_servicos_espec_cadastrados_2026_csv.zip
- Dicionário oficial CNES: https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/saes/drac/pdf/CNES_Relacao_servicos_especializados.pdf
- API pública DEMAS: https://apidadosabertos.saude.gov.br/cnes/estabelecimentos
- DATASUS, PAINEL-Oncologia: https://datasus.saude.gov.br/tempo-ate-o-inicio-do-tratamento-oncologico-painel-oncologia/
- DATASUS TABNET: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/

## Limitações de uso e validação

Não foi possível testar a conectividade dos sites oficiais neste ambiente de criação. Os módulos estão prontos para consultar os endereços publicados, mas o sucesso de cada consulta depende de acesso à internet, disponibilidade dos serviços e formato efetivo do retorno. A API DEMAS pode exigir autenticação. Não declarar acesso a serviços especializados sem uma base CNES filtrada pelo código correto.

Os arquivos importados devem ser extrações oficiais, sem CNS, CPF, nomes de pacientes ou outras informações identificadoras. A KYNOVA-X não estima deficit assistencial nem realiza projeções de demanda nessa extensão. Indicadores do INCA, IBGE, CNES e DATASUS não devem ser somados nem interpretados como grandezas equivalentes.

A integração desta página não substitui nem modifica os cinco TPs. Não é necessário alterar o PDF do Assessment já entregue para demonstrar a versão histórica da atividade. A nova funcionalidade deve ser publicada e testada antes de ser descrita como implementada em eventual documento revisado.

# Roteiro de apresentação do AT - KYNOVA-X (10 a 15 minutos)

O professor informou em 03/12/2026 que a apresentação é obrigatória: sorteados apresentam ao vivo (10 ou 17/12); demais disponibilizam vídeo, com prazo do vídeo a ser informado. A entrega do projeto/PDF foi anunciada para domingo 06/12, sujeita a conferência no Moodle.

**Minuto 0-2 - Problema e decisão de projeto:** Fragmentação de informações epidemiológicas, ODS 3 / pilar S, governança e público-alvo. Dizer que a solução é protótipo demonstrativo e não prevê demanda clínica.

**Minuto 2-4 - Coleta e fontes:** Mostrar `data/raw/` (10 estimativas, 2 textos), `src/extrair_inca.py`, origem INCA e ética do scraping de páginas estáticas.

**Minuto 4-6 - Preparação e análise:** Explicar limpeza, validação dos registros e dashboard: filtrar sexo, comparar categorias, fonte e limitações do recorte.

**Minuto 6-8 - Aplicativo e API:** Menu multipágina, upload/download CSV, cache e session_state; abrir FastAPI `/docs`, explicar GET/POST estimativas e POST processar_texto, Pydantic e tratamento HTTP.

**Minuto 8-11 - Modelos e prompt engineering:** Relatar mudança de FLAN-T5-small para PTT5-Summ. Executar resumo em tempo real, mostrar tempo e 4/7 marcadores quando aplicável. Distinguir saída real LLM de síntese por regras e referência editorial 7/7. Explicar por que o benchmark determinístico ainda é superior em fidelidade para o trecho testado.

**Minuto 11-13 - Metodologias e avaliação:** Project Charter, Data Summary Report, CRISP-DM, TDSP; tests 47 anteriores + executar novamente antes da gravação. Limites ESG e acesso local.

**Minuto 13-15 - Resultados e conclusão:** o que o protótipo entrega, o que ainda não entrega, próximos passos (mais dados, testes humanos do resumo, integração CNES/IBGE), agradecimento e espaço para perguntas.

### Preparação da gravação

- Manter os dois servidores em execução; abrir o projeto antes de gravar.
- Não apresentar dados pessoais, senhas ou diretórios de ambiente virtual.
- Gravar voz e tela com demonstração real; não usar resultados produzidos manualmente como se fossem saída do LLM.
- Compartilhar link do vídeo não listado/Drive quando o professor orientar; **não inventar URL nem informar vídeo ainda não enviado**.

<!-- KYNOVA_PUBLICO_SUS_AT_INICIO -->
## Público-alvo e proposta de valor na apresentação

O público-alvo da KYNOVA-X é exclusivamente formado por gestores do SUS nas esferas federal, estadual e municipal. A versão atual demonstra organização, consulta e análise de uma seleção de dados epidemiológicos oficiais, além de recursos técnicos de IA para texto. A integração de indicadores assistenciais e de modelos preditivos representa uma evolução futura e não deve ser anunciada como funcionalidade concluída.
<!-- KYNOVA_PUBLICO_SUS_AT_FIM -->

# 04-dados — Dados de entrada

## Proveniência

- **Fonte:** Antczak, T.; Weron, R. (2019). *Point of Sale (POS) Data from a Supermarket: Transactions and Cashier Operations.* **Data**, 4(2), 67. https://doi.org/10.3390/data4020067
- **Arquivo original:** material suplementar `https://www.mdpi.com/2306-5729/4/2/67/s1`, salvo sem alterações em `brutos/data-04-00067-s001.zip`. A integridade pode ser conferida com `sha256sum -c brutos/SHA256SUMS`.
- **Licença:** CC-BY-NC (uso não comercial, com citação). Este estudo é acadêmico e cita a fonte.
- **Obtido em:** 28/11/2026.

## Conteúdo do zip original

| Arquivo | Linhas | Descrição |
|---|---|---|
| `POS_transactions_20171207-20171219.csv` | 66.863 | Transações em dez/2017 (cenário de demanda alta) |
| `POS_transactions_20190213-20190226.csv` | 47.066 | Transações em fev/2019 (**calibração**) |
| `POS_transactions_20190328-20190410.csv` | 49.340 | Transações em mar–abr/2019 (**validação**) |
| `POS_operator_logs_*.csv` | — | Login, logout e bloqueio de operadores (consultados na análise exploratória) |

Campos usados: `WorkstationGroupID` (1 = caixa com atendente), `BeginDateTime`, `EndDateTime`, `OperatorID`, `TranTime` (s), `BreakTime` (s, intervalo desde o fim da transação anterior), `ArtNum`.

## Tratamento (script `analise/analise_dados.py`)

1. Manter só os caixas com atendente (grupo 1).
2. Manter só as janelas de pico (qui 10–13h; sex e sáb 11–14h), conforme a recomendação dos autores.
3. Tempo de atendimento S = TranTime + BreakTime, com 0 ≤ BreakTime ≤ 60 s e TranTime > 0 (decisão D3). A quantidade de registros descartada em cada etapa está em `analise/parametros_modelo.json → limpeza`.
4. Taxa de chegada λ = transações por hora na janela.
5. Caixas abertos c: tempo ativo de cada operador, em que uma pausa > 300 s fecha o caixa (estimador v2, decisão D6). O estimador v1 também está registrado, para rastreabilidade.
6. Ajuste de distribuições (exponencial, lognormal, gama, Weibull; MLE) com testes KS na amostra completa e numa subamostra de n = 200, mais AIC e gráficos Q-Q.

## Arquivos gerados

- `tratados/janelas_pico.csv`: resumo por janela (λ, c v1/v2, E[S], utilização, fração de ociosidade).
- `tratados/servico_calibracao.csv`, `servico_validacao.csv`, `servico_dez2017.csv`: tempos de atendimento.
- `analise/ajuste_distribuicoes.csv`: parâmetros, KS e AIC de cada candidata.
- `analise/parametros_modelo.json`: **fonte única dos parâmetros** usados pelos modelos Python e GenESyS.
- `analise/figuras/`: perfil horário, histograma com ajustes, Q-Q e ECDF por período.

## Observação sobre o `TranID`

O `TranID` codifica a data + `1060` + o número do caixa (com 1 ou 2 dígitos) + uma sequência. Como o número do caixa tem tamanho variável, o código é ambíguo. Por isso, o **OperatorID** foi usado para identificar o servidor (um operador atende em um caixa por vez).

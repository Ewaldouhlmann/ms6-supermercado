# Plano de Experimentos

## Objetivo

Responder às perguntas P1–P3 e testar as hipóteses H1–H3 (ver `01-gerenciamento/01_termo_abertura.md`).

## Fatores, níveis e cenários

| Experimento | Fatores | Níveis | Nº de cenários |
|---|---|---|---|
| E0 | — | Estudo piloto (c = 8, demanda de fev) e gráfico de Welch | — |
| E1 | Caixas c; demanda λ | c ∈ {8, 9}; λ ∈ {330,17/h (fev/2019), 391,06/h (dez/2017)} | 4 (fatorial 2²) |
| E2 | c; λ | c ∈ {7,…,12}; os 2 níveis de λ | 12 |
| E3 | Modelo de atendimento; aquecimento | lognormal / exponencial / média ±10%; aquecimento de 0, 30 e 60 min | 8 + 12 |

Parâmetros fixos: atendimento LOGN(82,56; 50,09) s, salvo em E3; fila única FIFO.

## Métricas (respostas)

- Wq: espera média na fila (s).
- P(W > 300 s): proporção de clientes com espera acima de 5 min.
- Percentil 90 da espera, Lq (média temporal) e utilização dos caixas.

**Critério de decisão:** o cenário "atende à meta" quando o limite superior do IC de 95% de Wq é ≤ 60 s **e** o de P(W > 300 s) é ≤ 5%.

## Procedimento experimental

- Simulação **terminante**: janela de pico de 3 h (10.800 s), aquecimento de 30 min a partir do sistema vazio. A justificativa e a sensibilidade estão em D9 e E3.
- **Replicações:** o estudo piloto (n = 10) estima o n necessário para uma meia-largura do IC de Wq ≤ 10% da média no cenário atual. O resultado foi n = 184, adotado em todos os cenários.
- **Números aleatórios comuns:** a replicação *i* usa a semente 20260000 + *i* em todos os cenários. Os efeitos do fatorial são calculados replicação a replicação e analisados com IC t pareado.
- **Efeitos do 2²:** efeito de A = [(y₊₋ + y₊₊) − (y₋₋ + y₋₊)]/2; interação AB = [(y₊₊ + y₋₋) − (y₊₋ + y₋₊)]/2.
- **Menor c:** é o menor c que atende à meta (E2). A diferença para c − 1 é confirmada por comparação pareada.

## Saídas

- `saidas/E1_reps_*.csv`: saídas por replicação (dados brutos dos experimentos).
- `saidas/E1_fatorial_resumo.csv`, `E1_efeitos.csv`, `E2_dimensionamento.csv`, `E3_sensibilidade.csv`.
- `saidas/resumo_experimentos.json`, `saidas/log_execucao.txt`.
- `figuras/`: Welch, interação, dimensionamento.

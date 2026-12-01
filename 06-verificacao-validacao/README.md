# 06 — Verificação e validação

Execução: `python3 06-verificacao-validacao/vv.py` (a partir da raiz). Resumo dos resultados em `resultados_vv.json`.

## V1 — Cálculo manual do calendário de eventos (teste determinístico)

Configuração: c = 2, chegadas em t = 0, 1, 2, 3, 10 s, atendimento fixo de 5 s.

| t | Evento | Caixas ocupados | Fila | Agenda | Observação |
|---|---|---|---|---|---|
| 0 | CHEGADA 1 | 1 | 0 | FIM(c0) em 5 | espera 0 |
| 1 | CHEGADA 2 | 2 | 0 | FIM(c1) em 6 | espera 0 |
| 2 | CHEGADA 3 | 2 | 1 | — | entra na fila |
| 3 | CHEGADA 4 | 2 | 2 | — | entra na fila |
| 5 | FIM c0 → início do 3 | 2 | 1 | FIM(c0) em 10 | espera 5 − 2 = 3 |
| 6 | FIM c1 → início do 4 | 2 | 0 | FIM(c1) em 11 | espera 6 − 3 = 3 |
| 10 | FIM c0; CHEGADA 5 | 2 | 0 | FIM em 15 | espera 0 |
| 11 | FIM c1 | 1 | 0 | — | |
| 15 | FIM | 0 | 0 | — | |

Área sob Q(t) = 1·(3−2) + 2·(5−3) + 1·(6−5) = 6 → Lq = 6/100 na janela de 100 s.
Esperas esperadas: (0, 0, 3, 3, 0). O traço gerado pelo simulador está em `V1_traco_deterministico.csv` e é idêntico. **Aprovado.**

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `V1_traco_deterministico.csv` | Traço completo dos eventos do teste determinístico |
| `V3_V4_mmc_erlang_little.csv` | Simulado (IC de 95%) × Erlang C e lei de Little, c ∈ {9, 10, 12} |
| `V5_mgc_allen_cunneen.csv` | M/G/c lognormal × aproximação de Allen-Cunneen |
| `A2_validacao_preditiva.csv` | Validação preditiva em mar–abr/2019, estimadores v1 e v2 |
| `figuras/` | V3 e A2 |
| `log_execucao.txt` | Saída completa da última execução |

A verificação cruzada GenESyS × Python está em `05-modelo-computacional/genesys/`.

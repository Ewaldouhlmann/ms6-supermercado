# Simulador de referência (Python)

`simulador.py` implementa a SDOE do modelo conceitual sem bibliotecas de simulação:

- **Calendário de eventos:** heap de prioridade (`heapq`), com os eventos `CHEGADA` e `FIM`.
- **Estado:** fila FIFO de instantes de chegada, lista de caixas livres e número de ocupados.
- **Acumuladores:** área sob Q(t) e B(t) após o aquecimento; esperas individuais; ociosidade do caixa antes de cada atendimento.
- **Entradas:** `Config(lam, c, servico, media_s, dp_s, aquecimento, duracao, chegadas_fixas, servicos_fixos, trace)`.
- **Modos de teste:** chegadas e atendimentos fixos e traço de eventos (usados na verificação V1).
- **Funções analíticas:** `erlang_c`, `erlang_c_p_espera_maior` e `aprox_mgc_wq` (Allen-Cunneen), usadas na verificação.

A lognormal é parametrizada pela média e pelo desvio-padrão da própria lognormal, como o `LOGN(média, dp)` do GenESyS e do Arena.

Uso rápido:

```python
from simulador import Config, simular
r = simular(Config(lam=330.17/3600, c=9), seed=1)
print(r.Wq_medio, r.p_espera_maior(300), r.utilizacao)
```

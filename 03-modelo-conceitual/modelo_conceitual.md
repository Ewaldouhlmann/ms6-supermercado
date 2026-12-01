# Modelo Conceitual

## 1. Paradigma e justificativa

O paradigma escolhido é a **simulação discreta orientada a eventos (SDOE)**. O estado do sistema (número de clientes na fila e número de caixas ocupados) só muda em instantes discretos, a chegada de um cliente e o fim de um atendimento, e entre esses instantes permanece constante. As entradas são estocásticas, e as perguntas exigem estimar uma medida que não é observável, a espera, em um período **terminante** (janela de pico de 3 h) e com atendimento não exponencial (lognormal, CV ≈ 0,61).

Um modelo analítico M/M/c (cadeia de Markov de nascimento e morte) seria exato apenas para atendimento exponencial e em regime estacionário. Por isso, ele foi usado como **referência de verificação**, e não como modelo do estudo.

## 2. Elementos constitutivos

| Elemento | Tipo | Descrição |
|---|---|---|
| Cliente | Entidade temporária | Atributo `a_chegada` (instante de chegada) |
| Caixas | Recurso com capacidade c | Servidores idênticos |
| Fila_Caixas | Fila | Fila única, disciplina FIFO |
| Relógio, calendário de eventos | Controle | Avança para o próximo evento |
| Acumuladores | Estatísticas | Esperas individuais, área sob Lq(t), área sob B(t) |

## 3. Variáveis e parâmetros

| Símbolo | Nome | Tipo | Valor / domínio | Origem |
|---|---|---|---|---|
| λ | Taxa de chegada | Parâmetro (fator) | 330,17/h (fev/2019) ou 391,06/h (dez/2017) | Dados |
| c | Nº de caixas abertos | Parâmetro (fator de decisão) | 7–12; atual = 8 | Dados (v2) / decisão |
| S | Tempo de atendimento | Variável aleatória de entrada | LOGN(média 82,56 s; dp 50,09 s) | Ajuste aos dados |
| T_a | Tempo entre chegadas | Variável aleatória de entrada | EXPO(média 1/λ) | Hipótese H-A1 |
| Q(t) | Nº na fila | Variável de estado | 0, 1, 2, … | — |
| B(t) | Nº de caixas ocupados | Variável de estado | 0…c | — |
| W_i | Espera do cliente i | Saída | ≥ 0 | — |
| Wq | Espera média na fila | Medida de desempenho | — | — |
| P(W > 300 s) | Proporção com espera > 5 min | Medida de desempenho | — | — |
| Lq | Nº médio na fila (média temporal) | Medida de desempenho | — | — |
| ρ | Utilização média dos caixas | Medida de desempenho | — | — |
| I_i | Ociosidade do caixa antes do atendimento i | Saída (validação) | ≥ 0 | — |

## 4. Eventos e regras de comportamento

![Grafo de eventos](grafo_eventos.png)

**Evento CHEGADA (instante t):**
1. Agendar a próxima chegada em t + T_a.
2. Se B < c: B ← B + 1, W_i = 0, agendar FIM em t + S.
3. Senão: inserir o cliente no fim da fila (Q ← Q + 1).

**Evento FIM DE ATENDIMENTO (instante t):**
1. B ← B − 1 (o caixa fica livre).
2. Se Q > 0: retirar o primeiro da fila, W_i = t − a_chegada, B ← B + 1, agendar FIM em t + S.

**Inicialização:** sistema vazio em t = 0. As estatísticas são coletadas só depois do aquecimento (1.800 s), e a janela medida dura 10.800 s.

## 5. Representação do fluxo

![Diagrama de fluxo](diagrama_fluxo.png)

Em simuladores de blocos como o GenESyS e o Arena, o fluxo corresponderia a:
`Create → Assign(a_chegada = TNOW) → Seize(Caixas) → Record(espera) → Delay(S) → Release(Caixas) → Dispose`.

## 6. Relação entre modelo e perguntas

| Pergunta | Fatores manipulados | Medidas |
|---|---|---|
| P1 | — (cenário atual: c = 8, λ fev) | Wq, P(W > 300), ρ |
| P2 | c ∈ {7,…,12} | Menor c que atende à meta |
| P3 | c ∈ {8, 9} × λ ∈ {fev, dez}; c ∈ {7,…,12} com λ dez | Efeitos, interação, menor c |

# MS6 — Dimensionamento de caixas com atendente no pico de um supermercado

Projeto técnico-científico de modelagem e simulação da disciplina INE5425 – Modelagem e Simulação (UFSC, 2026-2).

- **Paradigma:** simulação discreta orientada a eventos (SDOE)
- **Ferramenta:** simulador SDOE próprio, escrito em Python (sem bibliotecas de simulação)
- **Dados:** registros reais de ponto de venda (PDV) de um supermercado europeu (Antczak & Weron, 2019)
- **Relatório final:** [`08-relatorio/relatorio_final.pdf`](08-relatorio/relatorio_final.pdf) (também em [`.md`](08-relatorio/relatorio_final.md) e `.docx`)

## Problema

Quantos caixas com atendente um supermercado precisa manter abertos no horário de pico? Abrir caixas de menos gera filas; abrir caixas demais deixa operadores ociosos. A decisão é difícil de tomar por observação: perto da saturação, a espera cresce de forma fortemente não linear, e os sistemas de PDV registram o início e o fim de cada venda, mas **não registram a espera na fila**. Por isso, o estudo constrói um modelo a partir das grandezas que os dados registram (vazão de clientes e tempo de atendimento) e usa a simulação para estimar a espera.

**Meta de nível de serviço** (definida pelo estudo, já que os dados não trazem uma meta da empresa): espera média na fila **Wq ≤ 60 s** e no máximo **5% dos clientes esperando mais de 5 min**, avaliadas pelo limite superior do IC de 95%.

### Perguntas e hipóteses

| | Pergunta | Hipótese |
|---|---|---|
| P1 | Na configuração atual de pico, qual é a espera e quantos clientes esperam mais de 5 min? | H1: a configuração atual não atende à meta |
| P2 | Qual o menor número de caixas que atende à meta na demanda típica? | — |
| P3 | Quantos caixas são necessários na demanda de dezembro, e o efeito de um caixa a mais depende da demanda? | H2: dezembro exige ≥ 2 caixas a mais; H3: há interação caixas × demanda |

## Resultados

| Caixas (c) | Wq fev/2019 (s) | Atende? | Wq dez/2017 (s) | Atende? |
|---|---|---|---|---|
| 8 (atual) | 92,6 ± 8,5 | não | 787 ± 32 | não |
| 9 | 20,8 ± 1,6 | **sim** | 194 ± 19 | não |
| 10 | 7,5 ± 0,5 | sim | 35,4 ± 2,5 | **sim** |

*Médias ± meia-largura do IC de 95%, 184 replicações por cenário.*

- **P1/H1:** com 8 caixas, Wq = 92,6 s e 5,5% dos clientes esperam mais de 5 min. A meta não é atendida, e a situação real tende a ser pior, porque a loja opera com 7,71 caixas efetivos.
- **P2:** na demanda típica de pico, o mínimo é **9 caixas**.
- **P3/H2:** na demanda de dezembro, o mínimo é **10 caixas** (2 a mais que o atual).
- **H3:** a interação é forte (−260 ± 13 s; p < 10⁻⁹⁰). Um caixa a mais reduz a espera em 72 s na demanda de fevereiro e em 592 s na de dezembro.
- **Sensibilidade:** a decisão não muda com o aquecimento nem com a troca da lognormal pela exponencial, mas muda com a média do atendimento. Com ±10% no tempo médio, o número de caixas necessário muda em uma unidade. Na prática, reduzir o atendimento em 10% (por exemplo, com um empacotador) equivale a abrir mais um caixa.

| Dimensionamento | Interação caixas × demanda |
|---|---|
| ![E2](07-experimentos/figuras/E2_dimensionamento.png) | ![E1](07-experimentos/figuras/E1_interacao.png) |

## Como o estudo foi feito

O projeto seguiu o ciclo de um estudo de simulação: problema e hipóteses → especificação do sistema → modelo conceitual → dados → modelo computacional → verificação e validação → experimentos → análise → encerramento. Cada etapa tem uma pasta própria, e as escolhas feitas ao longo do caminho estão registradas como decisões D1–D12 em [`01-gerenciamento/03_registro_decisoes.md`](01-gerenciamento/03_registro_decisoes.md).

### 1. Gerenciamento e especificação

- [Termo de abertura](01-gerenciamento/01_termo_abertura.md): problema, perguntas, hipóteses, requisitos e critérios de sucesso.
- [Plano do projeto](01-gerenciamento/02_plano_projeto.md): escopo, 11 atividades, cronograma e 6 riscos com resposta planejada.
- [Especificação do sistema](02-especificacao/especificacao_sistema.md): fronteiras (da chegada à zona de caixas até o fim do pagamento), componentes e a separação entre fatos, hipóteses, simplificações e desconhecidos. Caixas de autoatendimento e escala de turnos ficam fora do escopo.

### 2. Dados

Fonte: Antczak & Weron (2019), dados de PDV de um supermercado no sul da Polônia. O zip original está preservado sem alterações em `04-dados/brutos/`, com hash SHA-256, e todo o tratamento é feito por script ([`analise_dados.py`](04-dados/analise/analise_dados.py)), sem edição manual. Detalhes em [`04-dados/README.md`](04-dados/README.md).

- **Períodos (D5):** fev/2019 para **calibração**, mar–abr/2019 para **validação** (dados não usados na construção do modelo) e dez/2017 como cenário real de **demanda alta**.
- **Filtragem:** só caixas com atendente e só as janelas de pico indicadas pelos autores dos dados (qui 10–13h; sex e sáb 11–14h).
- **Tempo de atendimento (D3):** S = TranTime + BreakTime, com 0 ≤ BreakTime ≤ 60 s. O TranTime não inclui troco e ensacamento; um BreakTime longo indica caixa ocioso. Restaram 5.765 atendimentos em fev/2019 (3% descartados).
- **Taxa de chegada:** como não há desistência, λ = vazão de transações no pico = 330,2 clientes/h em fev/2019 (391,1/h em dez/2017). Chegadas de Poisson são uma hipótese (H-A1), já que os dados não registram chegadas.
- **Caixas abertos (D6):** estimados pelo tempo ativo de cada operador, em que uma pausa > 300 s fecha o caixa. Em fev/2019, a média foi de 7,71 caixas.
- **Ajuste de distribuições:** exponencial, lognormal, gama e Weibull, por máxima verossimilhança, comparadas por KS, AIC e gráficos Q-Q. A **lognormal** (média 82,56 s, DP 50,09 s) teve o menor AIC e foi a única não rejeitada pelo KS (p = 0,14). A exponencial é claramente rejeitada (CV observado de 0,59).

Todos os parâmetros do modelo saem desta etapa em um único arquivo, [`parametros_modelo.json`](04-dados/analise/parametros_modelo.json), que os scripts seguintes leem.

### 3. Modelo conceitual

Documentado em [`03-modelo-conceitual/`](03-modelo-conceitual/modelo_conceitual.md), com diagrama de fluxo e grafo de eventos.

- **Entidade:** cliente (guarda o instante de chegada). **Recurso:** c caixas idênticos, com **fila única FIFO**.
- **Estado:** Q(t), clientes na fila, e B(t), caixas ocupados.
- **Eventos:** `CHEGADA` (agenda a próxima chegada; ocupa um caixa livre ou entra na fila) e `FIM` (libera o caixa; chama o primeiro da fila).
- **Entradas:** T_a ~ EXPO(1/λ) e S ~ LOGN(82,56; 50,09).
- **Saídas:** Wq, P(W > 300 s), percentil 90 da espera, Lq e utilização.
- **Simplificações:** fila única (S1, torna a espera otimista), c constante na janela (S2) e mesma distribuição de atendimento em todos os dias (S3).

O modelo analítico M/M/c não foi usado para responder às perguntas, porque supõe atendimento exponencial e regime estacionário. Ele serviu apenas como referência na verificação (D2).

![Grafo de eventos](03-modelo-conceitual/grafo_eventos.png)

### 4. Modelo computacional

O simulador ([`simulador.py`](05-modelo-computacional/python/simulador.py)) foi escrito do zero em Python (D7): calendário de eventos em heap (`heapq`), relógio, fila FIFO e acumuladores de área para Lq e utilização. Antes da escolha, foram comparados GenESyS, Arena, Ptolemy II e OpenModelica (Tabela 3 do relatório). Pesaram na decisão três pontos: rastrear o traço de eventos à mão, rodar 184 replicações em dezenas de cenários com sementes controladas e implementar as fórmulas analíticas da verificação no mesmo código. Em blocos do GenESyS/Arena, o modelo equivale a `Create → Assign → Seize → Record → Delay (LOGN) → Release → Dispose`.

### 5. Verificação e validação

Script: [`vv.py`](06-verificacao-validacao/vv.py). Evidências em [`06-verificacao-validacao/`](06-verificacao-validacao/README.md).

**Verificação (o modelo foi implementado corretamente?):**

| Teste | O que foi feito | Resultado |
|---|---|---|
| V1 | Caso determinístico (c = 2, 5 chegadas, atendimento fixo de 5 s), calendário calculado à mão | Traço idêntico: esperas (0, 0, 3, 3, 0) s |
| V2 | Condições extremas: demanda ínfima, 200 caixas e sobrecarga | Wq = 0 nos dois primeiros; fila cresce linearmente em sobrecarga |
| V3 | Comparação com M/M/c (Erlang C), c ∈ {9, 10, 12} | 17 de 18 comparações dentro do IC de 95%; a exceção é um evento com probabilidade 2×10⁻⁶ |
| V4 | Lei de Little (Lq = λ·Wq) | IC contém zero nos três casos |
| V5 | M/G/c lognormal × aproximação de Allen-Cunneen | Diferença de −3,2% e −0,6% |

**Validação (o modelo representa o sistema?):** como a espera não é observável, foram usadas evidências indiretas.

- **A1:** o tempo de atendimento é estável entre calibração e validação (KS p = 0,064).
- **A2 (validação preditiva):** o modelo calibrado em fevereiro foi rodado nas 6 janelas de mar–abr/2019 e comparado aos dados em duas medidas: utilização dos caixas e fração de atendimentos iniciados após ociosidade do caixa.
- **A3:** validade aparente, com utilização próxima de 1 no pico, como descrevem os autores dos dados.

A primeira rodada da A2 **reprovou** o modelo: ele previa 15,8% de atendimentos após ociosidade, contra 4,9% observados (p = 0,02). A investigação mostrou que o primeiro estimador de caixas abertos (operadores distintos em fatias de 15 min) contava duas vezes os operadores em troca de turno. O estimador foi refeito a partir da definição de caixa aberto, sem ajuste aos dados de validação (D6), e a segunda rodada deu 5,5% contra 4,9% (p = 0,82). A validação é **parcial**: o modelo serve para comparar cenários e dimensionar c, mas não para prever a espera de uma janela específica.

### 6. Experimentos

Plano em [`plano_experimentos.md`](07-experimentos/plano_experimentos.md); script em [`experimentos.py`](07-experimentos/experimentos.py).

- **Simulação terminante:** janela de pico de 3 h, com aquecimento de 30 min a partir do sistema vazio. O gráfico de Welch mostrou que, com ρ ≥ 0,95, não há regime estacionário dentro da janela (D9).
- **Replicações:** um estudo piloto (n = 10) indicou **184 replicações** para meia-largura do IC ≤ 10% da média (D10).
- **Números aleatórios comuns:** a replicação *i* usa a semente 20260000 + *i* em todos os cenários. Os efeitos foram estimados de forma pareada.
- **E1:** fatorial 2², com c ∈ {8, 9} × demanda {fev/2019, dez/2017}, efeitos principais e interação.
- **E2:** dimensionamento, com c de 7 a 12 nas duas demandas.
- **E3:** sensibilidade à forma da distribuição (lognormal × exponencial), à média do atendimento (±10%) e ao aquecimento (0, 30 e 60 min).

As saídas de cada replicação ficam em `07-experimentos/saidas/`, junto com os resumos e o log da execução.

### 7. Limitações

- A espera não pôde ser validada diretamente, e a validação é parcial.
- A hipótese de chegadas de Poisson não pôde ser testada.
- A fila única e o arredondamento de 7,71 para 8 caixas tornam as esperas **otimistas**; os valores de c recomendados devem ser lidos como mínimos.
- Aos sábados, o atendimento é cerca de 9% mais lento, e provavelmente são necessários 10 caixas também em fevereiro.
- Os dados vêm de uma única loja (Polônia, 2017–2019).

Trabalhos futuros: medir esperas reais, modelar filas separadas por caixa, calibrar o atendimento por dia da semana, modelar c variável ao longo do dia e reimplementar o modelo no GenESyS para comparação.

## Estrutura do repositório

```
01-gerenciamento/         termo de abertura, plano, registro de decisões (D1–D12), acompanhamento
02-especificacao/         especificação do sistema
03-modelo-conceitual/     modelo conceitual, diagrama de fluxo e grafo de eventos (.dot + .png)
04-dados/
  brutos/                 zip original dos autores (intocado) + SHA256SUMS
  tratados/               dados preparados (CSV)
  analise/                script de análise, ajustes, parâmetros do modelo (JSON), figuras
05-modelo-computacional/
  python/                 simulador SDOE (simulador.py)
06-verificacao-validacao/ script de V&V, evidências (CSV, JSON, figuras)
07-experimentos/          plano, script, saídas por replicação, resumos, figuras
08-relatorio/             relatório final (.md, .pdf, .docx)
scripts/reproduzir.sh     regenera tudo a partir dos dados brutos
```

## Como reproduzir

Requisitos: Python ≥ 3.10 com numpy, pandas, scipy e matplotlib. Para gerar o PDF, pandoc e xelatex (opcional).

```bash
pip install -r requirements.txt
bash scripts/reproduzir.sh
```

O script confere o hash dos dados brutos e executa, em ordem, a análise dos dados, a verificação e validação, os experimentos e a geração do PDF. As sementes são fixas, então os resultados se repetem a cada execução (com versões diferentes de numpy/scipy, podem aparecer diferenças apenas na 15ª casa decimal).

Também é possível usar o simulador diretamente:

```python
import sys; sys.path.insert(0, "05-modelo-computacional/python")
from simulador import Config, simular

r = simular(Config(lam=330.17/3600, c=9), seed=1)
print(r.Wq_medio, r.p_espera_maior(300), r.utilizacao)
```

## Licença e citação dos dados

O código e os textos deste repositório estão sob a licença MIT (ver [`LICENSE`](LICENSE)). Os dados em `04-dados/` pertencem aos seus autores e são distribuídos sob CC BY-NC (uso não comercial, com citação):

> ANTCZAK, T.; WERON, R. Point of Sale (POS) Data from a Supermarket: Transactions and Cashier Operations. *Data*, v. 4, n. 2, p. 67, 2019. DOI: [10.3390/data4020067](https://doi.org/10.3390/data4020067).

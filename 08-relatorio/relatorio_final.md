---
title: "Dimensionamento de caixas com atendente no horário de pico de um supermercado: um projeto técnico-científico de modelagem e simulação"
subtitle: "INE5425 – Modelagem e Simulação (UFSC, 2026-2) – MS6"
author: "Ewaldo"
date: "Dezembro de 2026"
lang: pt-BR
toc-title: "Sumário"
header-includes: |
  \setlength{\emergencystretch}{3em}
  \sloppy
  \usepackage[titles]{tocloft}
  \setlength{\cftbeforesecskip}{4pt}
  \setlength{\cftsecnumwidth}{2em}
  \setlength{\cftsubsecnumwidth}{2.8em}
---

\newpage

# Resumo

Este trabalho usa simulação discreta orientada a eventos (SDOE) para dimensionar o número de caixas com atendente que um supermercado deve manter abertos no horário de pico. O objetivo é encontrar o menor número de caixas que atende a uma meta de nível de serviço, definida como espera média na fila de até 60 s e no máximo 5% dos clientes esperando mais de 5 min. Como os sistemas de ponto de venda não registram a espera, o modelo foi construído a partir das grandezas que os dados registram, isto é, a vazão de clientes e o tempo de atendimento, usando dados públicos de um supermercado europeu: um período para calibração, outro para validação e um período de dezembro como cenário de demanda alta. O modelo foi implementado em um simulador SDOE próprio, escrito em Python, verificado contra a teoria de filas e validado de forma parcial, por meio de medidas indiretas. Os experimentos indicam que a configuração atual, de cerca de 8 caixas, não atende à meta, com espera média de 93 s. Na demanda típica de pico, são necessários 9 caixas e, na demanda de dezembro, 10. O efeito de abrir um caixa adicional é muito maior quando a demanda é alta, e o resultado é sensível ao tempo médio de atendimento: uma variação de 10% muda em uma unidade o número de caixas necessário. Por isso, reduzir o tempo de atendimento, por exemplo com um empacotador, tem efeito comparável ao de abrir mais um caixa.

Palavras-chave: Simulação discreta orientada a eventos. Teoria de filas. Dimensionamento de caixas. Supermercado. Python.

# Introdução e problema técnico-científico

Em supermercados, o horário de pico concentra boa parte do movimento do dia, e é nele que as filas nos caixas costumam se formar. A espera na fila é uma das principais causas de insatisfação dos clientes, e o número de caixas abertos é a forma mais direta que a loja tem de controlá-la. Abrir caixas demais, por outro lado, significa manter operadores ociosos. Por isso, a decisão de quantos caixas abrir no pico é tomada todos os dias e tem efeito tanto sobre o atendimento quanto sobre o custo de operação.

Essa decisão é difícil de tomar por observação direta. Quando a utilização dos caixas se aproxima de 100%, a espera cresce de forma fortemente não linear com a carga, de modo que um caixa a mais ou a menos pode mudar bastante o nível de serviço. Além disso, os sistemas de ponto de venda (PDV) registram o início e o fim de cada transação, mas não o momento em que o cliente entra na fila. A espera, que é justamente a grandeza de interesse, não aparece nos dados da loja.

A simulação permite contornar essas duas dificuldades. Um modelo construído a partir das grandezas que os dados registram, como a vazão de clientes e o tempo de atendimento, permite estimar a espera e avaliar configurações que ainda não foram usadas na loja, como abrir um caixa a mais ou enfrentar uma demanda maior. Neste trabalho, o modelo é construído e calibrado com dados reais e públicos de PDV de um supermercado europeu (Antczak & Weron, 2019).

O objetivo deste trabalho é determinar o menor número de caixas com atendente que atende a uma meta de nível de serviço no horário de pico, tanto na demanda típica quanto em um período de demanda alta. Para isso, o estudo busca responder às seguintes perguntas de investigação:

- P1: na configuração de pico observada, qual é a espera média e qual a proporção de clientes que espera mais de 5 min?
- P2: qual é o menor número de caixas que atende à meta na demanda típica de pico?
- P3: quantos caixas são necessários na demanda de pico de dezembro, e o efeito de abrir um caixa adicional depende da demanda?

Antes da execução dos experimentos, foram formuladas três hipóteses:

- H1: a configuração atual não atende à meta;
- H2: na demanda de dezembro, são necessários pelo menos 2 caixas a mais que na configuração atual;
- H3: há interação significativa entre o número de caixas e a demanda.

Como os dados não informam a meta de nível de serviço da empresa, o próprio estudo adotou uma meta (decisão D4): espera média na fila de no máximo 60 s e no máximo 5% dos clientes esperando mais de 300 s, isto é, Wq ≤ 60 s e P(W > 300 s) ≤ 5%. As duas condições são avaliadas pelo limite superior do IC de 95%, o que torna o critério conservador.

# Fundamentação científica e gerenciamento do projeto

O projeto seguiu o ciclo do método científico aplicado a projetos de simulação: formulação do problema e das hipóteses, especificação do sistema, construção do modelo conceitual, obtenção e análise dos dados, implementação do modelo computacional, verificação e validação, experimentação, análise dos resultados e encerramento.

O gerenciamento do projeto foi documentado em quatro artefatos. O termo de abertura reúne o problema, a justificativa, as perguntas de investigação, os objetivos, as hipóteses, os interessados, os requisitos, as restrições e os critérios de sucesso. O plano do projeto define o escopo, uma estrutura analítica com 11 atividades, o cronograma, os recursos e 6 riscos, cada um com uma resposta planejada. O registro de decisões documenta as 12 decisões tomadas ao longo do projeto, com as alternativas consideradas e a justificativa de cada escolha. O andamento das atividades foi acompanhado em um registro próprio e no histórico de versões. Esses documentos acompanham o relatório, junto com os demais artefatos do projeto.

Um dos riscos previstos se concretizou: a ausência de registros de chegada e de espera nos dados (R3). Por isso, a taxa de chegada foi estimada pela vazão de clientes no pico, e a validação foi feita com medidas que podem ser observadas nos dados.

# Sistema de interesse

O sistema estudado é a zona de caixas com atendente de um supermercado de uma grande rede europeia, localizado no sul da Polônia, nas janelas de pico indicadas pelos autores dos dados: quintas-feiras das 10h às 13h e sextas e sábados das 11h às 14h. O sistema começa na chegada do cliente à zona de caixas e termina no fim do pagamento. Os caixas de autoatendimento, a área de compras e a escala de turnos dos operadores ficam fora do escopo. A especificação completa, com fronteiras, interfaces, componentes, condições de operação e a separação entre fatos, hipóteses, simplificações e desconhecidos, foi documentada separadamente e acompanha o relatório.

A Tabela 1 resume as condições de operação no pico nos três períodos usados no estudo.

Tabela 1 – Condições de operação no pico (média das 6 janelas de cada período).

| Grandeza | fev/2019 (calibração) | mar–abr/2019 (validação) | dez/2017 (demanda alta) |
|---|---|---|---|
| Transações/h (λ) | 330,2 | 303,1 | 391,1 |
| Caixas abertos efetivos | 7,71 | 7,30 | 8,89 |
| Tempo de atendimento médio (s) | 82,4 | 84,1 | 80,7 |
| Utilização observada | 0,98 | 0,97 | 0,99 |

Fonte: Elaborado pelo autor.

A utilização observada, próxima de 1 nos três períodos, confirma o que os autores dos dados descrevem: no pico, os caixas raramente ficam ociosos.

# Dados: obtenção, qualidade, preparação e análise

Os dados utilizados são os de Antczak e Weron (2019), *Point of Sale (POS) Data from a Supermarket: Transactions and Cashier Operations*, publicados na revista Data sob licença CC-BY-NC. O arquivo original foi preservado sem alterações, com hash SHA-256 para conferência, e todo o tratamento dos dados é feito por script, sem edição manual.

## Qualidade e limpeza

Após a filtragem dos caixas com atendente e das janelas de pico, restaram 5.943 transações em fevereiro de 2019. Dessas, 178 (3%) foram descartadas por terem BreakTime negativo, que indica erro de registro, ou acima de 60 s, que indica ociosidade do caixa, o que deixou 5.765 tempos de atendimento. Na análise exploratória, constatou-se que o campo TranID codifica o número do caixa com tamanho variável e é ambíguo; por isso, o operador foi adotado como identificador do servidor.

## Variáveis de entrada

O tempo de atendimento foi definido como S = TranTime + BreakTime. O TranTime não inclui o troco nem o ensacamento, e um BreakTime curto corresponde justamente a essa parte do atendimento (D3).

Como não há desistência, a taxa de chegada é igual à vazão de transações no pico: λ = 330,2 clientes/h, o que corresponde a um tempo médio entre chegadas de 10,90 s. As chegadas não são registradas nos dados, e foi adotada a hipótese de chegadas de Poisson (H-A1). A hipótese é plausível porque o fluxo que chega aos caixas resulta da superposição de muitos clientes independentes, e é a mesma sugerida pelos autores dos dados. As contagens de saídas em intervalos de 5 min têm índice de dispersão de 1,31, valor compatível com um processo de Poisson somado à variação de taxa entre os dias.

O número de caixas abertos foi estimado pelo tempo ativo de cada operador, considerando que uma pausa maior que 300 s encerra o período de caixa aberto (estimador v2, D6). Em fevereiro de 2019, a média foi de 7,71 caixas.

## Ajuste de distribuições

Quatro distribuições candidatas foram ajustadas ao tempo de atendimento por máxima verossimilhança (Tabela 2 e Figura 1). A lognormal obteve o menor AIC e foi a única não rejeitada pelo teste KS na amostra completa (p = 0,14), resultado relevante considerando que, com n = 5.765, o teste tende a rejeitar diferenças pequenas. A exponencial é claramente rejeitada, já que o CV observado é de 0,59, e não 1.

Tabela 2 – Ajuste do tempo de atendimento (fev/2019, pico).

| Distribuição | Média (s) | DP (s) | KS D | KS p | AIC |
|---|---|---|---|---|---|
| Lognormal | 82,56 | 50,09 | 0,015 | 0,138 | 58.757 |
| Gama | 82,38 | 44,73 | 0,041 | < 0,001 | 58.967 |
| Weibull | 82,87 | 46,98 | 0,061 | < 0,001 | 59.530 |
| Exponencial | 82,38 | 82,38 | 0,243 | < 0,001 | 62.395 |

Fonte: Elaborado pelo autor.

O tempo de atendimento é estável entre fevereiro e março–abril de 2019 (KS de duas amostras, D = 0,025, p = 0,064). Dezembro de 2017 difere ligeiramente (D = 0,034, p = 0,001), com média 2% menor.

Figura 1 – Histograma do tempo de atendimento e densidades ajustadas.

![](../04-dados/analise/figuras/histograma_ajustes.png){width=85%}

Fonte: Elaborado pelo autor.

# Modelo conceitual

O sistema foi modelado com o paradigma de simulação discreta orientada a eventos (SDOE). O estado do sistema é dado pelo número de clientes na fila e pelo número de caixas ocupados, e só muda em dois momentos: na chegada de um cliente e no fim de um atendimento. Além disso, as entradas são estocásticas, o período estudado é terminante e o tempo de atendimento não segue uma exponencial. O modelo analítico M/M/c, que seria a alternativa mais simples, só é exato com atendimento exponencial e em regime estacionário. Por isso, ele não foi usado para responder às perguntas do estudo, mas apenas como referência na verificação do modelo de simulação (D2).

O modelo tem uma entidade, o cliente, que guarda o instante em que chegou à fila, e um recurso, o conjunto de caixas, com capacidade c. Todos os clientes esperam em uma fila única, atendida em ordem de chegada (FIFO). As variáveis de estado são Q(t), o número de clientes na fila no instante t, e B(t), o número de caixas ocupados. O tempo entre chegadas segue uma exponencial, T_a ~ EXPO(1/λ), e o tempo de atendimento segue uma lognormal com média de 82,56 s e desvio-padrão de 50,09 s, S ~ LOGN(82,56; 50,09). Para cada cliente, o modelo registra o tempo de espera na fila, a partir do qual são calculadas a espera média Wq, a proporção de clientes que esperam mais de 300 s, P(W > 300 s), e o tamanho médio da fila Lq. O modelo também registra a utilização dos caixas e, para uso na validação, se o caixa estava ocioso antes de cada atendimento.

O comportamento do modelo é definido por dois eventos. Quando um cliente chega, a chegada seguinte é agendada; se houver um caixa livre, o atendimento começa imediatamente e, caso contrário, o cliente entra no fim da fila. Quando um atendimento termina, o caixa é liberado e, se houver clientes esperando, o primeiro da fila começa a ser atendido. O diagrama de fluxo do modelo é apresentado na Figura 2, e o grafo de eventos, na Figura 3.

Figura 2 – Diagrama de fluxo do modelo conceitual.

![](../03-modelo-conceitual/diagrama_fluxo.png){width=100%}

Fonte: Elaborado pelo autor.

Figura 3 – Grafo de eventos.

![](../03-modelo-conceitual/grafo_eventos.png){width=60%}

Fonte: Elaborado pelo autor.

O modelo adota três simplificações. A primeira (S1) é o uso de uma fila única para todos os caixas, quando, no supermercado, cada caixa tem a sua fila. Essa simplificação deixa a espera simulada menor que a real, de modo que os resultados funcionam como um limite inferior. A segunda (S2) é manter o número de caixas constante durante toda a janela de pico. A terceira (S3) é usar a mesma distribuição de tempo de atendimento em todos os dias da semana.

O modelo também se apoia em três hipóteses sobre o sistema, que não puderam ser testadas diretamente com os dados disponíveis. A primeira (H-A1) é que as chegadas seguem um processo de Poisson. A segunda (H-A2) é que os tempos de atendimento são independentes entre si e independentes das chegadas. A terceira (H-A3) é que nenhum cliente desiste da fila ou troca de fila.

# Ferramentas e modelo computacional

Para a escolha da ferramenta, foram comparadas as alternativas vistas na disciplina (Tabela 3).

Tabela 3 – Comparação das ferramentas de simulação consideradas.

| Critério | GenESyS | Arena | Ptolemy II | OpenModelica | Python (SDOE própria) |
|---|---|---|---|---|---|
| Suporte nativo a SDOE | sim | sim | parcial (domínio DE) | não (foco em contínuo) | manual |
| Uso na disciplina | simulador principal (Unidade 6) | livro do Kelton | Unidade 3 | não | não |
| Licença | livre | comercial (versão estudante limitada) | livre | livre | livre |
| Execução em lote com sementes controladas | sim | sim | limitada | — | sim |
| Transparência para verificação | código aberto | fechado | código aberto | código aberto | total |

Fonte: Elaborado pelo autor.

O estudo foi implementado em Python, com um simulador SDOE escrito do zero (D7). Três critérios pesaram na escolha. O primeiro é a transparência para verificação: cada evento do calendário pode ser rastreado e conferido à mão, como no teste V1. O segundo é a execução em lote: o estudo exige 184 replicações em dezenas de cenários, com sementes controladas e números aleatórios comuns entre os cenários, o que é direto em código próprio. O terceiro é poder implementar, no mesmo código, as fórmulas analíticas usadas na verificação (Erlang C e Allen-Cunneen). O custo dessa escolha é que um simulador próprio não tem a confiabilidade de uma ferramenta já testada, e por isso a verificação (Seção 8.1) recebeu atenção especial.

O GenESyS, ambiente SDOE da disciplina, seria a alternativa natural e tem os módulos de que o modelo precisa, mas a execução em lote de muitos cenários com números aleatórios comuns e a inspeção do traço de eventos são mais trabalhosas nele. O Ptolemy II e o OpenModelica foram descartados porque o sistema é discreto, e o Arena, pela licença limitada.

Em termos dos módulos de simuladores de blocos como o GenESyS e o Arena, o modelo equivale à sequência Create → Assign → Seize → Record (espera) → Delay (LOGN) → Release → Dispose. O tempo é medido em segundos, com aquecimento de 1.800 s, replicação de 12.600 s e 184 replicações por cenário. Todos os parâmetros são lidos de um único arquivo, gerado pela análise de dados.

O simulador tem calendário de eventos em heap, relógio, fila FIFO e acumuladores de área. A lognormal é parametrizada pela média e pelo desvio-padrão da própria distribuição, como a função LOGN do GenESyS e do Arena. Os experimentos usam números aleatórios comuns, isto é, a replicação *i* usa a mesma semente em todos os cenários.

# Verificação, validação e credibilidade

Esta seção apresenta os testes de verificação (Seção 8.1) e a validação do modelo (Seção 8.2).

## Verificação

A verificação busca confirmar se o modelo foi implementado corretamente. Foram feitos cinco testes.

O primeiro (V1) é um teste determinístico com traço de eventos. Foi montado um caso com 2 caixas, chegadas em 0, 1, 2, 3 e 10 s e atendimento fixo de 5 s, e o calendário de eventos foi executado à mão. As esperas esperadas são (0, 0, 3, 3, 0) s, com Lq = 6/100, e o simulador reproduziu exatamente esses valores.

O segundo (V2) testa condições extremas. Com demanda ínfima, Wq = 0, assim como com 200 caixas. Em sobrecarga (c = 6, ρ = 1,26), Lq cresce de forma aproximadamente linear com a duração: 33, 65 e 98 clientes em 1, 2 e 3 h.

O terceiro (V3) compara o simulador com a teoria M/M/c (Erlang C), usando atendimento exponencial, c ∈ {9, 10, 12} e 30 replicações de 20 h. Foram comparados Wq, P(W > 0), Lq, P(W > 60 s), P(W > 200 s) e a lei de Little. Em 17 das 18 comparações, o valor teórico ficou dentro do IC de 95%, com erro relativo de até 4,4% nas médias. A exceção é P(W > 200 s) com c = 12, cuja probabilidade teórica é de 2×10⁻⁶, o que corresponde a cerca de 0,4 ocorrência esperada em 198 mil clientes. Não observar nenhuma ocorrência é compatível com a teoria; o teste apenas não tem poder para um evento tão raro.

O quarto (V4) testa a lei de Little: o IC de 95% de Lq − λ·Wq contém o zero nos três casos. O quinto (V5) compara o modelo M/G/c com atendimento lognormal à aproximação de Allen-Cunneen, com diferenças de −3,2% (c = 9) e −0,6% (c = 10), dentro da precisão conhecida da aproximação. O modelo foi aprovado nos cinco testes.

## Validação

A validação busca confirmar se o modelo representa o sistema para o uso pretendido. Como a espera não é observável nos dados (U1), a principal saída do modelo não pode ser validada diretamente, e foram usadas três evidências independentes.

A primeira (A1) é a estabilidade das entradas: a distribuição do tempo de atendimento não difere significativamente entre o período de calibração e o de validação (KS p = 0,064).

A segunda (A2) é uma validação preditiva nas 6 janelas de março e abril de 2019, que não foram usadas na calibração. Para cada janela, o modelo foi executado com a λ e o c daquela janela e com o atendimento calibrado em fevereiro, e foram comparadas duas medidas presentes nos dados: a utilização dos caixas e a fração de atendimentos iniciados após ociosidade do caixa (BreakTime > 60 s). Esta segunda medida é a mais exigente, porque depende da dinâmica da fila e do processo de chegada, e não apenas das médias.

A terceira (A3) é a validade aparente: o modelo reproduz o comportamento descrito pelos autores dos dados, com utilização próxima de 1 no pico e ociosidade rara.

Na primeira rodada de validação, o modelo foi reprovado. Com o estimador v1 de caixas abertos, que conta os operadores distintos em fatias de 15 min, o modelo previu 15,8% de atendimentos após ociosidade, contra 4,9% observados (t pareado, p = 0,02). A investigação mostrou que o v1 contava duas vezes os operadores que trocavam de turno dentro da fatia e, com isso, superestimava c. O estimador foi refeito a partir da própria definição de caixa aberto, usando o tempo ativo de cada operador, sem nenhum ajuste aos dados de validação (D6). Na segunda rodada, a fração prevista foi de 5,5%, contra 4,9% observados (p = 0,82), e a utilização teve erro médio de −3,0 pontos percentuais (p = 0,25), como mostra a Tabela 4.

Tabela 4 – Validação preditiva em mar–abr/2019 com os dois estimadores de caixas abertos.

| Estimador de c | Utilização: erro médio (p) | Fração após ociosidade: simulado × observado (p) |
|---|---|---|
| v1 (fatias de 15 min) | −1,0 p.p. (0,69) | 15,8% × 4,9% (0,02) |
| v2 (tempo ativo) | −3,0 p.p. (0,25) | 5,5% × 4,9% (0,82) |

Fonte: Elaborado pelo autor.

Figura 4 – Validação preditiva por janela (estimador v2).

![](../06-verificacao-validacao/figuras/A2_validacao_preditiva.png){width=100%}

Fonte: Elaborado pelo autor.

A validação é parcial. Na média das janelas, o modelo é compatível com os dados nas duas medidas, mas, analisando janela por janela, só em 1 das 6 a fração observada fica dentro do IC simulado (Figura 4). As discrepâncias têm duas causas identificáveis. A primeira é que o c do modelo precisa ser inteiro: arredondar 6,49 para 6, como na janela de 29/03, deixa o sistema simulado quase saturado. A segunda é que, aos sábados, o atendimento é mais lento (E[S] entre 88 e 95 s, contra 82,6 s na calibração), e o modelo subestima a utilização e superestima a ociosidade nesses dias.

Com isso, o modelo é adequado para comparar cenários e dimensionar c na demanda típica de pico, mas não para prever a espera de uma janela específica. Os valores absolutos de Wq devem ser lidos como estimativas otimistas, por causa da fila única (S1) e do arredondamento do c atual de 7,71 para 8 (D11).

# Experimentação e análise dos resultados

Esta seção apresenta o planejamento dos experimentos (Seção 9.1) e os resultados do fatorial (Seção 9.2), do dimensionamento (Seção 9.3) e da análise de sensibilidade (Seção 9.4).

## Planejamento

A simulação é terminante, com uma janela de pico de 3 h e aquecimento de 30 min a partir do sistema vazio. O gráfico de Welch (Figura 5) mostra que, nos cenários com ρ ≤ 0,90, a espera se estabiliza em cerca de 30 min. Já com ρ ≥ 0,95, a espera cresce durante toda a janela, ou seja, não há regime estacionário dentro do horizonte simulado. Por isso, foi incluído um teste de sensibilidade ao aquecimento no experimento E3.

O número de replicações foi definido por um estudo piloto com n = 10 no cenário atual, que resultou em Wq = 77,2 s e desvio-padrão de 46,2 s. Para obter uma meia-largura de no máximo 10% da média, são necessárias 184 replicações, valor adotado em todos os cenários (D10). Para reduzir a variância nas comparações, foram usados números aleatórios comuns entre os cenários, e os efeitos foram estimados por replicação, de forma pareada. As medidas de desempenho são Wq, P(W > 300 s), o percentil 90 da espera, Lq e a utilização, todas com IC de 95% pela distribuição t de Student.

Foram realizados três experimentos:

- E1: fatorial 2², com c ∈ {8, 9} e demanda de fev/2019 ou de dez/2017;
- E2: dimensionamento, com c variando de 7 a 12 nas duas demandas;
- E3: sensibilidade à forma da distribuição de atendimento (lognormal ou exponencial), à média de atendimento (±10%) e ao aquecimento (0, 30 e 60 min).

Figura 5 – Gráfico de Welch (50 replicações, escala logarítmica).

![](../07-experimentos/figuras/E0_welch_aquecimento.png){width=100%}

Fonte: Elaborado pelo autor.

## E1: fatorial 2²

A Tabela 5 apresenta os resultados dos quatro cenários do fatorial, e a Tabela 6, os efeitos principais e a interação sobre Wq.

Tabela 5 – Resultados do experimento E1 (médias ± meia-largura do IC de 95%, 184 replicações).

| c | Demanda | Wq (s) | P(W > 5 min) | Utilização | Percentil 90 da espera (s) | Meta |
|---|---|---|---|---|---|---|
| 8 | fev/2019 | 92,6 ± 8,5 | 5,5% ± 1,7 | 0,943 | 206 | não |
| 8 | dez/2017 | 786,5 ± 32,0 | 88,2% ± 2,0 | 1,000 | 1.254 | não |
| 9 | fev/2019 | 20,8 ± 1,6 | 0,0% | 0,839 | 67 | sim |
| 9 | dez/2017 | 194,1 ± 18,8 | 22,7% ± 3,7 | 0,978 | 350 | não |

Fonte: Elaborado pelo autor.

Tabela 6 – Efeitos principais e interação sobre Wq, estimados por replicação (pareados, com números aleatórios comuns).

| Efeito sobre Wq | Estimativa (s) | IC de 95% | p |
|---|---|---|---|
| Caixas (8 → 9) | −332,1 | ± 15,4 | < 10⁻⁹⁰ |
| Demanda (fev → dez) | +433,6 | ± 19,8 | < 10⁻⁹⁰ |
| Interação caixas × demanda | −260,3 | ± 12,9 | < 10⁻⁹⁰ |

Fonte: Elaborado pelo autor.

A interação é forte e significativa (Figura 6). Um caixa adicional reduz Wq em 72 s na demanda de fevereiro e em 592 s na demanda de dezembro, de modo que os efeitos principais não devem ser interpretados isoladamente. Esse comportamento é o previsto pela teoria de filas: perto da saturação, cada unidade de capacidade adicional tem efeito desproporcional sobre a espera.

Figura 6 – Gráfico de interação (Wq em escala logarítmica).

![](../07-experimentos/figuras/E1_interacao.png){width=60%}

Fonte: Elaborado pelo autor.

## E2: dimensionamento

A Tabela 7 e a Figura 7 mostram Wq para c entre 7 e 12 nas duas demandas. Na demanda de fevereiro, 9 caixas é o menor valor que atende à meta; na de dezembro, são necessários 10.

Tabela 7 – Wq (IC de 95%) por número de caixas no experimento E2.

| c | ρ (fev) | Wq fev/2019 (s) | Meta | ρ (dez) | Wq dez/2017 (s) | Meta |
|---|---|---|---|---|---|---|
| 7 | 1,08 | 579 ± 33 | não | 1,28 | 1.591 ± 34 | não |
| 8 | 0,95 | 92,6 ± 8,5 | não | 1,12 | 787 ± 32 | não |
| 9 | 0,84 | 20,8 ± 1,6 | sim | 1,00 | 194 ± 19 | não |
| 10 | 0,76 | 7,5 ± 0,5 | sim | 0,90 | 35,4 ± 2,5 | sim |
| 11 | 0,69 | 3,1 ± 0,2 | sim | 0,82 | 12,4 ± 0,8 | sim |
| 12 | 0,63 | 1,4 ± 0,1 | sim | 0,75 | 5,0 ± 0,3 | sim |

Fonte: Elaborado pelo autor.

Figura 7 – Dimensionamento: Wq e proporção de clientes com espera acima de 5 min.

![](../07-experimentos/figuras/E2_dimensionamento.png){width=100%}

Fonte: Elaborado pelo autor.

## E3: sensibilidade

A Tabela 8 mostra como Wq e a decisão de dimensionamento mudam com a modelagem do atendimento.

Tabela 8 – Sensibilidade à modelagem do atendimento (demanda de fev/2019).

| Variante | Wq com c = 8 (s) | Wq com c = 9 (s) | Menor c que atende à meta |
|---|---|---|---|
| Lognormal (base) | 92,6 ± 8,5 | 20,8 ± 1,6 | 9 |
| Exponencial | 120,8 ± 15,6 | 32,9 ± 3,0 | 9 |
| Média de atendimento −10% | 25,9 ± 2,5 | 8,2 ± 0,5 | 8 |
| Média de atendimento +10% | 376,6 ± 30,5 | 64,9 ± 5,9 | 10 |

Fonte: Elaborado pelo autor.

Com aquecimento de 0, 30 e 60 min, os valores de Wq mudam nos cenários quase saturados (para c = 9 com demanda de dezembro, 160, 194 e 219 s), mas nenhum cenário muda de classificação em relação à meta. As conclusões de dimensionamento, portanto, não dependem do estado inicial do sistema, que é desconhecido.

A troca da lognormal pela exponencial altera Wq entre 30 e 60%, mas não altera a decisão. A média do atendimento, ao contrário, altera a decisão: uma variação de ±10% desloca em uma unidade o número de caixas necessário. Isso tem duas consequências práticas. Aos sábados, quando o atendimento é cerca de 9% mais lento (89,9 s em média nas 4 janelas de sábado de 2019), é provável que sejam necessários 10 caixas também em fevereiro. Além disso, reduzir o tempo de atendimento em 10%, por exemplo com um empacotador, tem efeito comparável ao de abrir mais um caixa.

# Discussão

Quanto às perguntas de investigação, na configuração atual (c = 8, que já é uma aproximação otimista dos 7,71 caixas efetivos) obteve-se Wq = 92,6 ± 8,5 s e P(W > 5 min) = 5,5% ± 1,7%, e 10% dos clientes esperam mais de 206 s (P1). Na demanda de fevereiro, 9 caixas atendem à meta com folga, com Wq = 20,8 s e praticamente nenhum cliente esperando mais de 5 min (P2). Na demanda de dezembro, são necessários 10 caixas (Wq = 35,4 ± 2,5 s), e o efeito de um caixa adicional depende fortemente da demanda, com interação de −260 s (P3).

As três hipóteses foram corroboradas. Para H1, Wq = 92,6 s é maior que 60 s, e o limite superior de P(W > 5 min) é de 7,2%, acima de 5%. Como a loja opera, na prática, com menos de 8 caixas efetivos, a situação real tende a ser pior que a simulada. Para H2, a demanda de dezembro exige 10 caixas, 2 a mais que os 8 atuais. Para H3, a interação é significativa (p < 10⁻⁹⁰), e o efeito de um caixa adicional é 8 vezes maior com demanda alta.

A Tabela 9 relaciona cada pergunta à hipótese correspondente, ao experimento que a testa, à evidência produzida e à conclusão.

Tabela 9 – Matriz de rastreabilidade.

| Pergunta | Hipótese | Experimento | Evidência | Conclusão |
|-----|---|-----|-----------|---------|
| P1 | H1 | E1 (c = 8, fev) | Tabela 5 | Meta não atendida (Wq = 92,6 ± 8,5 s) |
| P2 | — | E2 (fev) | Tabela 7 | Mínimo de 9 caixas |
| P3 | H2 | E2 (dez) | Tabela 7 | Mínimo de 10 caixas (+2) |
| P3 | H3 | E1 (fatorial 2²) | Tabela 6 | Interação de −260 ± 13 s |
| Robustez | — | E3 | Tabela 8 | Decisão robusta ao aquecimento e à forma da distribuição; sensível à média de S |
| Credibilidade | — | V1–V5, A1–A2 | Seção 8, Tabela 4 | Verificado; validação parcial |

Fonte: Elaborado pelo autor.

## Limitações e ameaças à validade

O estudo tem as seguintes limitações:

1. A espera não é observável nos dados (U1), e a saída principal do modelo não pôde ser validada diretamente. A validação usou medidas indiretas e foi parcial.
2. A hipótese de chegadas de Poisson (H-A1) não pôde ser testada diretamente. Chegadas mais variáveis aumentariam as esperas.
3. A fila única (S1) subestima a espera em relação a filas separadas por caixa.
4. O número de caixas do modelo é inteiro e constante (S2), enquanto no sistema real ele varia ao longo da janela.
5. Foi usada uma única distribuição de atendimento para todos os dias (S3), e os sábados se afastam dela.
6. Os dados vêm de um único supermercado, na Polônia, entre 2017 e 2019. A aplicação a outras lojas exige recalibração.
7. A meta de nível de serviço foi definida pelo estudo, e não pela empresa.
8. O simulador foi escrito pelo autor e não foi comparado com uma segunda implementação independente. A confiança na implementação se apoia nos testes V1 a V5.

Os itens 3 e 4 tornam as esperas estimadas otimistas, e os valores de c recomendados devem ser lidos como mínimos.

# Conclusões e recomendações

O modelo, verificado e parcialmente validado com dados reais, indica que a configuração atual de pico, com cerca de 8 caixas, está no limite da saturação e não atende à meta. No pico típico (média das janelas de quinta a sábado), o mínimo recomendado é de 9 caixas. No pico de demanda alta de dezembro e, provavelmente, aos sábados, são necessários 10. Reduzir o tempo de atendimento em 10% tem efeito equivalente ao de abrir um caixa adicional.

Como continuação do estudo, recomenda-se:

1. coletar uma amostra de esperas reais, para validar Wq diretamente;
2. modelar filas separadas com escolha da menor fila;
3. calibrar o tempo de atendimento por dia da semana;
4. modelar c variável ao longo do dia, em conjunto com a escala de operadores;
5. implementar o modelo também em um simulador consolidado, como o GenESyS, e comparar os resultados com os do simulador próprio.

# Documentação, encerramento e lições aprendidas

O projeto foi organizado para ser reprodutível. Um único script confere a integridade dos dados brutos e gera novamente todas as tabelas, figuras e este relatório, de modo que todos os números aqui apresentados podem ser reproduzidos com um único comando. As sementes aleatórias são fixas, os parâmetros dos dois modelos vêm da mesma fonte, e o histórico de versões foi mantido no git.

As principais lições aprendidas no projeto foram:

1. A reprovação na primeira rodada de validação foi a etapa mais informativa do projeto, pois revelou um viés no estimador de caixas abertos que nenhuma verificação interna teria detectado.
2. A comparação do simulador com a teoria de filas tem custo baixo e é muito eficaz para detectar erros de implementação.
3. A conferência das saídas contra o planejamento revelou um defeito no script, em que o número de replicações estava fixado no valor padrão do argumento (D12).
4. Perto da saturação, incertezas pequenas na entrada, como ±10% no atendimento ou o arredondamento de c, dominam o resultado. Por isso, a análise de sensibilidade deve fazer parte da resposta, e não ficar em um apêndice.
5. A separação, desde o início, entre os dados de calibração e de validação evitou uma validação circular.

O projeto foi encerrado com as seguintes pendências, que não puderam ser resolvidas com os dados e o prazo disponíveis e que limitam o alcance das conclusões:

1. A espera na fila, principal saída do modelo, não foi validada diretamente, porque os dados não a registram. Resolver essa pendência exige uma coleta de campo com cronometragem de esperas no pico.
2. A hipótese de chegadas de Poisson (H-A1) não foi testada, pois os dados não registram o instante de chegada à fila.
3. O tempo de atendimento não foi calibrado por dia da semana. A indicação de que são necessários 10 caixas aos sábados vem da análise de sensibilidade e não foi confirmada por um cenário próprio.
4. O simulador não foi comparado com uma segunda implementação independente, como um modelo no GenESyS. A correção da implementação se apoia nos testes V1 a V5.
5. A meta de nível de serviço foi definida pelo estudo e não foi validada com a empresa. Uma meta diferente pode alterar o número de caixas recomendado.

# Referências

ANTCZAK, T.; WERON, R. Point of Sale (POS) Data from a Supermarket: Transactions and Cashier Operations. *Data*, v. 4, n. 2, p. 67, 2019. DOI: 10.3390/data4020067.

GENESYS – Generic and Expansible System Simulator. Disponível em: <https://github.com/rlcancian/Genesys-Simulator>. Acesso em: 1 dez. 2026.

KELTON, W. D.; SADOWSKI, R. P.; ZUPICK, N. B. *Simulation with Arena*. 6. ed. New York: McGraw-Hill, 2015.

LAW, A. M.; KELTON, W. D. *Simulation Modeling and Analysis*. 5. ed. New York: McGraw-Hill, 2015.

MONTGOMERY, D. C. *Design and Analysis of Experiments*. 6. ed. Hoboken: Wiley, 2005.

UNIVERSIDADE FEDERAL DE SANTA CATARINA. *Modelagem e Simulação de Sistemas*. Livro da disciplina INE5425 (Caps. 2–4 e 12–16).

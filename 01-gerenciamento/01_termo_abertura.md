# Termo de Abertura do Projeto

**Projeto:** Dimensionamento dos caixas com atendente de um supermercado no horário de pico, por simulação discreta orientada a eventos
**Disciplina:** INE5425 — Modelagem e Simulação (UFSC, 2026-2) — MS6
**Responsável (analista):** Ewaldo
**Data de abertura:** 28/11/2026  **Data de encerramento prevista:** 03/12/2026, 22h

## 1. Contexto e problema técnico-científico

As filas nos caixas são a principal queixa de clientes de supermercado. O gestor de loja precisa decidir quantos caixas com atendente manter abertos no pico. Com caixas de menos, a espera cresce de forma muito não linear quando a utilização se aproxima de 1. Com caixas demais, o custo de pessoal sobe e os operadores ficam ociosos.

O problema investigado é **quantificar a relação entre o número de caixas abertos, o nível de demanda e o tempo de espera dos clientes no pico**, a partir de dados reais de um supermercado, e determinar o **menor número de caixas** que atende a uma meta de nível de serviço.

## 2. Justificativa

- Tem relevância prática: o dimensionamento de caixas é uma decisão recorrente (diária ou semanal) e afeta a satisfação do cliente e o custo operacional.
- Tem relevância metodológica: a espera não é observável diretamente nos dados de PDV (ponto de venda), porque o sistema só registra o início e o fim da transação. Por isso, a simulação é necessária para estimá-la.
- Há dados públicos de alta qualidade, com registros de PDV de um supermercado real (Antczak & Weron, 2019), o que permite calibrar e validar o modelo com um período de dados que não foi usado na calibração.
- O sistema é simples o bastante para ser estudado com rigor completo no prazo disponível, como sugere o enunciado.

## 3. Perguntas de investigação

- **P1.** Com a demanda típica de pico observada (fev/2019) e o número de caixas efetivamente abertos, qual é o tempo médio de espera na fila (Wq) e a proporção de clientes que esperam mais de 5 minutos?
- **P2.** Qual é o menor número de caixas que atende à meta de nível de serviço com a demanda de pico de fev/2019?
- **P3.** Com a demanda de pico de dezembro (dez/2017, cerca de 18% maior), quantos caixas são necessários? O benefício de abrir um caixa adicional depende do nível de demanda?

## 4. Objetivos

- **Geral:** construir, verificar, validar e usar um modelo de simulação da zona de caixas com atendente para apoiar o dimensionamento no pico.
- **Específicos:**
  - O1. Caracterizar chegadas, tempos de atendimento e número de caixas abertos a partir dos dados de PDV.
  - O2. Construir o modelo conceitual e implementá-lo no GenESyS, com uma implementação de referência independente em Python.
  - O3. Verificar o modelo (teste determinístico, condições extremas, teoria de filas M/M/c) e validá-lo contra dados não usados na calibração.
  - O4. Executar experimentos planejados (fatorial 2², dimensionamento e sensibilidade) com análise estatística adequada.
  - O5. Documentar o estudo de forma rastreável e reprodutível.

## 5. Hipóteses

Estas hipóteses foram formuladas antes dos experimentos, a partir da caracterização dos dados:

- **H1.** Com a configuração de pico observada em fev/2019, a meta de nível de serviço **não** é atendida.
- **H2.** Com a demanda de pico de dez/2017, são necessários **pelo menos 2 caixas a mais** que na configuração atual para atender à meta.
- **H3.** Há **interação** entre o número de caixas e a demanda: o benefício de abrir um caixa adicional é maior sob demanda alta.

## 6. Requisitos, restrições e critérios de sucesso

**Meta de nível de serviço (requisito do estudo):** espera média na fila **Wq ≤ 60 s** e **P(espera > 300 s) ≤ 5%**, ambas avaliadas pelo limite superior do IC de 95%. Não há meta oficial do supermercado nos dados. Esta meta foi adotada como requisito do estudo, segue valores usuais de varejo e foi registrada no log de decisões (D4).

| Tipo | Item |
|---|---|
| Requisito | Usar dados reais e públicos, preservando os originais e sua proveniência |
| Requisito | Implementar o modelo no simulador da disciplina (GenESyS), com pelo menos um paradigma estudado (SDOE) |
| Requisito | Toda conclusão deve vir acompanhada de intervalo de confiança e das limitações |
| Restrição | Os dados não registram a chegada dos clientes à fila nem a espera (só início e fim da transação) |
| Restrição | Projeto individual, sem orçamento |
| Critério de sucesso | Modelo verificado (testes V1 a V5 aprovados) |
| Critério de sucesso | Validação contra o período não usado na calibração, com resultado documentado (favorável ou não) |
| Critério de sucesso | Perguntas P1 a P3 respondidas com IC de 95% e hipóteses H1 a H3 testadas |
| Critério de sucesso | Pacote reprodutível: um comando regenera todas as tabelas e figuras |

## 7. Interessados

| Interessado | Interesse | Papel no estudo |
|---|---|---|
| Gerente de loja (cliente hipotético do estudo) | Dimensionar a escala de caixas no pico | Destinatário das conclusões |
| Clientes do supermercado | Esperar pouco na fila | Representados pela meta de nível de serviço |
| Operadores de caixa | Carga de trabalho e escala | Representados pela utilização dos caixas |
| Professor de INE5425 | Rigor metodológico | Avaliador |
| Autores do conjunto de dados (Antczak & Weron) | Citação e uso adequado (CC-BY-NC) | Fonte dos dados |
| Analista (Ewaldo) | Concluir o estudo com qualidade | Executor |

## 8. Resultados esperados (entregáveis)

1. Documentos de gerenciamento (este termo, plano, log de decisões e acompanhamento).
2. Especificação do sistema e modelo conceitual.
3. Dados brutos (intocados), dados tratados e scripts de análise de entrada.
4. Modelos computacionais: GenESyS (`.gen`) e referência em Python.
5. Evidências de verificação e validação.
6. Plano, saídas e análise estatística dos experimentos.
7. Relatório técnico-científico final (PDF) e README de reprodução.

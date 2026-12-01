# Plano do Projeto

## 1. Escopo

**Dentro do escopo:** a zona de caixas **com atendente** (WorkstationGroupID = 1) do supermercado estudado, nas **janelas de pico** recomendadas pelos autores dos dados (quintas, das 10h às 13h; sextas e sábados, das 11h às 14h). O estudo vai da chegada do cliente à fila até o fim do seu atendimento.

**Fora do escopo:** os caixas de autoatendimento (grupo 8), o tempo de compra dentro da loja, os períodos fora do pico, a escala de turnos dos operadores, os custos monetários e o comportamento de desistência ou troca de fila (ver hipóteses na especificação).

## 2. Estrutura analítica do projeto (EAP) e atividades

| Código | Atividade | Produto | Pasta |
|---|---|---|---|
| A1 | Inicialização: problema, objetivos, hipóteses, interessados | Termo de abertura | `01-gerenciamento` |
| A2 | Planejamento: escopo, cronograma, riscos | Este plano | `01-gerenciamento` |
| A3 | Escolha e obtenção dos dados | Dados brutos + SHA-256 | `04-dados/brutos` |
| A4 | Especificação do sistema | Documento de especificação | `02-especificacao` |
| A5 | Análise dos dados de entrada | Script, tabelas, figuras, parâmetros | `04-dados` |
| A6 | Modelo conceitual | Documento + diagramas | `03-modelo-conceitual` |
| A7 | Modelo computacional (GenESyS + Python) | `.gen`, `simulador.py` | `05-modelo-computacional` |
| A8 | Verificação e validação | Script, tabelas, figuras | `06-verificacao-validacao` |
| A9 | Planejamento e execução dos experimentos | Script, saídas, figuras | `07-experimentos` |
| A10 | Relatório final e encerramento | Relatório PDF, README, lições aprendidas | `08-relatorio` |
| A11 | Acompanhamento e registro de decisões (contínuo) | Log de decisões e acompanhamento | `01-gerenciamento` |

## 3. Responsabilidades

Projeto individual. O analista (Ewaldo) é responsável por todas as atividades.

## 4. Cronograma

| Data | Atividades planejadas | Situação |
|---|---|---|
| Sáb 28/11 | A1, A2, A3, A4, A5, A6, início de A7 | Concluído |
| Dom 29/11 | A7 (GenESyS e Python), A8 (verificação) | Concluído antecipadamente em 28/11 |
| Seg 30/11 | A8 (validação), A9 (experimentos) | Concluído antecipadamente em 28/11 |
| Ter 01/12 | Execução dos `.gen` no GenESyS e preenchimento da comparação cruzada; revisão | Pendente (analista) |
| Qua 02/12 | Folga | — |
| Qui 03/12 | A10: revisão final, `.zip` e entrega até 20h (prazo 22h) | Pendente |

## 5. Recursos

- **Software:** Python 3 (pandas, NumPy, SciPy, Matplotlib), GenESyS (simulador da disciplina), git, pandoc/XeLaTeX (para gerar o relatório).
- **Dados:** Antczak, T.; Weron, R. (2019). *Point of Sale (POS) Data from a Supermarket: Transactions and Cashier Operations.* Data 4(2):67. doi:10.3390/data4020067. Licença CC-BY-NC.
- **Bibliografia:** livro do professor (Caps. 2–4, 12–16); Law & Kelton; Kelton, Sadowski & Zupick; Montgomery.

## 6. Riscos

| # | Risco | Prob. | Impacto | Resposta planejada | Ocorreu? |
|---|---|---|---|---|---|
| R1 | Dados de campo difíceis de coletar no prazo | Alta | Alto | Usar dados públicos de PDV em vez de coleta própria | Evitado (D1) |
| R2 | Download dos dados bloqueado no ambiente de trabalho | Média | Alto | Baixar pelo navegador e transferir o arquivo | Ocorreu; mitigado |
| R3 | Os dados não registram chegadas nem esperas | Certa | Alto | Estimar a taxa de chegada pela vazão no pico; validar por medidas observáveis (utilização, ociosidade) | Ocorreu; tratado (D3, D6) |
| R4 | Não conseguir executar o GenESyS no ambiente de desenvolvimento | Média | Médio | Implementação de referência independente em Python; `.gen` executado pelo analista no GenESyS | Ocorreu (D7) |
| R5 | Modelo não validar | Média | Alto | Iterar o estimador e as hipóteses; documentar as limitações honestamente | Parcial (D6) |
| R6 | Erro de implementação não detectado | Baixa | Alto | Verificação por N-versões + teoria de filas + teste determinístico | Monitorado |

## 7. Acompanhamento

O progresso é registrado em `04_acompanhamento.md`, as decisões em `03_registro_decisoes.md` e o histórico de versões no git (`git log`). O ciclo usado foi: planejar → executar → verificar/validar → registrar → ajustar.

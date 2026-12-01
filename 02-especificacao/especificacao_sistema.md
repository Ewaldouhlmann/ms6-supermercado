# Especificação do Sistema de Interesse

## 0. Descrição textual do sistema

O gerente de um supermercado deseja avaliar o impacto (a) do número de caixas com atendente abertos e (b) do nível de demanda sobre o desempenho da zona de caixas no horário de pico. O desempenho é medido pelo tempo médio que os clientes esperam na fila antes de serem atendidos e pela proporção de clientes que esperam mais de 5 minutos (quanto maiores os valores, pior o desempenho).

O sistema corresponde à zona de caixas com atendente da loja. Depois de fazer as compras, cada cliente se dirige aos caixas. Se algum caixa estiver livre, é atendido imediatamente; caso contrário, aguarda na fila. Em média, chegam 330 clientes por hora nas janelas de pico típicas e 391 clientes por hora no pico de dezembro. Os intervalos entre chegadas são considerados exponenciais. O atendimento compreende o registro dos itens, o pagamento, o troco e o ensacamento. A duração do atendimento foi medida para 5.765 clientes nos registros do sistema de PDV e segue uma distribuição lognormal com média de 82,6 s e desvio-padrão de 50,1 s. Hoje operam cerca de 8 caixas no pico. O gerente pode abrir de 7 a 12 caixas. Cada caixa atende um cliente por vez, todos com o mesmo desempenho, e os clientes não desistem da fila.

## 1. Identificação e contexto

O sistema estudado é a **zona de caixas com atendente** de um supermercado de uma grande rede europeia, situado numa cidade grande do sul da Polônia. Os dados vêm de Antczak & Weron (2019). A loja também tem caixas de autoatendimento, com fila própria, que estão fora deste estudo. Cada caixa com atendente tem a sua própria fila física.

O estudo se concentra nas **janelas de pico** indicadas pelos autores dos dados, quando a ociosidade dos caixas é rara: quintas-feiras das 10h às 13h e sextas e sábados das 11h às 14h. As decisões de interesse são operacionais e tomadas na escala de horas: quantos caixas manter abertos nessas janelas.

## 2. Fronteiras e interfaces

| Elemento | Dentro / fora | Interface com o sistema |
|---|---|---|
| Chegada do cliente à zona de caixas (após as compras) | Entrada (fronteira) | Fluxo de chegadas com taxa λ |
| Filas e caixas com atendente | **Dentro** | — |
| Saída do cliente após o fim do pagamento | Saída (fronteira) | Fluxo de saídas |
| Caixas de autoatendimento | Fora | Podem desviar parte da demanda (não modelado) |
| Área de compras, estoque, reposição | Fora | Determinam quando o cliente chega ao caixa |
| Gestão da escala de operadores | Fora | Define c (parâmetro de decisão do modelo) |

## 3. Componentes e comportamentos relevantes

- **Clientes:** chegam um a um, com um carrinho de ArtNum itens. Entram na fila se todos os caixas estão ocupados; caso contrário, vão direto a um caixa livre.
- **Caixas (servidores):** cada caixa aberto tem um operador. O atendimento inclui o registro dos itens (TranTime), o pagamento, o troco e o ensacamento (parte do BreakTime).
- **Fila:** na realidade, há uma fila por caixa. No modelo, ela é representada por uma fila única FIFO (simplificação S1).
- **Operadores:** abrem e fecham caixas ao longo do dia (registros de SignOn e SignOff), o que faz o número de caixas abertos variar.

## 4. Condições operacionais observadas (pico)

| Grandeza | fev/2019 (calibração) | mar–abr/2019 (validação) | dez/2017 (demanda alta) |
|---|---|---|---|
| Janelas de pico | 6 | 6 | 6 |
| Transações por hora (λ), média | 330,2 | 303,1 | 391,1 |
| Caixas abertos efetivos (estimador v2), média | 7,71 | 7,30 | 8,89 |
| Tempo de atendimento médio E[S] (s) | 82,4 | 84,1 | 80,7 |
| Utilização observada λ·E[S]/c | 0,98 | 0,97 | 0,99 |
| Fração de atendimentos após ociosidade (BreakTime > 60 s) | 3,0% | 4,9% | 1,9% |

A tabela completa, por janela, está em `04-dados/tratados/janelas_pico.csv`.

## 5. Informações necessárias ao estudo e sua origem

| Informação | Origem | Situação |
|---|---|---|
| Taxa de chegada no pico | Vazão de transações nas janelas (igual à taxa de chegada quando não há desistência) | Estimada |
| Distribuição do tempo entre chegadas | Não observável nos dados | **Hipótese H-A1** (Poisson) |
| Tempo de atendimento | TranTime + BreakTime (≤ 60 s) | Medido |
| Número de caixas abertos | Logs de transações por operador (estimador v2) | Estimado |
| Tempo de espera na fila | Não registrado | **Desconhecido**: é a principal saída do modelo |
| Disciplina de fila / escolha de caixa | Não registrada | Simplificação S1 |
| Desistência ou troca de fila | Não registrada; os autores a consideram incidental | Hipótese H-A3 |

## 6. Fatos, hipóteses, simplificações e desconhecidos

**Fatos (medidos nos dados):**
- F1. TranTime e BreakTime de cada transação, com resolução de 1 s.
- F2. Data, hora e operador de cada transação.
- F3. No pico, 97% (fev/2019) e 95% (mar–abr/2019) das transações têm BreakTime ≤ 60 s, ou seja, os caixas raramente ficam ociosos.
- F4. A distribuição de S é estável entre fev e mar–abr/2019 (KS de duas amostras, D = 0,025, p = 0,064).

**Hipóteses (assumidas e testadas quando possível):**
- H-A1. As chegadas seguem um processo de Poisson homogêneo dentro de cada janela de 3 h. É uma hipótese plausível (superposição de muitos clientes independentes) e os autores dos dados também a sugerem. Não pode ser testada diretamente; as contagens de saídas em 5 min têm índice de dispersão de 1,31, compatível com Poisson somado à variação de taxa entre dias.
- H-A2. Os tempos de atendimento são i.i.d. e independentes das chegadas.
- H-A3. Não há desistência nem troca de fila.
- H-A4. Todos os caixas são idênticos (mesma distribuição de S).

**Simplificações (escolhas de modelagem):**
- S1. Fila única FIFO para todos os caixas. Isso dá um limite inferior da espera em relação a filas separadas com escolha da menor fila.
- S2. O número de caixas c é constante durante a janela de pico (na realidade varia; usamos o valor efetivo médio, arredondado).
- S3. Uma única distribuição de S para todos os dias da semana (os sábados têm carrinhos maiores; ver limitações).
- S4. O troco depois do EndDateTime está incluído em S por meio do BreakTime.

**Desconhecidos:**
- U1. A espera real dos clientes (não há como validar Wq diretamente).
- U2. A meta de nível de serviço do supermercado (adotada como requisito do estudo, D4).
- U3. A política de abertura e fechamento de caixas em resposta à fila.

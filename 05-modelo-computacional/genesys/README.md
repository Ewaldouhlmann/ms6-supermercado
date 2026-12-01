# Modelos GenESyS

Os arquivos `.gen` são **gerados** por `gerar_modelos_genesys.py` a partir de `04-dados/analise/parametros_modelo.json`. Assim, eles usam exatamente os mesmos parâmetros do simulador Python. Para mudar um parâmetro, altere o script e gere de novo; não edite os `.gen` à mão.

| Arquivo | Cenário | c | Tempo médio entre chegadas | Replicações |
|---|---|---|---|---|
| `caixas_supermercado_base.gen` | Cenário atual (fev/2019) | 8 | 10,9036 s | 184 |
| `E1_c8_fev2019.gen` | Fatorial: c−, demanda− | 8 | 10,9036 s | 184 |
| `E1_c8_dez2017.gen` | Fatorial: c−, demanda+ | 8 | 9,2059 s | 184 |
| `E1_c9_fev2019.gen` | Fatorial: c+, demanda− | 9 | 10,9036 s | 184 |
| `E1_c9_dez2017.gen` | Fatorial: c+, demanda+ | 9 | 9,2059 s | 184 |
| `verificacao_MM9.gen` | Verificação M/M/9 (atendimento EXPO) | 9 | 10,9036 s | 30 × 20 h |

Estrutura: `Create → Assign(a_chegada = TNOW) → Seize(Caixas) → Record(espera) → Record(espera > 300) → Delay(LOGN) → Release → Dispose`.
Unidade de tempo: segundos (`replicationBaseTimeUnit=5`). Aquecimento de 1.800 s, comprimento de replicação de 12.600 s.

## Como executar e preencher a comparação cruzada (verificação por N-versões)

1. Abra cada `.gen` no GenESyS (interface gráfica: *File → Open*; ou a aplicação de terminal).
2. Rode a simulação e, no relatório de saída, anote para cada modelo:
   - a média e a meia-largura do IC da estatística **"Espera na fila"** (Record);
   - a média de **"Espera maior que 5 min"** (proporção);
   - a utilização do recurso **Caixas**.
3. Preencha as colunas `genesys_*` de `comparacao_genesys_python.csv`.
4. Critério: os ICs de 95% de GenESyS e Python devem se sobrepor. Se não se sobrepuserem, investigue (parametrização da LOGN, unidade de tempo, aquecimento) e registre o resultado no log de decisões.

> No ambiente de desenvolvimento não foi possível compilar o GenESyS (decisão D7). Os experimentos foram executados no simulador Python. A estrutura do `.gen` segue os exemplos oficiais do repositório GenESyS (`models/Airport_Extended1.gen`, `models/Smart_Record.gen`), e os nomes dos campos foram conferidos no código-fonte do leitor de modelos (`ModelSimulation::_loadInstance`, `Resource`, `Record`).
>
> Parametrização da LOGN: no GenESyS, `LOGN(média, dp)` recebe a média e o desvio-padrão **da própria lognormal** (`SamplerDefaultImpl1::sampleLogNormal`), igual ao Arena e ao `simulador.py`.

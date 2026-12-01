"""
Gera os modelos GenESyS (.gen) do estudo a partir de 04-dados/analise/parametros_modelo.json.

Estrutura do modelo (igual ao modelo conceitual e ao simulador Python):
  Create (chegadas EXPO) -> Assign (a_chegada = TNOW) -> Seize (Caixas, Fila_Caixas)
  -> Record (espera na fila) -> Record (indicador espera > 300 s) -> Delay (LOGN) -> Release -> Dispose

Formato .gen seguido dos exemplos oficiais do repositório GenESyS (models/Airport_Extended1.gen,
models/Smart_Record.gen). Unidade de tempo GenESyS 5 = segundo; todo o modelo usa segundos
(replicationBaseTimeUnit=5), de modo que TNOW e as estatísticas saem em segundos.

Uso (da raiz do projeto): python3 05-modelo-computacional/genesys/gerar_modelos_genesys.py
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
P = json.loads((RAIZ / "04-dados/analise/parametros_modelo.json").read_text())
OUT = Path(__file__).resolve().parent
MEDIA, DP = P["servico_lognormal_media_s"], P["servico_lognormal_dp_s"]
TEC = {"fev2019": P["intervalo_medio_chegadas_s"], "dez2017": P["intervalo_medio_chegadas_dez2017_s"]}
C_ATUAL = int(round(P["caixas_abertos_medio_calibracao"]))
N_REP = 184

MODELO = """# Genesys Simulation Model
# MS6 INE5425 - Zona de caixas com atendente de um supermercado (pico)
# Gerado por gerar_modelos_genesys.py - NAO editar a mao; altere o script e gere novamente.
# Cenario: {nome} | c = {c} caixas | intervalo medio entre chegadas = {tec:.4f} s | atendimento LOGN({m:.4f}, {d:.4f}) s
# Simulator, Model and Simulation infos
0   Simulator  "GenESyS - GENeric and Expansible SYstem Simulator" versionNumber=260705
0   ModelInfo  "Caixas Supermercado - {nome}" version="1.0" projectTitle="MS6 INE5425 - Caixas de supermercado" description="Fila unica FIFO, {c} caixas, chegadas Poisson, atendimento lognormal (dados POS Antczak e Weron 2019)" analystName="Ewaldo"
0   ModelSimulation "" traceLevel=2 warmUpTimeTimeUnit=5 warmUpTime=1800.000000 replicationBaseTimeUnit=5 replicationLength=12600.000000 numberOfReplications={nrep} replicationLengthTimeUnit=5

# Model Data Definitions
134 EntityType "entitytype"
135 Attribute  "Entity.ArrivalTime"
136 Attribute  "Entity.Type"
137 EntityType "Cliente"
138 Attribute  "a_chegada"
139 Resource   "Caixas" capacity={c}
140 Queue      "Fila_Caixas"
141 Attribute  "Entity.TotalWaitTime"

# Model Components
150 Create     "Chegada_Clientes" entityType="Cliente" timeBetweenCreationsTimeUnit=5 nextId=151 timeBetweenCreations="EXPO({tec:.4f})"
151 Assign     "Marca_Chegada" assignExpr[0]="TNOW" nextId=152 assignDest[0]="a_chegada"
152 Seize      "Ocupa_Caixa" queueable="Fila_Caixas" nextId=153 requestSeizable[0]="Caixas"
153 Record     "Registra_Espera" description="Tempo de espera na fila (s)" randomVariableName="Espera na fila" nextId=154 datasetName="Espera na fila" expressionName="Espera na fila" expression="TNOW - a_chegada"
154 Record     "Registra_Espera_Maior_5min" description="Indicador de espera maior que 300 s (media = P(espera > 300 s))" randomVariableName="Espera maior que 5 min" nextId=155 datasetName="Espera maior que 5 min" expressionName="Espera maior que 5 min" expression="(TNOW - a_chegada) > 300"
155 Delay      "Atendimento" delayExpressionTimeUnit=5 delayExpression="LOGN({m:.4f}, {d:.4f})" nextId=156
156 Release    "Libera_Caixa" nextId=157 requestSeizable[0]="Caixas"
157 Dispose    "Saida" nexts=0
"""


def gerar(nome, c, tec, arquivo):
    txt = MODELO.format(nome=nome, c=c, tec=tec, m=MEDIA, d=DP, nrep=N_REP)
    (OUT / arquivo).write_text(txt)
    return arquivo


arquivos = [gerar("base (fev/2019, c atual)", C_ATUAL, TEC["fev2019"], "caixas_supermercado_base.gen")]
for c in (C_ATUAL, C_ATUAL + 1):
    for dem in ("fev2019", "dez2017"):
        arquivos.append(gerar(f"E1 c={c} demanda {dem}", c, TEC[dem], f"E1_c{c}_{dem}.gen"))
# Modelo de verificação: M/M/9 (atendimento exponencial) para comparar com Erlang C
txt = MODELO.format(nome="verificacao M/M/9", c=9, tec=TEC["fev2019"], m=MEDIA, d=DP, nrep=30)
txt = txt.replace(f'delayExpression="LOGN({MEDIA:.4f}, {DP:.4f})"', f'delayExpression="EXPO({MEDIA:.4f})"')
txt = txt.replace("replicationLength=12600.000000", "replicationLength=75600.000000").replace("warmUpTime=1800.000000", "warmUpTime=3600.000000")
(OUT / "verificacao_MM9.gen").write_text(txt)
arquivos.append("verificacao_MM9.gen")
print("\n".join(arquivos))

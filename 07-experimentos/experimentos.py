"""
Experimentos de simulação (Caps. 14 e 15).

E0  Planejamento: período de aquecimento (gráfico de Welch) e número de replicações (estudo piloto).
E1  Fatorial 2^2 com replicações: fatores número de caixas (8, 9) x demanda (fev/2019, dez/2017).
    Números aleatórios comuns (mesmas sementes em todos os cenários). Efeitos principais e interação
    com IC95 estimados por replicação (pareados).
E2  Dimensionamento: c = 7..12 para os dois níveis de demanda; menor c que atende a meta.
E3  Sensibilidade do cenário atual à modelagem do atendimento (lognormal x exponencial; média ±10%).

Meta de nível de serviço (requisito do estudo): Wq médio <= 60 s e P(espera > 300 s) <= 5%.
Uso (da raiz do projeto): python3 07-experimentos/experimentos.py
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "05-modelo-computacional/python"))
from simulador import Config, simular  # noqa: E402

OUT = RAIZ / "07-experimentos/saidas"
FIG = RAIZ / "07-experimentos/figuras"
OUT.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)
P = json.loads((RAIZ / "04-dados/analise/parametros_modelo.json").read_text())
MEDIA, DP = P["servico_lognormal_media_s"], P["servico_lognormal_dp_s"]
LAM = {"fev2019": P["lambda_calibracao_por_hora"] / 3600, "dez2017": P["lambda_dez2017_por_hora"] / 3600}
C_ATUAL = int(round(P["caixas_abertos_medio_calibracao"]))  # 8
META_WQ, META_T, META_P = 60.0, 300.0, 0.05
N_REP = 30
SEED_BASE = 20260000
AQUEC = 1800.0
DUR = 10800.0


def ic95(x):
    x = np.asarray(x, float)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean(), h


def rodar(lam, c, n=None, **kw):
    n = N_REP if n is None else n
    linhas = []
    for i in range(n):
        r = simular(Config(lam=lam, c=c, media_s=kw.get("media", MEDIA), dp_s=kw.get("dp", DP),
                           servico=kw.get("servico", "lognormal"), aquecimento=AQUEC, duracao=DUR),
                    seed=SEED_BASE + i)  # CRN: replicação i usa a mesma semente em todos os cenários
        linhas.append(dict(rep=i + 1, Wq=r.Wq_medio, P_espera_gt_300=r.p_espera_maior(META_T),
                           P_espera_gt_0=r.p_espera_maior(0), Lq=r.Lq_medio, utilizacao=r.utilizacao,
                           espera_p90=float(np.percentile(r.esperas, 90)), atendidos=r.atendidos))
    return pd.DataFrame(linhas)


def resumir(df, **chaves):
    out = dict(chaves)
    for col in ["Wq", "P_espera_gt_300", "P_espera_gt_0", "Lq", "utilizacao", "espera_p90"]:
        m, h = ic95(df[col]); out[col] = m; out[col + "_ic95"] = h
    out["atende_meta"] = bool(out["Wq"] + out["Wq_ic95"] <= META_WQ and
                              out["P_espera_gt_300"] + out["P_espera_gt_300_ic95"] <= META_P)
    return out


res = {}

# ---------------- E0a: aquecimento (Welch) ----------------
def welch(lam, c, n=50, passo=120.0, tot=AQUEC + DUR):
    bins = np.arange(0, tot + passo, passo)
    soma = np.zeros(len(bins) - 1); cont = np.zeros(len(bins) - 1)
    for i in range(n):
        r = simular(Config(lam=lam, c=c, media_s=MEDIA, dp_s=DP, aquecimento=0, duracao=tot, trace=True),
                    seed=SEED_BASE + 9000 + i)
        ini = np.array([(t, w) for t, ev, k, w, s in r.trace if ev == "INICIO"])
        idx = np.digitize(ini[:, 0], bins) - 1
        for j in range(len(soma)):
            sel = idx == j
            if sel.any():
                soma[j] += ini[sel, 1].mean(); cont[j] += 1
    return bins[:-1] / 60, soma / np.maximum(cont, 1)

fig, ax = plt.subplots(figsize=(10, 4))
welch_tab = {}
for lam_k, c in [("fev2019", C_ATUAL), ("fev2019", C_ATUAL + 1), ("dez2017", C_ATUAL + 1), ("dez2017", C_ATUAL + 2)]:
    t, y = welch(LAM[lam_k], c)
    ym = pd.Series(y).rolling(5, center=True, min_periods=1).mean()
    ax.plot(t, ym, label=f"{lam_k}, c={c} (rho={LAM[lam_k]*MEDIA/c:.2f})")
    welch_tab[f"{lam_k}_c{c}"] = dict(Wq_30min=float(np.interp(30, t, ym)), Wq_90min=float(np.interp(90, t, ym)),
                                      Wq_210min=float(ym.iloc[-1]))
res["E0_welch"] = welch_tab
ax.axvline(AQUEC / 60, color="k", ls="--", lw=1, label="fim do aquecimento (30 min)")
ax.set_xlabel("Tempo de simulação (min)"); ax.set_ylabel("Espera média na fila (s)")
ax.set_title("Gráfico de Welch — 50 replicações, partindo do sistema vazio"); ax.set_yscale("log")
ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1)); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(FIG / "E0_welch_aquecimento.png", dpi=130); plt.close(fig)

# ---------------- E0b: número de replicações (piloto) ----------------
piloto = rodar(LAM["fev2019"], C_ATUAL, n=10)
m, h = ic95(piloto.Wq)
s = piloto.Wq.std(ddof=1)
alvo = 0.10 * m
n_nec = int(np.ceil((stats.t.ppf(0.975, 9) * s / alvo) ** 2))
res["E0_replicacoes"] = dict(piloto_n=10, Wq_media=m, Wq_dp=s, meia_largura_n10=h,
                             precisao_relativa_alvo=0.10, n_necessario=n_nec, n_adotado=max(N_REP, n_nec))
N_REP = max(N_REP, n_nec)

# ---------------- E1: fatorial 2^2 ----------------
niveis_c = {-1: C_ATUAL, +1: C_ATUAL + 1}
niveis_l = {-1: "fev2019", +1: "dez2017"}
dados = {}
linhas = []
for xc, c in niveis_c.items():
    for xl, lk in niveis_l.items():
        df = rodar(LAM[lk], c)
        df.assign(c=c, demanda=lk).to_csv(OUT / f"E1_reps_c{c}_{lk}.csv", index=False, float_format="%.5f")
        dados[(xc, xl)] = df
        linhas.append(resumir(df, c=c, demanda=lk, x_c=xc, x_demanda=xl))
e1 = pd.DataFrame(linhas)
e1.to_csv(OUT / "E1_fatorial_resumo.csv", index=False, float_format="%.5f")

efeitos = []
for resp in ["Wq", "P_espera_gt_300", "utilizacao"]:
    y = {k: v[resp].values for k, v in dados.items()}
    ef_c = ((y[(1, -1)] + y[(1, 1)]) - (y[(-1, -1)] + y[(-1, 1)])) / 2
    ef_l = ((y[(-1, 1)] + y[(1, 1)]) - (y[(-1, -1)] + y[(1, -1)])) / 2
    ef_cl = ((y[(1, 1)] + y[(-1, -1)]) - (y[(1, -1)] + y[(-1, 1)])) / 2
    for nome, e in [("caixas (+1)", ef_c), ("demanda (fev->dez)", ef_l), ("interacao caixas x demanda", ef_cl)]:
        m, h = ic95(e)
        t, p = stats.ttest_1samp(e, 0)
        efeitos.append(dict(resposta=resp, efeito=nome, estimativa=m, ic95=h, p_valor=p,
                            significativo=bool(abs(m) > h)))
ef = pd.DataFrame(efeitos)
ef.to_csv(OUT / "E1_efeitos.csv", index=False, float_format="%.5g")

# ---------------- E2: dimensionamento ----------------
linhas = []
for lk in ["fev2019", "dez2017"]:
    for c in range(7, 13):
        df = rodar(LAM[lk], c)
        linhas.append(resumir(df, c=c, demanda=lk, rho=LAM[lk] * MEDIA / c))
e2 = pd.DataFrame(linhas)
e2.to_csv(OUT / "E2_dimensionamento.csv", index=False, float_format="%.5f")
c_min = {lk: int(g[g.atende_meta].c.min()) if g.atende_meta.any() else None for lk, g in e2.groupby("demanda")}

# comparação pareada c_min vs c_min-1 (CRN) para a demanda de dezembro e fevereiro
comp = {}
for lk, cm in c_min.items():
    if cm is None:
        continue
    a = rodar(LAM[lk], cm - 1).Wq.values; b = rodar(LAM[lk], cm).Wq.values
    m, h = ic95(a - b)
    comp[lk] = dict(c_menos_1=cm - 1, c_min=cm, reducao_Wq_media_s=m, ic95=h)

fig, axs = plt.subplots(1, 2, figsize=(12, 4.3))
for lk, g in e2.groupby("demanda"):
    g = g[g.rho < 1.05]
    axs[0].errorbar(g.c, g.Wq, yerr=g.Wq_ic95, marker="o", capsize=3, label=lk)
    axs[1].errorbar(g.c, 100 * g.P_espera_gt_300, yerr=100 * g.P_espera_gt_300_ic95, marker="o", capsize=3, label=lk)
axs[0].axhline(META_WQ, color="r", ls="--", lw=1, label="meta 60 s"); axs[0].set_yscale("log")
axs[0].set_xlabel("Caixas abertos (c)"); axs[0].set_ylabel("Wq médio (s, escala log)"); axs[0].set_title("Espera média na fila (IC95)")
axs[1].axhline(100 * META_P, color="r", ls="--", lw=1, label="meta 5%")
axs[1].set_xlabel("Caixas abertos (c)"); axs[1].set_ylabel("% clientes com espera > 5 min"); axs[1].set_title("Clientes com espera > 5 min (IC95)")
for a in axs:
    a.legend(); a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(FIG / "E2_dimensionamento.png", dpi=130); plt.close(fig)

fig, ax = plt.subplots(figsize=(6, 4))
for c in niveis_c.values():
    g = e1[e1.c == c].set_index("demanda").loc[["fev2019", "dez2017"]]
    ax.errorbar([0, 1], g.Wq, yerr=g.Wq_ic95, marker="o", capsize=4, label=f"c = {c}")
ax.set_xticks([0, 1], ["fev/2019", "dez/2017"]); ax.set_yscale("log")
ax.set_ylabel("Wq médio (s, escala log)"); ax.set_title("E1 — gráfico de interação")
ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(FIG / "E1_interacao.png", dpi=130); plt.close(fig)

# ---------------- E3: sensibilidade ----------------
linhas = []
for nome, kw in [("lognormal (base)", {}), ("exponencial", {"servico": "exponencial"}),
                 ("lognormal, média -10%", {"media": MEDIA * 0.9, "dp": DP * 0.9}),
                 ("lognormal, média +10%", {"media": MEDIA * 1.1, "dp": DP * 1.1})]:
    for c in (C_ATUAL, C_ATUAL + 1):
        df = rodar(LAM["fev2019"], c, **kw)
        linhas.append(resumir(df, variante=nome, c=c))
for aq in (0.0, 1800.0, 3600.0):
    for lk, c in [("fev2019", C_ATUAL), ("fev2019", C_ATUAL + 1), ("dez2017", C_ATUAL + 1), ("dez2017", C_ATUAL + 2)]:
        AQUEC_bak = AQUEC
        globals()["AQUEC"] = aq
        df = rodar(LAM[lk], c)
        globals()["AQUEC"] = AQUEC_bak
        linhas.append(resumir(df, variante=f"aquecimento {int(aq/60)} min, demanda {lk}", c=c))
e3 = pd.DataFrame(linhas)
e3.to_csv(OUT / "E3_sensibilidade.csv", index=False, float_format="%.5f")

res.update(dict(c_atual=C_ATUAL, meta=dict(Wq_max_s=META_WQ, P_espera_gt_300_max=META_P),
                c_minimo_meta=c_min, comparacao_c_min=comp))
(OUT / "resumo_experimentos.json").write_text(json.dumps(res, indent=2, ensure_ascii=False, default=float))
pd.set_option("display.width", 220)
print(json.dumps(res, indent=2, ensure_ascii=False, default=float))
print(e1[["c", "demanda", "Wq", "Wq_ic95", "P_espera_gt_300", "P_espera_gt_300_ic95", "utilizacao", "espera_p90", "atende_meta"]].to_string(index=False))
print(ef.to_string(index=False))
print(e2[["demanda", "c", "rho", "Wq", "Wq_ic95", "P_espera_gt_300", "P_espera_gt_300_ic95", "utilizacao", "atende_meta"]].to_string(index=False))
print(e3[["variante", "c", "Wq", "Wq_ic95", "P_espera_gt_300", "atende_meta"]].to_string(index=False))

# ---------------- Tabela para a comparação cruzada GenESyS x Python ----------------
# Não sobrescreve o arquivo se ele já existir (as colunas genesys_* são preenchidas à mão pelo analista).
cmp_path = RAIZ / "05-modelo-computacional/genesys/comparacao_genesys_python.csv"
if not cmp_path.exists():
    linhas = []
    for _, r in e1.iterrows():
        linhas.append(dict(modelo=f"E1_c{int(r.c)}_{r.demanda}.gen", python_Wq=r.Wq, python_Wq_ic95=r.Wq_ic95,
                           python_P_espera_gt_300=r.P_espera_gt_300, python_utilizacao=r.utilizacao,
                           genesys_Wq="", genesys_Wq_ic95="", genesys_P_espera_gt_300="", genesys_utilizacao="",
                           ics_se_sobrepoem=""))
    mm = [simular(Config(lam=LAM["fev2019"], c=9, servico="exponencial", media_s=MEDIA,
                         aquecimento=3600, duracao=72000), seed=SEED_BASE + 50000 + i) for i in range(30)]
    m, h = ic95([x.Wq_medio for x in mm])
    linhas.append(dict(modelo="verificacao_MM9.gen", python_Wq=m, python_Wq_ic95=h,
                       python_P_espera_gt_300=float(np.mean([x.p_espera_maior(300) for x in mm])),
                       python_utilizacao=float(np.mean([x.utilizacao for x in mm])),
                       genesys_Wq="", genesys_Wq_ic95="", genesys_P_espera_gt_300="", genesys_utilizacao="",
                       ics_se_sobrepoem=""))
    pd.DataFrame(linhas).to_csv(cmp_path, index=False, float_format="%.4f")

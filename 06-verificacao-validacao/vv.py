"""
Verificação e validação do modelo computacional (Cap. 13).

Verificação (o modelo foi implementado corretamente?)
  V1  Teste determinístico com traço comparado a cálculo manual do calendário de eventos.
  V2  Condições extremas (demanda ínfima, muitos caixas, sobrecarga rho > 1).
  V3  Comparação com a teoria (M/M/c, Erlang C) usando atendimento exponencial.
  V4  Lei de Little (Lq = lambda * Wq) nas saídas simuladas.
  V5  M/G/c lognormal versus aproximação de Allen-Cunneen (checagem de ordem de grandeza).
Validação (o modelo representa o sistema para o uso pretendido?)
  A1  Estabilidade dos dados de entrada entre o período de calibração e o de validação (vem de 04-dados).
  A2  Validação preditiva nas 6 janelas de pico de mar-abr/2019 (não usadas na calibração):
      utilização prevista x observada e fração de atendimentos iniciados após ociosidade do caixa.

Uso (da raiz do projeto): python3 06-verificacao-validacao/vv.py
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
from simulador import Config, simular, erlang_c, erlang_c_p_espera_maior, aprox_mgc_wq  # noqa: E402

OUT = RAIZ / "06-verificacao-validacao"
FIG = OUT / "figuras"
FIG.mkdir(exist_ok=True)
P = json.loads((RAIZ / "04-dados/analise/parametros_modelo.json").read_text())
MEDIA, DP = P["servico_lognormal_media_s"], P["servico_lognormal_dp_s"]
LAM = P["lambda_calibracao_por_hora"] / 3600
SEED0 = 1000


def ic95(x):
    x = np.asarray(x, float)
    m = x.mean()
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return m, h


relatorio = {}

# ---------------- V1: teste determinístico ----------------
# 2 caixas; chegadas em 0, 1, 2, 3, 10 s; atendimento fixo 5 s; sem aquecimento.
# Cálculo manual (ver 06-verificacao-validacao/README.md):
#   cliente: chegada, início, espera, fim
#   1: 0, 0, 0, 5   (caixa 0)
#   2: 1, 1, 0, 6   (caixa 1)
#   3: 2, 5, 3, 10  (caixa 0)
#   4: 3, 6, 3, 11  (caixa 1)
#   5: 10, 10, 0, 15 (caixa 0 livre desde 10)
esperado = [0.0, 0.0, 3.0, 3.0, 0.0]
cfg = Config(lam=1, c=2, aquecimento=0, duracao=100, chegadas_fixas=[0, 1, 2, 3, 10],
             servicos_fixos=[5] * 5, trace=True)
r = simular(cfg)
ok_v1 = list(np.round(r.esperas, 9)) == esperado
pd.DataFrame(r.trace, columns=["tempo", "evento", "caixa", "fila_ou_espera", "servico"]).to_csv(
    OUT / "V1_traco_deterministico.csv", index=False)
relatorio["V1_deterministico"] = dict(esperas_simuladas=r.esperas.tolist(), esperadas=esperado,
                                      Lq_medio_sim=r.Lq_medio, Lq_medio_manual=6 / 100,
                                      aprovado=bool(ok_v1 and abs(r.Lq_medio - 0.06) < 1e-9))

# ---------------- V2: condições extremas ----------------
ext = {}
r = simular(Config(lam=1 / 3600, c=9, duracao=36000), seed=SEED0)
ext["demanda_infima_Wq"] = r.Wq_medio
r = simular(Config(lam=LAM, c=200), seed=SEED0)
ext["200_caixas_Wq"] = r.Wq_medio
lq_por_duracao = []
for dur in (3600, 7200, 10800):
    rr = [simular(Config(lam=LAM, c=6, duracao=dur, aquecimento=0), seed=SEED0 + i).Lq_medio for i in range(10)]
    lq_por_duracao.append(float(np.mean(rr)))
ext["sobrecarga_c6_rho"] = LAM * MEDIA / 6
ext["sobrecarga_Lq_por_duracao_1h_2h_3h"] = lq_por_duracao
ext["aprovado"] = bool(ext["demanda_infima_Wq"] < 1 and ext["200_caixas_Wq"] == 0
                       and lq_por_duracao[0] < lq_por_duracao[1] < lq_por_duracao[2])
relatorio["V2_extremos"] = ext

# ---------------- V3 e V4: M/M/c x Erlang C; Lei de Little ----------------
linhas = []
for c in (9, 10, 12):
    teo = erlang_c(LAM, 1 / MEDIA, c)
    wq, pw, lq, p60, p200, little = [], [], [], [], [], []
    for i in range(30):
        res = simular(Config(lam=LAM, c=c, servico="exponencial", media_s=MEDIA,
                             aquecimento=3600, duracao=20 * 3600), seed=SEED0 + 100 * c + i)
        wq.append(res.Wq_medio); pw.append(res.p_espera_maior(0)); lq.append(res.Lq_medio)
        p60.append(res.p_espera_maior(60)); p200.append(res.p_espera_maior(200))
        little.append(res.Lq_medio - (res.chegadas / (20 * 3600)) * res.Wq_medio)
    for nome, sim, t in [("Wq_s", wq, teo["Wq"]), ("P(espera>0)", pw, teo["Pw"]),
                         ("Lq", lq, teo["Lq"]),
                         ("P(espera>60s)", p60, erlang_c_p_espera_maior(LAM, 1 / MEDIA, c, 60)),
                         ("P(espera>200s)", p200, erlang_c_p_espera_maior(LAM, 1 / MEDIA, c, 200))]:
        m, h = ic95(sim)
        linhas.append(dict(c=c, medida=nome, teorico=t, simulado_media=m, ic95_meia_largura=h,
                           teorico_dentro_ic=bool(abs(m - t) <= h), erro_relativo=(m - t) / t))
    m, h = ic95(little)
    linhas.append(dict(c=c, medida="Little: Lq - lambda*Wq", teorico=0.0, simulado_media=m,
                       ic95_meia_largura=h, teorico_dentro_ic=bool(abs(m) <= h), erro_relativo=np.nan))
v3 = pd.DataFrame(linhas)
v3.to_csv(OUT / "V3_V4_mmc_erlang_little.csv", index=False, float_format="%.5f")
relatorio["V3_V4_mmc"] = dict(n_comparacoes=len(v3), dentro_ic=int(v3.teorico_dentro_ic.sum()),
                              max_erro_relativo_abs=float(v3.erro_relativo.abs().max()))

# ---------------- V5: M/G/c lognormal x Allen-Cunneen ----------------
v5 = []
for c in (9, 10):
    wq = [simular(Config(lam=LAM, c=c, media_s=MEDIA, dp_s=DP, aquecimento=3600, duracao=20 * 3600),
                  seed=SEED0 + 500 + 100 * c + i).Wq_medio for i in range(30)]
    m, h = ic95(wq)
    ac = aprox_mgc_wq(LAM, MEDIA, DP, c)
    v5.append(dict(c=c, Wq_sim=m, ic95=h, Wq_allen_cunneen=ac, erro_relativo=(m - ac) / ac))
pd.DataFrame(v5).to_csv(OUT / "V5_mgc_allen_cunneen.csv", index=False, float_format="%.4f")
relatorio["V5_allen_cunneen"] = v5

# ---------------- A2: validação preditiva (mar-abr/2019) ----------------
jan = pd.read_csv(RAIZ / "04-dados/tratados/janelas_pico.csv")
val = jan[jan.papel == "validacao"].copy()
sv_val = pd.read_csv(RAIZ / "04-dados/tratados/servico_validacao.csv")
# BreakTime "intrínseco" (pagamento/troco/ensacamento), estimado no período de calibração
bt_cal = pd.read_csv(RAIZ / "04-dados/tratados/servico_calibracao.csv").BreakTime.values
rng = np.random.default_rng(SEED0)
lim = P["limiar_break_s"]
ESTIM = {"v1_fatias15min": ("caixas_abertos_v1_fatias", "utilizacao_observada_v1"),
         "v2_ponderado_tempo": ("caixas_abertos_medio", "utilizacao_observada")}
linhas = []
for est, (col_c, col_u) in ESTIM.items():
    for _, w in val.iterrows():
        c_obs = w[col_c]
        c_int = max(1, int(round(c_obs)))
        util, frac = [], []
        for i in range(30):
            res = simular(Config(lam=w.lambda_por_hora / 3600, c=c_int, media_s=MEDIA, dp_s=DP),
                          seed=SEED0 + 7000 + i)
            util.append(res.utilizacao * c_int / c_obs)  # reescala para o c observado
            b = rng.choice(bt_cal, size=len(res.ociosidade_antes))
            frac.append(float(((res.ociosidade_antes + b) > lim).mean()))
        mu_, hu = ic95(util)
        mf, hf = ic95(frac)
        linhas.append(dict(estimador_c=est, data=w.data, dia=w.dia_semana, lambda_h=w.lambda_por_hora,
                           c_obs=c_obs, c_modelo=c_int,
                           util_obs=w[col_u], util_sim=mu_, util_ic95=hu,
                           frac_ocioso_obs=w.frac_break_gt_limiar, frac_ocioso_sim=mf, frac_ocioso_ic95=hf))
a2all = pd.DataFrame(linhas)
a2all.to_csv(OUT / "A2_validacao_preditiva.csv", index=False, float_format="%.4f")
relatorio["A2_validacao"] = {}
for est, a2 in a2all.groupby("estimador_c"):
    erro_util = (a2.util_sim - a2.util_obs)
    t_util = stats.ttest_rel(a2.util_sim, a2.util_obs)
    t_frac = stats.ttest_rel(a2.frac_ocioso_sim, a2.frac_ocioso_obs)
    relatorio["A2_validacao"][est] = dict(
        erro_medio_utilizacao=float(erro_util.mean()),
        erro_abs_max_utilizacao=float(erro_util.abs().max()),
        teste_t_pareado_utilizacao=dict(t=float(t_util.statistic), p=float(t_util.pvalue)),
        frac_ocioso_obs_media=float(a2.frac_ocioso_obs.mean()),
        frac_ocioso_sim_media=float(a2.frac_ocioso_sim.mean()),
        teste_t_pareado_frac_ocioso=dict(t=float(t_frac.statistic), p=float(t_frac.pvalue)),
        frac_obs_dentro_ic_sim=int(((a2.frac_ocioso_obs - a2.frac_ocioso_sim).abs() <= a2.frac_ocioso_ic95).sum()),
    )
a2 = a2all[a2all.estimador_c == "v2_ponderado_tempo"].reset_index(drop=True)
relatorio["A1_estabilidade_entrada"] = dict(ks2_fev_vs_marabr=P["ks2_fev_vs_marabr"])

fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
x = np.arange(len(a2)); lab = [f"{d[5:]}\n{w[:3]}" for d, w in zip(a2.data, a2.dia)]
axs[0].bar(x - .2, a2.util_obs, .4, label="observada"); axs[0].bar(x + .2, a2.util_sim, .4, yerr=a2.util_ic95, label="simulada (IC95)")
axs[0].set_xticks(x, lab); axs[0].set_ylim(0.6, 1); axs[0].set_title("Utilização dos caixas — janelas de validação")
axs[0].legend(); axs[0].grid(alpha=.3, axis="y")
axs[1].bar(x - .2, a2.frac_ocioso_obs, .4, label="observada"); axs[1].bar(x + .2, a2.frac_ocioso_sim, .4, yerr=a2.frac_ocioso_ic95, label="simulada (IC95)")
axs[1].set_xticks(x, lab); axs[1].set_title(f"Fração de atendimentos com BreakTime > {lim} s")
fig.suptitle("Validação preditiva (estimador de caixas v2)")
axs[1].legend(); axs[1].grid(alpha=.3, axis="y")
fig.tight_layout(); fig.savefig(FIG / "A2_validacao_preditiva.png", dpi=130); plt.close(fig)

fig, ax = plt.subplots(figsize=(6, 4))
sub = v3[v3.medida == "Wq_s"]
ax.errorbar(sub.c, sub.simulado_media, yerr=sub.ic95_meia_largura, fmt="o", capsize=4, label="simulado (IC95)")
ax.plot(sub.c, sub.teorico, "rx", ms=10, label="Erlang C (teórico)")
ax.set_xlabel("Número de caixas c"); ax.set_ylabel("Wq (s)"); ax.set_title("Verificação M/M/c")
ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(FIG / "V3_mmc.png", dpi=130); plt.close(fig)

(OUT / "resultados_vv.json").write_text(json.dumps(relatorio, indent=2, ensure_ascii=False, default=float))
print(json.dumps(relatorio, indent=2, ensure_ascii=False, default=float))
print(v3.to_string(index=False))
print(a2all.to_string(index=False))

"""
Análise dos dados de entrada — MS6 (Caixas de supermercado).

Lê o arquivo bruto original (04-dados/brutos/data-04-00067-s001.zip, sem alterá-lo),
seleciona as janelas de pico, calcula os parâmetros de entrada do modelo e ajusta
distribuições ao tempo de atendimento.

Saídas:
  04-dados/tratados/janelas_pico.csv          resumo por janela de pico (3 períodos)
  04-dados/tratados/servico_calibracao.csv    tempos de atendimento (fev/2019, pico)
  04-dados/tratados/servico_validacao.csv     tempos de atendimento (mar-abr/2019, pico)
  04-dados/analise/ajuste_distribuicoes.csv   resultados dos ajustes
  04-dados/analise/parametros_modelo.json     parâmetros usados pelos modelos
  04-dados/analise/figuras/*.png

Uso (a partir da raiz do projeto):  python3 04-dados/analise/analise_dados.py
"""
import json
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parents[2]
ZIP = RAIZ / "04-dados/brutos/data-04-00067-s001.zip"
TRAT = RAIZ / "04-dados/tratados"
AN = RAIZ / "04-dados/analise"
FIG = AN / "figuras"
for d in (TRAT, FIG):
    d.mkdir(parents=True, exist_ok=True)

SEED = 20261203
# Janelas de pico recomendadas pelos autores do conjunto de dados (Antczak & Weron, 2019):
# quintas 10h-13h; sextas e sábados 11h-14h.
JANELAS = {"Thursday": (10, 13), "Friday": (11, 14), "Saturday": (11, 14)}
LIMIAR_BREAK = 60  # s: BreakTime acima disso é tratado como ociosidade do caixa
PERIODOS = {
    "dez2017": "POS_transactions_20171207-20171219.csv",
    "fev2019": "POS_transactions_20190213-20190226.csv",
    "marabr2019": "POS_transactions_20190328-20190410.csv",
}
PAPEL = {"dez2017": "cenario_demanda_alta", "fev2019": "calibracao", "marabr2019": "validacao"}


def ler(nome):
    with zipfile.ZipFile(ZIP) as z, z.open(nome) as f:
        df = pd.read_csv(f, parse_dates=["BeginDateTime", "EndDateTime"])
    return df


def preparar(df):
    """Mantém só caixas com atendente (grupo 1) e transações dentro das janelas de pico."""
    log = {"total": len(df)}
    s = df[df.WorkstationGroupID == 1].copy()
    log["caixas_com_atendente"] = len(s)
    s["data"] = s.BeginDateTime.dt.date
    s["dia_semana"] = s.BeginDateTime.dt.day_name()
    s["hora"] = s.BeginDateTime.dt.hour + s.BeginDateTime.dt.minute / 60 + s.BeginDateTime.dt.second / 3600
    dentro = np.zeros(len(s), dtype=bool)
    for dia, (a, b) in JANELAS.items():
        dentro |= (s.dia_semana == dia).values & (s.hora >= a).values & (s.hora < b).values
    s = s[dentro].copy()
    log["em_janela_pico"] = len(s)
    return s, log


def tempo_servico(s):
    """Tempo de atendimento efetivo = TranTime + BreakTime (registro + pagamento/troco/ensacamento),
    válido quando 0 <= BreakTime <= LIMIAR (caixa não ficou ocioso antes da transação)."""
    ok = (s.BreakTime >= 0) & (s.BreakTime <= LIMIAR_BREAK) & (s.TranTime > 0)
    out = s.loc[ok, ["data", "dia_semana", "OperatorID", "TranTime", "BreakTime", "ArtNum"]].copy()
    out["S"] = out.TranTime + out.BreakTime
    return out, int((~ok).sum())


GAP_FECHAMENTO = 300  # s: operador sem transação por mais que isso é considerado com caixa fechado


def caixas_efetivos(g, dur_h):
    """Nº médio de caixas abertos ponderado pelo tempo (estimador v2, adotado após a 1ª validação).
    Cada operador é considerado com caixa aberto do início da 1ª ao fim da última transação de cada
    bloco contínuo; pausas > GAP_FECHAMENTO encerram o bloco."""
    tot = 0.0
    for _, h in g.sort_values("BeginDateTime").groupby("OperatorID"):
        st = h.BeginDateTime.values
        en = h.EndDateTime.values
        cs, ce = st[0], en[0]
        for x, y in zip(st[1:], en[1:]):
            if (x - ce) / np.timedelta64(1, "s") > GAP_FECHAMENTO:
                tot += (ce - cs) / np.timedelta64(1, "s")
                cs = x
            ce = max(ce, y)
        tot += (ce - cs) / np.timedelta64(1, "s")
    return tot / (dur_h * 3600)


def resumo_janelas(s, periodo):
    linhas = []
    for (d, dw), g in s.groupby(["data", "dia_semana"]):
        a, b = JANELAS[dw]
        dur = b - a
        slot = (g.hora * 4).astype(int)  # fatias de 15 min
        c_v1 = g.groupby(slot).OperatorID.nunique().mean()  # estimador v1 (presença em fatias de 15 min)
        c = caixas_efetivos(g, dur)                            # estimador v2 (ponderado pelo tempo)
        sv, _ = tempo_servico(g)
        lam = len(g) / dur
        linhas.append(dict(
            periodo=periodo, papel=PAPEL[periodo], data=str(d), dia_semana=dw,
            janela=f"{a:02d}h-{b:02d}h", n_transacoes=len(g), lambda_por_hora=lam,
            caixas_abertos_v1_fatias=c_v1, caixas_abertos_medio=c, ES_s=sv.S.mean(), DPS_s=sv.S.std(),
            utilizacao_observada_v1=lam * sv.S.mean() / 3600 / c_v1,
            utilizacao_observada=lam * sv.S.mean() / 3600 / c,
            frac_break_gt_limiar=float((g.BreakTime > LIMIAR_BREAK).mean()),
        ))
    return pd.DataFrame(linhas)


def ajustar(x):
    """Ajusta candidatas (MLE, loc=0) e calcula KS/AD sobre amostra completa e subamostra n=200."""
    rng = np.random.default_rng(SEED)
    sub = rng.choice(x, size=200, replace=False)
    cands = {
        "exponencial": (stats.expon, dict(floc=0)),
        "lognormal": (stats.lognorm, dict(floc=0)),
        "gamma": (stats.gamma, dict(floc=0)),
        "weibull": (stats.weibull_min, dict(floc=0)),
    }
    res = []
    for nome, (dist, kw) in cands.items():
        p = dist.fit(x, **kw)
        D, pv = stats.kstest(x, dist.cdf, args=p)
        Ds, pvs = stats.kstest(sub, dist.cdf, args=p)
        ll = np.sum(dist.logpdf(x, *p))
        k = len(p) - 1
        res.append(dict(distribuicao=nome, parametros=json.dumps([float(v) for v in p]),
                        media_ajustada=float(dist.mean(*p)), dp_ajustado=float(dist.std(*p)),
                        KS_D=D, KS_p=pv, KS_D_sub200=Ds, KS_p_sub200=pvs,
                        AIC=2 * k - 2 * ll))
    return pd.DataFrame(res).sort_values("AIC")


def main():
    log_limpeza = {}
    janelas, servicos = [], {}
    for per, arq in PERIODOS.items():
        s, log = preparar(ler(arq))
        sv, descartadas = tempo_servico(s)
        log["descartadas_ociosidade_ou_erro"] = descartadas
        log["usadas_tempo_servico"] = len(sv)
        log_limpeza[per] = log
        janelas.append(resumo_janelas(s, per))
        servicos[per] = (s, sv)

    jan = pd.concat(janelas, ignore_index=True)
    jan.to_csv(TRAT / "janelas_pico.csv", index=False, float_format="%.4f")
    servicos["fev2019"][1].to_csv(TRAT / "servico_calibracao.csv", index=False)
    servicos["marabr2019"][1].to_csv(TRAT / "servico_validacao.csv", index=False)
    servicos["dez2017"][1].to_csv(TRAT / "servico_dez2017.csv", index=False)

    x = servicos["fev2019"][1].S.values.astype(float)
    aj = ajustar(x)
    aj.to_csv(AN / "ajuste_distribuicoes.csv", index=False, float_format="%.6g")

    # Estabilidade do tempo de atendimento entre períodos (KS duas amostras)
    xv = servicos["marabr2019"][1].S.values.astype(float)
    xd = servicos["dez2017"][1].S.values.astype(float)
    ks_fv = stats.ks_2samp(x, xv)
    ks_fd = stats.ks_2samp(x, xd)

    cal = jan[jan.papel == "calibracao"]
    dez = jan[jan.papel == "cenario_demanda_alta"]
    ln = aj.set_index("distribuicao").loc["lognormal"]
    params = dict(
        fonte="Antczak & Weron (2019), Data 4(2):67, doi:10.3390/data4020067, CC-BY-NC",
        unidade_tempo="segundos",
        limiar_break_s=LIMIAR_BREAK,
        lambda_calibracao_por_hora=float(cal.lambda_por_hora.mean()),
        intervalo_medio_chegadas_s=float(3600 / cal.lambda_por_hora.mean()),
        lambda_dez2017_por_hora=float(dez.lambda_por_hora.mean()),
        intervalo_medio_chegadas_dez2017_s=float(3600 / dez.lambda_por_hora.mean()),
        caixas_abertos_medio_calibracao=float(cal.caixas_abertos_medio.mean()),
        caixas_abertos_medio_dez2017=float(dez.caixas_abertos_medio.mean()),
        caixas_abertos_v1_calibracao=float(cal.caixas_abertos_v1_fatias.mean()),
        gap_fechamento_s=GAP_FECHAMENTO,
        servico_media_s=float(x.mean()), servico_dp_s=float(x.std(ddof=1)), servico_n=int(len(x)),
        servico_distribuicao_escolhida="lognormal",
        servico_lognormal_media_s=float(ln.media_ajustada), servico_lognormal_dp_s=float(ln.dp_ajustado),
        servico_lognormal_scipy_params=json.loads(ln.parametros),
        ks2_fev_vs_marabr=dict(D=float(ks_fv.statistic), p=float(ks_fv.pvalue),
                               media_marabr=float(xv.mean())),
        ks2_fev_vs_dez=dict(D=float(ks_fd.statistic), p=float(ks_fd.pvalue), media_dez=float(xd.mean())),
        limpeza=log_limpeza,
    )
    (AN / "parametros_modelo.json").write_text(json.dumps(params, indent=2, ensure_ascii=False))

    # ---------------- Figuras ----------------
    # 1) Perfil horário de chegadas (todas as transações com atendente, fev/2019)
    s_all = ler(PERIODOS["fev2019"])
    s_all = s_all[s_all.WorkstationGroupID == 1]
    s_all["dia"] = s_all.BeginDateTime.dt.day_name()
    s_all["h"] = s_all.BeginDateTime.dt.hour
    perfil = s_all.groupby(["dia", "h"]).size() / s_all.groupby("dia").BeginDateTime.apply(lambda v: v.dt.date.nunique())
    fig, ax = plt.subplots(figsize=(8, 4))
    for dia in ["Monday", "Wednesday", "Thursday", "Friday", "Saturday"]:
        if dia in perfil.index.get_level_values(0):
            perfil.loc[dia].plot(ax=ax, marker="o", ms=3, label=dia)
    ax.set_xlabel("Hora do dia"); ax.set_ylabel("Transações por hora (média)")
    ax.set_title("Perfil horário de demanda nos caixas com atendente (fev/2019)")
    ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(FIG / "perfil_horario.png", dpi=130); plt.close(fig)

    # 2) Histograma + densidades ajustadas
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(x, bins=80, density=True, alpha=.45, color="gray", label=f"dados (n={len(x)})")
    xs = np.linspace(1, np.percentile(x, 99.5), 400)
    for _, r in aj.iterrows():
        dist = {"exponencial": stats.expon, "lognormal": stats.lognorm, "gamma": stats.gamma,
                "weibull": stats.weibull_min}[r.distribuicao]
        ax.plot(xs, dist.pdf(xs, *json.loads(r.parametros)), label=r.distribuicao)
    ax.set_xlabel("Tempo de atendimento S (s)"); ax.set_ylabel("Densidade")
    ax.set_title("Tempo de atendimento no pico (fev/2019) e distribuições ajustadas")
    ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(FIG / "histograma_ajustes.png", dpi=130); plt.close(fig)

    # 3) Q-Q das duas melhores
    fig, axs = plt.subplots(1, 3, figsize=(12, 4))
    q = np.linspace(0.005, 0.995, 200)
    emp = np.quantile(x, q)
    for ax, nome in zip(axs, ["lognormal", "gamma", "weibull"]):
        dist = {"lognormal": stats.lognorm, "gamma": stats.gamma, "weibull": stats.weibull_min}[nome]
        p = json.loads(aj.set_index("distribuicao").loc[nome].parametros)
        teo = dist.ppf(q, *p)
        ax.scatter(teo, emp, s=6); m = max(teo.max(), emp.max())
        ax.plot([0, m], [0, m], "r--", lw=1); ax.set_title(f"Q-Q {nome}")
        ax.set_xlabel("Quantil teórico (s)"); ax.set_ylabel("Quantil empírico (s)"); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(FIG / "qq_plots.png", dpi=130); plt.close(fig)

    # 4) ECDF dos 3 períodos (estabilidade)
    fig, ax = plt.subplots(figsize=(7, 4))
    for nome, v in [("fev/2019 (calibração)", x), ("mar-abr/2019 (validação)", xv), ("dez/2017", xd)]:
        vs = np.sort(v); ax.step(vs, np.arange(1, len(vs) + 1) / len(vs), label=nome)
    ax.set_xlim(0, 300); ax.set_xlabel("S (s)"); ax.set_ylabel("F(S)")
    ax.set_title("Distribuição empírica do tempo de atendimento por período")
    ax.legend(); ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(FIG / "ecdf_periodos.png", dpi=130); plt.close(fig)

    # 5) Contagens em 5 min dentro das janelas de calibração (índice de dispersão)
    s_cal = servicos["fev2019"][0]
    cont = s_cal.groupby([s_cal.data, (s_cal.hora * 12).astype(int)]).size()
    disp = cont.var(ddof=1) / cont.mean()
    params["contagens_5min"] = dict(media=float(cont.mean()), variancia=float(cont.var(ddof=1)),
                                    indice_dispersao=float(disp), n_intervalos=int(len(cont)))
    (AN / "parametros_modelo.json").write_text(json.dumps(params, indent=2, ensure_ascii=False))

    print(json.dumps({k: v for k, v in params.items() if k != "limpeza"}, indent=2, ensure_ascii=False))
    print(aj.to_string(index=False))
    print(jan.to_string(index=False))


if __name__ == "__main__":
    main()

"""
Simulador discreto orientado a eventos (SDOE) da zona de caixas com atendente.

Implementação de referência, independente do GenESyS, usada para:
  - verificação cruzada (N-versões) com o modelo GenESyS;
  - verificação contra resultados analíticos (M/M/c, Erlang C);
  - execução em lote dos experimentos (replicações, cenários).

Modelo (ver 03-modelo-conceitual):
  - entidades: clientes; chegadas por processo de Poisson (taxa lam, em clientes/s);
  - recursos: c caixas idênticos; fila única FIFO (simplificação documentada);
  - atendimento: variável aleatória S (lognormal ajustada aos dados);
  - eventos: CHEGADA, FIM_ATENDIMENTO; relógio avança para o próximo evento do calendário.
Tempo em segundos.
"""
from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field

import numpy as np

CHEGADA, FIM = 0, 1


@dataclass
class Config:
    lam: float                 # taxa de chegada (clientes/s)
    c: int                     # número de caixas
    servico: str = "lognormal"  # "lognormal" | "exponencial" | "deterministico"
    media_s: float = 82.56     # média do atendimento (s)
    dp_s: float = 50.09        # desvio-padrão do atendimento (s) (lognormal)
    aquecimento: float = 1800.0  # s descartados no início (warm-up)
    duracao: float = 10800.0     # s medidos após o aquecimento (janela de pico de 3 h)
    chegadas_fixas: list | None = None  # lista de instantes de chegada (teste determinístico)
    servicos_fixos: list | None = None  # lista de tempos de atendimento (teste determinístico)
    trace: bool = False


@dataclass
class Resultado:
    esperas: np.ndarray            # espera na fila de cada cliente que iniciou atendimento após o aquecimento
    ociosidade_antes: np.ndarray   # ociosidade do caixa antes de cada início de atendimento (0 se cliente esperou)
    Lq_medio: float                # nº médio na fila (média temporal, período medido)
    utilizacao: float              # fração média de caixas ocupados (período medido)
    atendidos: int
    chegadas: int
    trace: list = field(default_factory=list)

    @property
    def Wq_medio(self):
        return float(self.esperas.mean()) if len(self.esperas) else float("nan")

    def p_espera_maior(self, t):
        return float((self.esperas > t).mean()) if len(self.esperas) else float("nan")


def _gerador_servico(cfg: Config, rng: np.random.Generator):
    if cfg.servicos_fixos is not None:
        it = iter(cfg.servicos_fixos)
        return lambda: next(it)
    if cfg.servico == "exponencial":
        return lambda: rng.exponential(cfg.media_s)
    if cfg.servico == "deterministico":
        return lambda: cfg.media_s
    # lognormal parametrizada por média e desvio-padrão da própria lognormal
    # (mesma parametrização de LOGN(média, dp) do GenESyS/Arena)
    s2 = math.log(1 + (cfg.dp_s / cfg.media_s) ** 2)
    mu = math.log(cfg.media_s) - s2 / 2
    sig = math.sqrt(s2)
    return lambda: rng.lognormal(mu, sig)


def simular(cfg: Config, seed: int | None = None) -> Resultado:
    rng = np.random.default_rng(seed)
    gera_s = _gerador_servico(cfg, rng)
    fim_sim = cfg.aquecimento + cfg.duracao

    cal: list = []  # calendário de eventos: (tempo, seq, tipo, dado)
    seq = 0

    def agenda(t, tipo, dado=None):
        nonlocal seq
        heapq.heappush(cal, (t, seq, tipo, dado))
        seq += 1

    if cfg.chegadas_fixas is not None:
        for t in cfg.chegadas_fixas:
            agenda(t, CHEGADA)
    else:
        agenda(rng.exponential(1 / cfg.lam), CHEGADA)

    fila: list = []                     # instantes de chegada dos clientes na fila (FIFO)
    livres = list(range(cfg.c))         # caixas livres, em ordem de liberação (o mais antigo primeiro)
    livre_desde = {k: 0.0 for k in range(cfg.c)}
    ocupados = 0
    esperas, ocios, trace = [], [], []
    area_q = area_b = 0.0
    t_ult = 0.0
    n_cheg = n_atend = 0

    def acumula(t):
        nonlocal area_q, area_b, t_ult
        a, b = max(t_ult, cfg.aquecimento), min(t, fim_sim)
        if b > a:
            area_q += len(fila) * (b - a)
            area_b += ocupados * (b - a)
        t_ult = t

    def inicia(t, t_chegada):
        nonlocal ocupados, n_atend
        k = livres.pop(0)
        ocupados += 1
        s = gera_s()
        agenda(t + s, FIM, k)
        if t >= cfg.aquecimento:
            esperas.append(t - t_chegada)
            ocios.append(t - livre_desde[k] if t == t_chegada else 0.0)
            n_atend += 1
        if cfg.trace:
            trace.append((round(t, 6), "INICIO", k, round(t - t_chegada, 6), round(s, 6)))

    while cal:
        t, _, tipo, dado = heapq.heappop(cal)
        if t > fim_sim:
            break
        acumula(t)
        if tipo == CHEGADA:
            if t >= cfg.aquecimento:
                n_cheg += 1
            if cfg.trace:
                trace.append((round(t, 6), "CHEGADA", None, len(fila), None))
            if cfg.chegadas_fixas is None:
                agenda(t + rng.exponential(1 / cfg.lam), CHEGADA)
            if livres:
                inicia(t, t)
            else:
                fila.append(t)
        else:  # FIM de atendimento no caixa `dado`
            ocupados -= 1
            livres.append(dado)
            livre_desde[dado] = t
            if cfg.trace:
                trace.append((round(t, 6), "FIM", dado, len(fila), None))
            if fila:
                inicia(t, fila.pop(0))
    acumula(fim_sim)
    return Resultado(np.array(esperas), np.array(ocios), area_q / cfg.duracao,
                     area_b / (cfg.duracao * cfg.c), n_atend, n_cheg, trace)


# ---------------- Resultados analíticos M/M/c (Erlang C) ----------------
def erlang_c(lam: float, mu: float, c: int):
    """Retorna dict com P(espera), Wq, Lq, rho para M/M/c (lam, mu em 1/s)."""
    a = lam / mu
    rho = a / c
    if rho >= 1:
        return dict(rho=rho, Pw=1.0, Wq=math.inf, Lq=math.inf)
    soma = sum(a ** k / math.factorial(k) for k in range(c))
    topo = a ** c / math.factorial(c) / (1 - rho)
    pw = topo / (soma + topo)
    wq = pw / (c * mu - lam)
    return dict(rho=rho, Pw=pw, Wq=wq, Lq=lam * wq)


def erlang_c_p_espera_maior(lam, mu, c, t):
    r = erlang_c(lam, mu, c)
    return r["Pw"] * math.exp(-(c * mu - lam) * t)


def aprox_mgc_wq(lam, media, dp, c):
    """Aproximação de Allen-Cunneen para M/G/c: Wq ≈ Wq(M/M/c) * (1 + CV_s^2)/2."""
    r = erlang_c(lam, 1 / media, c)
    return r["Wq"] * (1 + (dp / media) ** 2) / 2

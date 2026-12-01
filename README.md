# MS6 — Dimensionamento de caixas com atendente no pico de um supermercado

Projeto técnico-científico de modelagem e simulação, INE5425 (UFSC, 2026-2).
**Paradigma:** simulação discreta orientada a eventos. **Simulador:** GenESyS (com implementação de referência em Python).
**Dados:** registros reais de PDV de um supermercado (Antczak & Weron, 2019, doi:10.3390/data4020067, CC-BY-NC).

**Relatório final:** [`08-relatorio/relatorio_final.pdf`](08-relatorio/relatorio_final.pdf)

## Resultado em uma frase

Com a meta Wq ≤ 60 s e P(espera > 5 min) ≤ 5%, os ~8 caixas atuais não bastam: são necessários **9 caixas** no pico típico e **10** no pico de dezembro, e há interação forte entre caixas e demanda.

## Estrutura

```
01-gerenciamento/        termo de abertura, plano, registro de decisões, acompanhamento
02-especificacao/        especificação do sistema (fronteiras, fatos x hipóteses x desconhecidos)
03-modelo-conceitual/    modelo conceitual, diagrama de fluxo, grafo de eventos (.dot + .png)
04-dados/
  brutos/                zip ORIGINAL dos autores (intocado) + SHA256SUMS
  tratados/              dados preparados (CSV)
  analise/               script de análise, ajuste de distribuições, parâmetros (JSON), figuras
05-modelo-computacional/
  genesys/               modelos .gen (gerados por script) + comparação cruzada
  python/                simulador SDOE de referência (simulador.py)
06-verificacao-validacao/ script V&V, evidências (CSV, figuras)
07-experimentos/         plano, script, saídas por replicação, resumos, figuras
08-relatorio/            relatório final (.md e .pdf)
scripts/reproduzir.sh    regenera TUDO a partir dos dados brutos
```

## Como reproduzir

```bash
pip install -r requirements.txt      # numpy, pandas, scipy, matplotlib
bash scripts/reproduzir.sh           # ~1 min; o PDF requer pandoc + xelatex
```

Sementes fixas: os resultados são idênticos a cada execução. Todos os parâmetros dos modelos vêm de `04-dados/analise/parametros_modelo.json`.

Para rodar no GenESyS: abra os arquivos em `05-modelo-computacional/genesys/` (instruções no README dessa pasta).

## Rastreabilidade

- Decisões: `01-gerenciamento/03_registro_decisoes.md` (D1–D12).
- Histórico de versões: `git log` (o repositório git está incluído no zip).
- Ligação entre pergunta, hipótese, experimento e resultado: seções 1 e 9 do relatório.

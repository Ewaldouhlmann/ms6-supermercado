#!/usr/bin/env bash
# Reproduz todo o estudo a partir dos dados brutos.
# Requisitos: Python >= 3.10 com numpy, pandas, scipy, matplotlib (ver requirements.txt).
# Para o PDF do relatório: pandoc + xelatex (opcional).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "[0/5] Conferindo integridade dos dados brutos"
(cd 04-dados/brutos && sha256sum -c SHA256SUMS)

echo "[1/5] Análise dos dados de entrada"
python3 04-dados/analise/analise_dados.py > 04-dados/analise/log_execucao.txt

echo "[2/5] Gerando modelos GenESyS (.gen)"
python3 05-modelo-computacional/genesys/gerar_modelos_genesys.py

echo "[3/5] Verificação e validação"
python3 06-verificacao-validacao/vv.py > 06-verificacao-validacao/log_execucao.txt

echo "[4/5] Experimentos"
python3 07-experimentos/experimentos.py > 07-experimentos/saidas/log_execucao.txt

echo "[5/5] Relatório (PDF)"
if command -v pandoc >/dev/null && command -v xelatex >/dev/null; then
  (cd 08-relatorio && pandoc relatorio_final.md -o relatorio_final.pdf --pdf-engine=xelatex \
     -V geometry:margin=2.2cm -V mainfont="DejaVu Serif" -V monofont="DejaVu Sans Mono" \
     -V fontsize=11pt -V lang=pt-BR --toc --number-sections --resource-path=.:..)
else
  echo "pandoc/xelatex não encontrados: PDF não gerado (o .md continua disponível)"
fi
echo "Concluído."

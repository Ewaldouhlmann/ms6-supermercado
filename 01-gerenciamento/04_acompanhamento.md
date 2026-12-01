# Acompanhamento do Projeto

| Data | Marco / evento | Situação | Observações |
|---|---|---|---|
| 28/11 | Enunciado analisado; sistema e paradigma escolhidos | ✔ | D1, D2 |
| 28/11 | Dados obtidos (zip original + SHA-256) | ✔ | Download bloqueado no ambiente; baixado pelo navegador (R2) |
| 28/11 | Análise exploratória | ✔ | Constatado que o `TranID` tem código de caixa de tamanho variável; adotado o OperatorID como identificador do servidor |
| 28/11 | Ajuste de distribuições | ✔ | Lognormal adere (KS p = 0,14, n = 5.765) |
| 28/11 | Simulador Python + verificação V1–V5 | ✔ | 17/18 comparações com a teoria dentro do IC de 95% (a exceção é um evento raro, ver relatório) |
| 28/11 | 1ª validação (estimador v1) | ✘ | Fração de ociosidade 3× maior que a observada |
| 28/11 | Estimador de caixas revisado (v2) e 2ª validação | ✔ parcial | Média compatível; diferenças em janelas individuais documentadas (D6) |
| 28/11 | Experimentos E0–E3 | ✔ | Defeito no nº de replicações corrigido (D12) |
| 28/11 | Modelos `.gen` gerados | ✔ | Execução no GenESyS pendente (analista) |
| 28/11 | Relatório (1ª versão) | ✔ | |
| 28/11 | Auditoria contra o enunciado; correções (comparação de ferramentas, matriz de rastreabilidade, descrição textual do sistema) | ✔ | |
| 01/12 | Executar `.gen` no GenESyS e preencher a Tabela de comparação cruzada | ☐ | Ver `05-modelo-computacional/genesys/README.md` |
| 03/12 | Revisão final, `.zip`, entrega | ☐ | |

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
| 28/11 | Relatório (1ª versão) | ✔ | |
| 28/11 | Auditoria contra o enunciado; correções (comparação de ferramentas, matriz de rastreabilidade, descrição textual do sistema) | ✔ | |
| 01/12 | Escolha da ferramenta consolidada: simulador próprio em Python | ✔ | D7 |
| 01/12 | Repositório publicado; README detalhado com método, resultados e reprodução | ✔ | Histórico de versões no git |
| 01/12 | Revisão final contra o enunciado; pendências registradas no relatório (seção 12) | ✔ | 5 pendências, todas ligadas às limitações da seção 10.1 |
| 01/12 | `.zip` de entrega gerado (inclui o histórico de versões) | ✔ | |
| 03/12 | Entrega no Moodle | ☐ | Prazo: 22h |

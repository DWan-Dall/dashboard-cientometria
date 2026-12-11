# Experimento de adulteração (1 byte)

Origem: sintético (tests/sinteticos.py, n=300, seed=7), modo original. Gerado por `scripts/avaliacao_integridade.py`.

> Dados SINTÉTICOS: verifica o mecanismo de verificação, não a reprodução do artigo.

| caso | alvo | mecanismo esperado | detectado | mensagem (1ª) |
|---|---|---|---|---|
| controle (sem alteração) | `—` | nenhum problema | não | — |
| 1 byte na exportação importada | `arquivos/<1ª exportação>` | SHA-256 da entrada | sim | entrada scopus-port.csv: SHA-256 no projeto difere do registrado |
| 1 byte em corpus.csv | `corpus.csv` | saidas_sha256 + hash do corpus recalculado | sim | saída alterada, ausente ou acrescentada: corpus.csv |
| 1 byte em contagens.json | `contagens.json` | saidas_sha256 | sim | saída alterada, ausente ou acrescentada: contagens.json |
| 1 byte em graficos/01-fluxo.png | `graficos/01-fluxo.png` | saidas_sha256 | sim | saída alterada, ausente ou acrescentada: graficos/01-fluxo.png |
| contagem alterada no manifesto.json | `manifesto.json` | integridade do próprio manifesto | sim | contagens do manifesto diferem de contagens.json |
| 1 byte no corpus.csv do pacote ZIP (sem recálculo) | `corpus.csv` | inventário do pacote (inspeção antes da extração) | sim | SHA-256 diferente do manifesto (arquivo alterado): execucao/20261211T202121Z_77f4e0bb295d/corpus.csv |
| 1 byte no corpus.csv do pacote ZIP (inventário recalculado) | `corpus.csv` | manifesto da execução, na restauração | sim | restauração recusada: resultados não conferem com o manifesto da execução: saída alterada, ausente ou acrescentada: corp |

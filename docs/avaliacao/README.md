# Avaliação experimental

Resultados: [`RESULTADOS.md`](RESULTADOS.md) (e `resultados.json`), gerados por
`python scripts/avaliacao_experimental.py --saida docs/avaliacao`. Achados novos: AUDITORIA, achados 16 e 17.

> **Natureza dos dados.** Tudo aqui roda sem dados licenciados: um conjunto **controlado e anotado**
> (`tests/conjunto_controlado.py`: 290 registros, 195 obras, casos difíceis escritos à mão nos formatos de
> Lens, Scopus, IEEE e SciELO) e dados **sintéticos** (`tests/sinteticos.py`, `gerar_escala`). Eles medem o
> comportamento das regras em casos conhecidos. **Não comprovam a reprodução do artigo** e não substituem a
> execução sobre as 16.845 entradas reais — os comandos para isso estão abaixo.

## O que foi executado e o que mostra

| # | Teste | Situação | Leitura |
|---|---|---|---|
| 1 | Deduplicação: P/R/F1 de pares, por categoria de caso difícil, obras perdidas | ✓ controlado | original F1 0,32 (perde 20 de 195 obras); corrigida F1 0,91 (nenhuma perdida). Limites comuns aos modos: achado 17 |
| 1 | Mapeamento de campos por base (título, ano, citações, resumo) | ✓ controlado | original lê 0% dos títulos e citações do IEEE (nomes reais das colunas); corrigida, 100% em todas |
| 1 | Lista de pares para revisão × gabarito | ✓ controlado | no corrigido, acha 12 dos 13 pares que restaram (revocação 0,92) |
| 2 | Reprodutibilidade (processos/pastas limpos, `PYTHONHASHSEED` e fuso diferentes) | ✓ sintético | contagens, estratos, hash do corpus, ranking e todos os CSV/JSON de dados idênticos; o que difere está explicado arquivo a arquivo (procedência por definição; imagens com ID; achado 16) |
| 2 | Entre máquinas/versões de Python | ✓ contínuo | o CI roda Python 3.11 e 3.12 contra o mesmo retrato esperado (`tests/regressao/esperado.json`) e a equivalência com os scripts originais |
| 2 | Mutações (uma decisão por vez) | ✓ sintético | cada mutação altera primeiro a etapa que ela afeta; `normalizar_doi` não muda nada no sintético porque ele não tem DOIs em formatos diferentes — o conjunto controlado mostra o efeito (0,56 → 1,0 em `doi_formato`) |
| 3 | Monte Carlo ±15% (10.000 simulações): Spearman, Kendall tau-b, retenção Top-k | ✓ sintético · **real pendente** | ver RESULTADOS §3; com os dados reais, rodar o comando abaixo |
| 3 | Cobertura externa (Dias et al.) | ✓ executado pela autora (AUDITORIA §8.1) | 22 referências de Dias et al. localizadas nos brutos e no corpus, original × corrigido (`cientometria/validacao.py`) |
| 4 | Tempo e memória: 1.000 / 10.000 / 16.845 / 50.000 registros | ✓ sintético · **real pendente** | deduplicação por tabela de hash (linear), não O(n²); bibliometria domina o tempo. O corpus sintético é ~2,7× maior que o real, então o tempo de bibliometria é um limite superior |
| 4 | Consistência analítica com referências independentes | ✓ sintético | produção anual, arestas de coocorrência, Louvain (ARI = 1 com a mesma semente) e Callon recalculados = sistema. Louvain com outras sementes: ARI médio 0,42 — o agrupamento depende da semente (por isso a semente é fixa e o mapa deve ser citado com o ID da execução). bibliometrix (R) **não** executado aqui |
| 5 | Usuários (SUS) | **pendente** (precisa de pessoas) | instrumento e protocolo em [`SUS.md`](SUS.md); cálculo: `--sus respostas.csv` |

## Com as exportações reais (rodar na sua máquina)

As exportações não entram no repositório (licença). Com a pasta das 8 exportações originais:

```bash
python scripts/avaliacao_experimental.py --dados /caminho/das/exportacoes --so sensibilidade desempenho_real --saida /tmp/avaliacao_real
```

- `sensibilidade`: 10.000 simulações ±15% sobre o corpus real (Spearman, Kendall, Top-10/13/50/100 e o Núcleo A
  com corte fixo). Leva alguns minutos com ~2.068 artigos (Kendall é O(n²), calculado em 1.000 simulações).
- `desempenho_real`: tempo por etapa e memória sobre as 16.845 entradas, e o **maior bloco** da lista de
  revisão (se passar de 3.000, parte dos pares não foi comparada — achado 17).

Para o benchmark de deduplicação com registros reais: montar 100–300 registros reais com gabarito no mesmo
formato de `tests/conjunto_controlado.py` (arquivo, linha, obra, categoria) — o código de medição é o mesmo
(`cientometria.avaliacao.grupos_deduplicacao` + `metricas_pares`). Não versionar esse conjunto.

## Como relatar (sugestão)

- Relatar os resultados **por categoria** da deduplicação, além do F1 global: o global depende da proporção de
  casos difíceis que se escolheu colocar no conjunto.
- Deixar explícito o que é controlado/sintético e o que foi executado nas exportações reais.
- Reprodutibilidade: "contagens, ranking e hash do corpus idênticos entre execuções independentes; artefatos
  que embutem o ID da execução (figuras, PDF, procedência) diferem por construção".
- Não ajustar parâmetros a partir destes resultados: divergência é achado (AUDITORIA), não meta.

## Experimento de adulteração

```bash
python scripts/avaliacao_integridade.py --saida docs/avaliacao
```

Altera 1 byte de cada tipo de arquivo de uma execução sintética (entrada importada, `corpus.csv`,
`contagens.json`, gráfico PNG, `manifesto.json`, `corpus.csv` dentro do pacote ZIP com e sem inventário
recalculado) e registra se `verificar_execucao`, `verificar_integridade`, `pacote.inspecionar` ou a
restauração detectam a alteração. Resultado em `INTEGRIDADE.md` / `integridade.json`.

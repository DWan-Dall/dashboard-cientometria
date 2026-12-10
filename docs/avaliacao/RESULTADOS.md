# Avaliação experimental — resultados gerados (2026-12-10 20:02 UTC)

Versão 0.3.1, Python 3.13.18. Gerado por `scripts/avaliacao_experimental.py`.

> Dados CONTROLADOS (anotados à mão) e SINTÉTICOS. Medem o comportamento das regras em casos
> conhecidos; não comprovam a reprodução do artigo nem substituem a execução sobre as exportações reais.

## 1. Deduplicação (conjunto controlado)

290 registros, 195 obras, 4 bases. Métricas sobre pares de registros.

| modo | precisão | revocação | F1 | VP | FP | FN | obras perdidas | descartados |
|---|---|---|---|---|---|---|---|---|
| original | 0.209 | 0.648 | 0.316 | 68 | 258 | 37 | 20 de 195 | 45 |
| variante_exclusao | 0.209 | 0.648 | 0.316 | 68 | 258 | 37 | 20 de 195 | 45 |
| corrigida | 0.948 | 0.876 | 0.911 | 92 | 5 | 13 | 0 de 195 | 0 |

Por categoria (revocação; FP = fusões indevidas):

| categoria | registros | original | variante_exclusao | corrigida |
|---|---|---|---|---|
| doi_formato | 36 | rev 0.556 · FP 28 | rev 0.556 · FP 28 | rev 1.0 · FP 0 |
| doi_identico | 40 | rev 1.0 · FP 0 | rev 1.0 · FP 0 | rev 1.0 · FP 0 |
| preprint_publicado | 16 | rev 1.0 · FP 0 | rev 1.0 · FP 0 | rev 1.0 · FP 0 |
| preprint_titulo_mudou | 8 | rev 0.0 · FP 0 | rev 0.0 · FP 0 | rev 0.0 · FP 0 |
| sem_doi_em_uma_base | 20 | rev 0.0 · FP 0 · desc 10 | rev 0.0 · FP 0 · desc 10 | rev 1.0 · FP 0 |
| titulo_acentos | 10 | rev 0.0 · FP 0 · desc 5 | rev 0.0 · FP 0 · desc 5 | rev 0.0 · FP 0 |
| titulo_pontuacao_caixa | 20 | rev 0.0 · FP 0 · desc 10 | rev 0.0 · FP 0 · desc 10 | rev 0.6 · FP 0 |
| titulos_identicos_distintos | 10 | rev — · FP 5 | rev — · FP 5 | rev — · FP 5 |
| titulos_parecidos_distintos | 20 | rev — · FP 0 | rev — · FP 0 | rev — · FP 0 |
| triplicata | 30 | rev 1.0 · FP 0 | rev 1.0 · FP 0 | rev 1.0 · FP 0 |
| unica_com_doi | 60 | rev — · FP 105 | rev — · FP 105 | rev — · FP 0 |
| unica_sem_doi | 20 | rev — · FP 0 · desc 20 | rev — · FP 0 · desc 20 | rev — · FP 0 |

Mapeamento de campos (fração de registros com o valor lido igual ao exportado):

| modo | base | title | year | citations | abstract |
|---|---|---|---|---|---|
| original | ieee | 0.0 | 1.0 | 0.0 | 1.0 |
| original | lens | 1.0 | 1.0 | 1.0 | 1.0 |
| original | scielo | 1.0 | 1.0 | — | 1.0 |
| original | scopus | 1.0 | 1.0 | 1.0 | 1.0 |
| variante_exclusao | ieee | 0.0 | 1.0 | 0.0 | 1.0 |
| variante_exclusao | lens | 1.0 | 1.0 | 1.0 | 1.0 |
| variante_exclusao | scielo | 1.0 | 1.0 | — | 1.0 |
| variante_exclusao | scopus | 1.0 | 1.0 | 1.0 | 1.0 |
| corrigida | ieee | 1.0 | 1.0 | 1.0 | 1.0 |
| corrigida | lens | 1.0 | 1.0 | 1.0 | 1.0 |
| corrigida | scielo | 1.0 | 1.0 | — | 1.0 |
| corrigida | scopus | 1.0 | 1.0 | 1.0 | 1.0 |

Lista de pares para revisão humana (`correspondencias_duvidosas`) contra o gabarito:

- original: restaram 5 pares duplicados após a deduplicação; a lista sugeriu 20 pares, 4 corretos (precisão 0.2, revocação 0.8).
- variante_exclusao: restaram 5 pares duplicados após a deduplicação; a lista sugeriu 20 pares, 4 corretos (precisão 0.2, revocação 0.8).
- corrigida: restaram 13 pares duplicados após a deduplicação; a lista sugeriu 34 pares, 12 corretos (precisão 0.353, revocação 0.923).

## 2. Reprodutibilidade

Duas execuções do mesmo projeto em processos e pastas limpos, com PYTHONHASHSEED e fuso diferentes.

- contagens idênticas: **True**; estratos: **True**; hash do corpus: **True**; ranking (127 artigos, escore com 9 casas): **True**
- 45 de 71 arquivos com SHA-256 idêntico (todos os CSV/JSON de dados: 45).
- Diferentes, e por quê:

  - `bibliometria/coocorrencia_clusters.csv`: mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16
  - `bibliometria/coocorrencia_componentes.csv`: mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16
  - `bibliometria/coocorrencia_mapa_tematico.csv`: mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16
  - `graficos/01-fluxo.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/02-estratos.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/03-escore.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/04-producao-anual.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/10-palavras-chave.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/11-tecnologias.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/13-rede-palavras.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/14-mapa-tematico.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/16-tecnologias-ano.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/17-sobreposicao.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `graficos/18-sobreposicao-combinacoes.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `manifesto.json`: registro de procedência: ID, data/hora e caminhos da execução (por definição únicos)
  - `relatorios/csv/bib_cap_mapa_tematico.csv`: mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16
  - `relatorios/csv/bib_coocorrencia_clusters.csv`: mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16
  - `relatorios/csv/bib_coocorrencia_componentes.csv`: mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16
  - `relatorios/csv/bib_coocorrencia_mapa_tematico.csv`: mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16
  - `relatorios/csv/procedencia.csv`: registro de procedência: ID, data/hora e caminhos da execução (por definição únicos)
  - `relatorios/figuras_capitulo/categorias_tecnologicas.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `relatorios/figuras_capitulo/mapa_tematico.csv`: mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16
  - `relatorios/figuras_capitulo/mapa_tematico.png`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `relatorios/relatorio.pdf`: imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)
  - `relatorios/relatorio_metodologico.md`: registro de procedência: ID, data/hora e caminhos da execução (por definição únicos)
  - `relatorios/resultados.xlsx`: planilha: aba de procedência com ID/data da execução e metadados de data do XLSX

### Mutações (uma decisão por vez a partir do modo original)

| mutação | etapa alvo | primeira etapa alterada | Δ após DOI | Δ únicos | Δ candidatos | Δ corpus | Δ A | Δ B | Δ P | Δ D |
|---|---|---|---|---|---|---|---|---|---|---|
| variante_exclusao (modo) | exclusão | corpus | 0 | 0 | 0 | 34 | 0 | -12 | 11 | 35 |
| corrigida (modo) | várias | apos_doi | 124 | 151 | 109 | 84 | 1 | -10 | 31 | 62 |
| mapeamento_tolerante | leitura | unicos | 0 | 27 | 21 | 8 | 0 | 0 | 6 | 2 |
| normalizar_doi | deduplicação DOI | nenhuma | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| manter_sem_doi | deduplicação DOI | apos_doi | 124 | 113 | 78 | 26 | 1 | 3 | 15 | 7 |
| sem o termo de exclusão 'dam' | exclusão | corpus | 0 | 0 | 0 | 57 | 0 | -11 | 25 | 43 |
| cortes +5 | estratos | Núcleo B | 0 | 0 | 0 | 0 | 0 | -8 | -7 | 15 |
| peso de citações +15% | escore/estratos | Núcleo B | 0 | 0 | 0 | 0 | 0 | -4 | -4 | 8 |

## 3. Sensibilidade do escore (Monte Carlo)

Origem: sintético (gerador de tests/sinteticos.py, n=1500, seed=11); estratos {'Núcleo A': 3, 'Núcleo B': 30, 'Periférico': 96, 'Descarte': 88}; 10000 simulações, cada peso × U(1−0.15, 1+0.15).

- Spearman com a ordenação original: média 0.9979, P5 0.9938, mín. 0.9895
- Kendall tau-b (1000 simulações): média 0.9728, P5 0.9456, mín. 0.9258

| Top-k | retenção média | P5 | mín. | simulações com 100% |
|---|---|---|---|---|
| 10 | 0.967 | 0.9 | 0.8 | 0.685 |
| 13 | 0.967 | 0.846 | 0.846 | 0.647 |
| 50 | 0.989 | 0.96 | 0.96 | 0.503 |
| 100 | 0.972 | 0.94 | 0.92 | 0.15 |

Núcleo A (k=3) com corte fixo: média 3.0 permanecem; todos permanecem em 100.0% das simulações; tamanho do Núcleo A entre 3 e 3. Pelo ranking (top-3): todos em 100.0%.

## 4. Desempenho

Máquina: 4 CPU, Python 3.13.18. Dados sintéticos em escala (`gerar_escala`: ~30% de registros repetidos entre bases, ~12% sem DOI, resumos de ~150 palavras); tempo de parede por etapa; memória = pico do processo. A deduplicação do pipeline usa tabelas de hash (`drop_duplicates`), não comparação O(n²); a lista de pares para revisão usa blocagem.

| registros | únicos | corpus | leitura (s) | triagem (s) | bibliometria (s) | pares p/ revisão (s) | total (s) | memória (MB) | maior bloco (revisão) |
|---|---|---|---|---|---|---|---|---|---|
| 1.000 | 633 | 328 | 0.027 | 0.145 | 0.666 | 0.04 | 0.878 | 117.7 | 110 |
| 10.000 | 6.219 | 3.310 | 0.095 | 0.668 | 3.262 | 0.57 | 4.595 | 394.5 | 1053 |
| 16.845 | 10.451 | 5.550 | 0.157 | 1.12 | 5.503 | 1.494 | 8.274 | 603.5 | 1770 |
| 50.000 | 30.922 | 16.395 | 0.471 | 3.19 | 16.284 | 2.463 | 22.408 | 1611.3 | 5210 |

A lista de pares para revisão ignora blocos com mais de 3.000 títulos (mesma primeira palavra significativa); registros em blocos ignorados nestas medidas: 10329.

## 5. Consistência analítica (referências independentes, mesmo corpus)

- Produção anual igual à contagem direta por ano: **True**
- Arestas de coocorrência iguais à contagem independente: **True** (120 × 120)
- Louvain (NetworkX, mesma semente) × partição do sistema: ARI = 1.0 (21 nós); com 20 outras sementes: ARI médio 0.421, mín. 0.179
- Mapa temático (Callon), diferença máxima entre o sistema e o recálculo: 0.0
- bibliometrix: não executado: R/bibliometrix indisponível neste ambiente

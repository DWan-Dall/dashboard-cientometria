# Auditoria (Fase 1) — inventário, duplicidades e achados

Data: 10/11/2026 · Branch: `feat/unificacao-cientometria` (a partir de `metodo-validado`, `cde0312`).

Regra aplicada: os números do artigo são **referências históricas a verificar**, não metas. Nenhum
parâmetro foi alterado para aproximar resultados desses números.

## 1. Inventário das fontes

### Fonte A — `DWan-Dall/cientometria` (1 commit, `a54a989`)
| Arquivo | Conteúdo | Destino |
|---|---|---|
| `strings_busca_por_base.md` | Strings EN/PT para Scopus, WoS, OpenAlex, Lens, SciELO, Google Scholar; período 2000–2025; artigos e revisões; bloco costeiro e reforço Brasil/SC | Referenciado em METHODOLOGY.md §1 (protocolo de busca) |
| `checklist_exportacao_por_base.md` | Formatos e campos a exportar por base | Base da ingestão multiformato e de `diagnostico.LIMITACOES` |
| `log_buscas_template.csv` | Cabeçalho do log (Base, String, DataHora, Filtros, Resultados, Arquivo) | `docs/log_buscas_template.csv` |
| `bloc.txt` | Duas strings de rascunho (EN e PT com Brasil/SC) | Citado em METHODOLOGY.md |
| `main.R`, `Relatorio_Cientometria.Rmd` | Roteiro **bibliometrix** (convert2df, mergeDbSources, biblioAnalysis, co-palavra, co-citação, acoplamento, thematicMap) — não faz triagem | Reimplementado em `cientometria/bibliometria.py`; versão R em `R/relatorio_bibliometrix.Rmd` |

### Fonte B — `DWan-Dall/dashboard-cientometria`
| Componente | Situação encontrada | Destino |
|---|---|---|
| `cientometria/` (branch `metodo-validado`) | Pacote com modos original/variante/corrigida, robustez, validação externa, diagnósticos | **Núcleo único** do método; ampliado |
| `referencia/fase2..5.py` | Scripts originais de jan/2026 | Mantidos sem alteração (golden master) |
| `tests/` | 12 testes, incl. equivalência sintética pacote × scripts originais | Mantidos sem alteração + 45 novos |
| `notebooks/replicacao_cientometria.ipynb` | Reexecução dos scripts originais (Colab), conferência ✓/✗, robustez, validação Dias et al. 2025 | Mantido; **sem saídas gravadas** (ver achado 9) |
| `scripts/pipeline.py` | Ponte PHP → pacote | **Corrigido** (achado 1) |
| `scripts/pipeline_legado.py` | Pipeline Python antigo com regras próprias | Mantido como legado; só `load_file` era usado |
| `scripts/pipeline.R` | **Segunda implementação da triagem**, regras diferentes | Desativado (achado 4) |
| `index.php`, `run_pipeline.php` | Página única de upload+triagem | Preservada como `triagem_rapida.php`; nova interface modular |
| `Dockerfile`, `docker-compose.yml` | PHP + Python + R | Atualizados (R opcional, volume de dados) |
| Branches `codex/*` (11) | Já incorporadas em `main` via PRs #1–#11 | Nenhuma ação |

### Fonte C — `DWan-Dall/analise-aprofundada-v3` (1 commit, `71160e1`)
| Arquivo | Conteúdo | Destino |
|---|---|---|
| `cientometria_master.R` (v2.3, 1.005 linhas) | Diagnóstico de colunas, bases, "áreas", periódicos, países, coautoria (3 camadas), palavras-chave e coocorrência, clusters, séries temporais, scores por ano, tecnologias, sobreposição entre bases (matriz, Sankey) | `cientometria/bibliometria.py`, `graficos.py`, `consolidacao.sobreposicao` |
| `dados/DB_Cientometria_COMPLETA.csv` / `_Expandida_ver01.xlsx` | **Corpus publicado** (2.068 linhas, 29/21 colunas) enriquecido depois da triagem (autores, afiliações, `source_database` reconstruída, tecnologias) | Usado **localmente** como referência real de auditoria; **não copiado** para este repositório |
| `resultados_cientometria/` | Saídas do R (CSV/PNG) | Usadas para conferir a migração (§3) |
| `Códigos para Referência/` | Versões anteriores (`main*.R`, `R-de-rodrigo.R`) e resultados antigos; cópia idêntica dos dados (mesmo MD5) | Somente histórico |

### Fonte D — sessão Perplexity
Não acessível nesta sessão (host bloqueado na rede do ambiente). **Pendente**: extrair as decisões
registradas (ver TODO.md). Mesmo quando extraídas, respostas geradas por IA são registradas como
decisões/propostas, não como evidência científica.

## 2. Duplicidades e exclusividades

| Funcionalidade | A | B | C | Decisão |
|---|---|---|---|---|
| Triagem C*/R*/T*/A* | — | Python (pacote) **e** R (`pipeline.R`, regras diferentes) **e** Python legado | consome o resultado | Só o pacote Python |
| Leitura de exportações | bibliometrix | CSV/TSV/XLSX/BIB (BIB quebrado) | CSV consolidado | `ingestao.py` |
| Deduplicação | `mergeDbSources` | DOI→título (pacote); outra no R | `artigo_id` DOI→título | Pacote (triagem) + `consolidacao.id_obra` (análises) |
| Séries temporais, periódicos, países, coautoria, palavras-chave, tecnologias, sobreposição | parcial (bibliometrix) | gráficos simples no R legado | completo (R) | `bibliometria.py` |
| Co-citação, acoplamento, mapa temático | bibliometrix | — | — | `bibliometria.py` + Rmd opcional |
| Robustez, validação externa, diagnósticos | — | pacote | — | pacote |
| Projetos, manifesto, comparação de execuções | — | — | — | novo |

## 3. Achados

### Achado 1 — o modo "original" do dashboard não era o original *(corrigido)*
`scripts/pipeline.py` terminava `montar_config` com `cfg.com(mapeamento_tolerante=True)` para **todos**
os modos, e lia os arquivos na ordem do upload, com leitor diferente (`sep=None`, `utf-8-sig`,
`on_bad_lines="skip"`). Como a deduplicação mantém o primeiro registro, a ordem altera quais citações,
anos e resumos sobrevivem. Evidência (dados sintéticos de `tests/sinteticos.py`):

| Execução | únicos | corpus | A/B/P/D |
|---|---|---|---|
| `Config.original()` (pacote) | 419 | 127 | 3/19/56/49 |
| dashboard "original", upload em ordem alfabética (antes) | 447 | 134 | 1/13/63/57 |
| dashboard "original", ordem invertida (antes) | 446 | 112 | 2/18/45/47 |
| dashboard "original" (depois, qualquer ordem) | 419 | 127 | 3/19/56/49 |

Correção: `ingestao.carregar_fontes` usa a leitura original (`pd.read_csv` padrão) e a ordem canônica das 8
exportações; o mapeamento tolerante só é usado na `corrigida` ou quando pedido explicitamente (execução
"personalizada"). Testes: `tests/test_adaptador_dashboard.py`.

### Achado 2 — o corpus publicado reproduz as fórmulas de escore, com uma corrupção de dados
Verificação interna (`python -m cientometria verificar-corpus`), sem precisar das exportações:
- C* e R* recalculados por min–max: **2.068/2.068** iguais.
- Escore 0–100 recalculado a partir dos componentes publicados: **2.068/2.068** iguais **depois** de
  corrigir A*; com o A* do CSV, só 2/2.068.
- Estrato coerente com o escore e os cortes 70/50/30: **2.068/2.068**; estratos = 13/494/1.508/53.
- **A\* corrompido no CSV**: 641 linhas com `875` e `625` no lugar de `0,875` e `0,625` — típico de abrir/salvar
  em planilha com separador decimal brasileiro (há um `.~lock.DB_Cientometria_COMPLETA.csv#` do LibreOffice no
  repositório C). O XLSX tem os valores corretos. **Quem usar o CSV de C para análises de A\* terá médias
  erradas** (ex.: `10_scores/01-scores-medios-por-ano.csv` do R foi calculado com o CSV corrompido).
- T* e A* recalculados sem palavras-chave (a coluna não está no arquivo publicado): divergem em 38 e 26
  linhas, **sempre** com o publicado maior — consistente com a contribuição das palavras-chave.

Conclusão: as fases 4–5 (escore e estratos) do artigo estão confirmadas nos dados reais publicados. As fases
2–3 (16.845 → 11.547 → 2.068) **não puderam ser verificadas** aqui: exigem as 8 exportações originais.

### Achado 3 — duplicatas no corpus de 2.068
- **27 pares** de DOIs que diferem só na caixa (ex.: `10.1029/2019WR027038` × `10.1029/2019wr027038`), 54 linhas,
  distribuídas em Núcleo B (14), Periférico (34) e Descarte (6). A Lens grava DOIs em minúsculas e a Scopus
  preserva a caixa; o procedimento original compara texto bruto.
- 37 títulos repetidos após remover pontuação (candidatos a revisão humana).
Ação: `normalizar_doi` entra na `corrigida` como **corrigida-2** (versão anterior preservada como
`Config.corrigida_v1()`); pares duvidosos ficam em `diagnosticos/duplicatas_para_revisao.csv`, nunca fundidos
automaticamente. O modo `original` não muda.

### Achado 4 — segunda implementação da triagem em R *(desativada)*
`scripts/pipeline.R` usava outros termos, exigia "tema 1 E tema 2", outro T* e outro A*, e normalizava R* por
intervalo fixo 1992–2026. Era oferecido na interface como "motor". Agora `run_pipeline.php` recusa `engine=r`.

### Achado 5 — "alvos" editáveis na interface *(removidos)*
A página antiga tinha "Reconciliação metodológica (alvos)" com 16.845/12.612/11.547/2.068/13/494/1.508/53
editáveis e mostrava os deltas — desenho que incentiva ajustar parâmetros até coincidir. Viraram referências
somente leitura (teste `test_interface_nao_tem_alvos_editaveis`). O valor "após DOI = 12.612" (= 16.845 − 4.233)
é o declarado no relatório e, segundo o notebook, não corresponde à execução (o total de 5.298 sim).

### Achado 6 — parser BibTeX quebrado no dashboard anterior
`pipeline_legado.parse_bibtex` usava `r'(\\w+)\\s*=...'` (barra dupla em string raw): nenhum campo casava e
cada entrada `.bib` virava registro vazio. Substituído por `ingestao.ler_bibtex` (testado).

### Achado 7 — campos de ano sem efeito
A interface enviava `year_min`/`year_max`, ignorados pelo método (R* usa o intervalo observado). Os campos
foram desabilitados e rotulados como informativos.

### Achado 8 — divergências na migração do R (Fonte C)
- **"Áreas de conhecimento" eram os estratos**: o bloco "2) Áreas" contava a coluna `fascia`. Agora `areas()` usa
  a área temática da base e `estratos()` é separado.
- **Autores separados por vírgula**: parte nomes "Sobrenome, N.". No corpus publicado os nomes vêm "Nome Sobrenome,
  Nome Sobrenome", então a vírgula é o separador correto *ali*; o novo código usa `;` quando existe. Resultado
  conferido: arestas de coautoria **19.628** e **1.582** com peso ≥ 2 (iguais ao R); autores únicos 6.758 × 6.759
  (diferença: ponto final removido de um nome).
- **Anos sem publicação**: `replace_na(value)` sem valor deixava `NA`; agora 0. Contagens por ano iguais ao R.
- **Clusters temáticos**: componentes conexos → Louvain com semente fixa (componentes continuam exportados).
- **Proveniência**: `source_database` do corpus publicado foi reconstruída depois da triagem (no original
  `source_db` fica vazia). Nenhuma obra do corpus veio da SciELO; IEEE aparece em 160 obras, todas também
  presentes em Lens/Scopus — coerente com títulos IEEE perdidos na leitura original.

### Achado 9 — o notebook afirma reprodução, mas não guarda evidência
A síntese do notebook diz que "o procedimento original reproduz exatamente" 16.845 → … → 13/494/1.508/53, mas o
arquivo não tem saídas gravadas. A afirmação pode ser verdadeira, mas não é verificável pelo repositório.
`tests/test_dados_reais.py` transforma essa conferência em teste executável com as exportações originais.

### Achado 10 — protocolo de busca × dados coletados
As strings da Fonte A preveem 2000–2025, artigos e revisões e um bloco costeiro; o corpus tem anos 1992–2026 e
inclui "scopus-sem-filtro" e "scopus-com-filtro" da mesma busca (sobreposição de 1.040 obras). As strings
efetivamente usadas e as datas de exportação não estão registradas (o `log_buscas_template.csv` está vazio).

### Achado 11 — 1 registro de diferença na deduplicação com as exportações reais *(corrigido)*
**Evidência (execução real da autora, 10/11/2026, modo `original`, as 8 exportações de jan/2026):**
16.845 registros ✓, 2.068 no corpus ✓, estratos 13/494/1.508/53 ✓, T\* 514/1.554/0 ✓, A\* 1.334/726/8 ✓,
escore médio 43,23 / mediana 40,72 / desvio 9,29 ✓ — mas **11.546 únicos** contra 11.547 declarados.

**Causa:** o script original atribui os campos a um DataFrame vazio; numa exportação **sem a coluna** de
título (IEEE, 612 registros) o título fica `NaN`, enquanto títulos vazios em bases **com** a coluna viram
`'Unknown'`. São dois grupos distintos na deduplicação por título, cada um com 1 sobrevivente. O pacote
tratava ambos como `'Unknown'` (um grupo só) e perdia 1 registro. O teste de equivalência sintético não pegava
o caso porque os dados sintéticos só tinham títulos ausentes por falta de coluna.

**Correção:** a chave de deduplicação distingue "sem coluna de título" de "título vazio" (o texto exibido
continua `'Unknown'`). Referência da correção: o **comportamento dos scripts originais**, não o número do
artigo — `tests/test_equivalencia_titulos_ausentes.py` mostra pacote = scripts com os dois tipos de título
ausente (antes: 416 × 417). O teste de equivalência original e o retrato de regressão continuam passando sem
alteração. Esperado com os dados reais após a correção: 11.547 — **confirmado** na execução de 09/12/2026 (§8).

Com isso a diferença total de remoções fica 4.375 (etapa DOI: 3.836 duplicatas + 539 sem DOI) + 923 (título)
= 5.298, igual ao declarado; a divisão 4.233/1.065 do relatório continua não correspondendo à execução.

### Achado 12 — o texto metodológico da V3 (Perplexity) não descreve o que foi calculado
Documento "Análise Cientométrica V3", seção "V3 - Resultado filtragem por LLM (PERPLEXITY)" (origem das regras: propostas com apoio do Perplexity AI; execução determinística, sem LLM). Os números
desse documento são reproduzidos pelo código (achado 11), mas o texto descreve regras diferentes:

| Texto da V3 | Regra efetivamente executada |
|---|---|
| T\* = 1,0 se título **ou** resumo contém ambos os temas | apenas o título |
| I ∈ {0; 0,5; 1}; M, O, C podem valer 0 | I ∈ {0; 1}; M, O, C ∈ {0,5; 1} (A\* só assume 0,625/0,75/0,875/1) |
| filtro: "flood" + "previsão/forecasting" + IA; exclui insurance/mythology/psychology | listas de 18/20/20/20 termos e 15 de exclusão (inclui `dam`, `dike`, `levee`) |
| dedup: 4.233 por DOI, 1.065 por título | 4.375 na etapa DOI (inclui 539 sem DOI), 923 por título |
| WoS consultada (tabela V3: 1.784 + 4.123) | WoS **não** entrou nos 16.845 (falha de leitura `xlrd`, registrada no próprio documento) |

Para a dissertação, a descrição do método deve seguir METHODOLOGY.md §2 (o que o código faz), não o texto da V3.

### Achado 13 — SciELO: a perda vem da falta de DOI, não de cabeçalhos em português
O texto de limitações do diagnóstico (e, a partir dele, o rascunho do artigo) dizia que os arquivos da SciELO
não eram lidos no modo original por terem cabeçalhos em português ('Título', 'Resumo', 'Ano'). O manifesto
da execução real de 09/12/2026 mostra que as duas exportações (`SciELO.csv`, 4 registros; `SciELO-port.csv`,
1 registro) têm cabeçalhos em **inglês**: `ID, Title, Author(s), Source, Journal, Language(s),
Publication year, Fulltext URL`. Com `MAPEAMENTO_ORIGINAL["scielo"]`:

- `title` = `Title` → **lido**;
- `year` = `Year` → ausente (a coluna é `Publication year`);
- `abstract`, `keywords`, `citations`, `doi` → ausentes (não existem na exportação).

Sem DOI, os 5 registros entram nos **539 sem DOI** descartados na etapa de DOI. A conclusão (nenhuma obra da
SciELO no corpus de 2.068) não muda; muda a causa. Conferido no código com uma linha sintética com esses
cabeçalhos (título lido, ano ausente, DOI vazio). No modo `corrigida` o ano é lido e os registros são mantidos,
mas a triagem só dispõe do título. **Correção:** o texto de `diagnostico.LIMITACOES["scielo"]` foi reescrito
(só texto; nenhuma contagem muda).

### Achado 14 — interpretação de análises bibliométricas com as exportações reais
Observado nos gráficos da execução de 09/12/2026 (modo `original`); nenhum número da triagem muda:

- **Sobreposição entre bases** (`sobreposicao_bases_*`) é calculada sobre os registros **brutos**, antes da
  deduplicação e da triagem, com chave DOI normalizado → título estrito. Não descreve o corpus. Ex.: IEEE
  aparece com 609 obras e interseções de 208 (Lens EN), 294 (Scopus com filtro) e 304 (Scopus sem filtro).
  Desde dez/2026 há também `sobreposicao_bases_combinacoes` (combinações **exatas** de bases, cada obra em uma
  só combinação, com % sobre as obras distintas), `sobreposicao_bases_por_base` (total, exclusivas e
  compartilhadas por base) e o gráfico UpSet `18-sobreposicao-combinacoes.png`. Pizza não é usada: como uma
  obra pode estar em várias bases, as fatias por base somariam mais de 100%.
- **Áreas**: os rótulos vêm de `Fields of Study` da Lens, atribuídos automaticamente ("Flood myth" em 1.016
  obras, "Archaeology", "Psychology"); não devem ser lidos como classificação temática.
- **Co-citação/acoplamento**: a exportação real da Lens tem a coluna `References`, mas com IDs da Lens, então
  os nós da rede são IDs (não títulos). O texto de limitações da Lens dizia que a coluna não vinha; corrigido.
- **Evolução das tecnologias**: antes de ~2015 há poucos documentos por ano, e os percentuais anuais oscilam
  entre 0 e 100%; leitura apenas a partir de anos com volume suficiente.

### Achado 15 — agrupamentos de palavras-chave dependem da ordem das arestas empatadas
**Evidência (14/11/2026, mesmos 2.068 documentos, mesmo código de bibliometria):** as arestas e frequências de
coocorrência da execução `052b2a400fc1` e de uma execução nova são **idênticas como conjuntos** (7.864 arestas,
4.795 termos), mas em **ordem diferente**; o Louvain com semente 123 deu 8 agrupamentos de tamanhos
175/172/98/77/70/10/10/2 sobre um arquivo e 214/126/116/91/42/10/10/5 sobre o outro. Na mesma máquina o resultado é
estável (testado com 5 valores de `PYTHONHASHSEED`).

**Causa provável (inferida):** a ordenação das arestas por peso (`sort_values`, não estável) deixa empates em ordem
dependente da implementação/plataforma, e o Louvain é sensível à ordem de inserção dos nós. Não afeta a triagem.

**Situação:** não corrigido, porque uma ordem determinística mudaria os agrupamentos já relatados — decisão da autora.
Até lá, citar o mapa temático com o identificador da execução.

### Achado 16 — ordem de termos empatados nos agrupamentos depende de `PYTHONHASHSEED`
**Evidência (10/12/2026, `scripts/avaliacao_experimental.py --so reprodutibilidade`, dados sintéticos):** duas
execuções do mesmo projeto em processos limpos, com `PYTHONHASHSEED` 0 e 4242, dão contagens, estratos, hash do
corpus, ranking e os 45 CSV/JSON de triagem idênticos byte a byte. Mudam `coocorrencia_clusters.csv`,
`coocorrencia_componentes.csv`, `coocorrencia_mapa_tematico.csv` e a tabela do mapa temático do capítulo — mas
com **a mesma partição e os mesmos números** (centralidade, densidade, quadrante). Muda só a ordem dos termos
com a mesma frequência dentro de um agrupamento e, com ela, o rótulo ("3 termos mais frequentes").

**Causa:** `bibliometria._comunidades` monta o dicionário termo → agrupamento iterando um `set` de strings, cuja
ordem depende de `PYTHONHASHSEED`; a ordenação seguinte (`sort_values` por agrupamento e frequência) preserva
essa ordem nos empates. É um mecanismo diferente do achado 15 (que muda a partição pela ordem das arestas) e
corrige a afirmação de que "na mesma máquina o resultado é estável" para os rótulos.

**Situação:** não corrigido. Desempate determinístico (por termo) não muda partição nem números, mas muda o
texto dos rótulos já relatados — decisão da autora. Até lá: citar o mapa com o ID da execução e, se for comparar
execuções, comparar a partição (o script faz isso), não o arquivo.

### Achado 17 — limites da deduplicação medidos em conjunto controlado
**Evidência (10/12/2026, `docs/avaliacao/RESULTADOS.md` §1):** 290 registros anotados (195 obras) nos formatos
de Lens, Scopus, IEEE e SciELO, com casos difíceis conhecidos (`tests/conjunto_controlado.py`). Pares de
registros: original P = 0,21, R = 0,65, F1 = 0,32, 20 de 195 obras perdidas; corrigida P = 0,95, R = 0,88,
F1 = 0,91, nenhuma obra perdida. No original, as fusões indevidas vêm do título IEEE não lido (todos os registros
IEEE caem no mesmo grupo de título ausente — comportamento do script original, achado 11), e as perdas, do
descarte de registros sem DOI (achado 13). Esses dois pontos já eram conhecidos; o conjunto os quantifica.

**Limites que valem também para o modo corrigido** (não são falhas de implementação; são regras do método):
- títulos idênticos com DOIs **diferentes** são fundidos (ex.: "Editorial", "Introduction"): a etapa de título
  não considera conflito de DOI (5 de 5 pares fundidos indevidamente);
- a chave de título só ignora caixa: acentos (0 de 5) e pontuação (ponto final, ":" → " -") não são
  normalizados; variações só de caixa são fundidas;
- preprint com título alterado não é reconhecido (0 de 4); com o mesmo título, é fundido à versão publicada;
- a lista de pares para revisão (`correspondencias_duvidosas`) encontrou 12 dos 13 pares que restaram no modo
  corrigido (revocação 0,92; precisão 0,35) — confirma que a revisão humana fecha a maior parte da lacuna;
- essa lista ignora blocos com mais de 3.000 títulos com a mesma primeira palavra significativa: com 50.000
  registros sintéticos, 10.329 ficaram fora. Com as exportações reais, conferir "maior bloco" em
  `--so desempenho_real` antes de afirmar que a revisão foi completa.

**Situação:** registrado. Mudar a chave de título ou exigir DOI compatível altera números → nova versão do método
(`versao.py`, METHODOLOGY §3), decisão da autora. Os números globais dependem da composição do conjunto
controlado; os resultados **por categoria** são a evidência robusta.

## 4. O que foi e o que não foi verificado

| Verificação | Situação |
|---|---|
| Pacote × scripts originais, dados sintéticos | ✓ (teste preservado) |
| Dashboard original × pacote original | ✓ (corrigido e testado) |
| Fórmulas C*, R*, escore, estratos no corpus real publicado | ✓ 2.068/2.068 |
| 16.845 → 11.547 → 2.068 com as exportações originais | ✓ **executado pela autora** (09/12/2026, app 0.3.0, após a correção do achado 11): 16.845 → 12.470 → 11.547 → 2.694 → 2.068 e 13/494/1.508/53, todos iguais (§8) |
| Modo corrigido × original com as exportações reais: IEEE/SciELO, 13 do Núcleo A, 22 refs. de Dias et al. | ✓ **executado pela autora** (09/12/2026, §8.1) |
| Divisão 4.233/1.065 | declarado inconsistente pelo notebook; não reverificado |
| Decisões da sessão Perplexity | **pendente** (inacessível) |
| Bibliometria × saídas originais do R (12 grupos de resultados) | ✓ idênticos com a réplica `compat_r`; diferenças do padrão explicadas (§7) |
| Segurança da interface/API (§5) | ✓ 10 achados corrigidos, 38 testes |
| Persistência (§6) | ✓ 3 achados corrigidos, 12 testes |
| Docker | ✓ build, inicialização, testes dentro do contêiner, fim a fim |
| Avaliação experimental (deduplicação P/R/F1, reprodutibilidade, mutações, Monte Carlo, desempenho, consistência) | ✓ com dados controlados/sintéticos (`docs/avaliacao/`); sensibilidade e tempo com as exportações reais: **pendente** (comandos em `docs/avaliacao/README.md`) |
| Estudo com usuários (SUS) | **pendente** — instrumento em `docs/avaliacao/SUS.md` |

## 5. Revisão de segurança (rodada 2, 10/11/2026)

Todos reproduzidos antes da correção; testes em `tests/test_seguranca.py`.

| # | Achado | Evidência | Correção |
|---|---|---|---|
| S1 | `php -S` servia **tudo** do diretório: `projetos/` (exportações licenciadas importadas), `.git`, código | `GET /projetos/<p>/arquivos/<arquivo>.csv` → 200 com o arquivo | `router.php` serve só os 5 pontos de entrada (+ JS empacotado); `.htaccess` para Apache; Docker usa o roteador e `/dados` fora de `/app` |
| S2 | Traversal no identificador do projeto | `{"projeto": "../projetos/sec"}` abria o projeto | regex `^[a-z0-9][a-z0-9-]{0,80}$` + confinamento na raiz; IDs de execução/arquivo validados |
| S3 | API sem CSRF nem verificação de origem | POST `text/plain` com `Origin: evil.example` criava projeto | token CSRF por sessão (cookie HttpOnly, SameSite=Strict), Origin/Referer, só POST |
| S4 | Sem controle de acesso | qualquer host da rede usava a API | sem credenciais, só loopback; HTTP Basic com `CIENTOMETRIA_USUARIO`/`CIENTOMETRIA_SENHA_HASH` (bcrypt/argon via `password_hash`) |
| S5 | **XSS armazenado**: títulos/DOIs de exportações inseridos como HTML na triagem rápida | título `<img src=x onerror=…>` executou JavaScript no commit `b1414c0` (Playwright) | escape em todas as interpolações; CSP `script-src 'nonce-…'` sem handlers inline; `index.php` com delegação de eventos |
| S6 | Uploads e payload da triagem rápida gravados em `tmp_uploads/` dentro do webroot | caminho em `run_pipeline.php` | diretório temporário fora do webroot (0700), removido ao fim |
| S7 | Upload sem validação de conteúdo | binário com extensão `.csv` aceito | extensão, tamanho (`CIENTOMETRIA_MAX_MB_ARQUIVO`), quantidade, bytes nulos, ZIP/OLE válidos, limite de descompactação (zip bomb), sem links simbólicos; importação confinada ao diretório de upload; arquivos importados somente leitura |
| S8 | Chart.js de CDN sem versão nem SRI | `<script src="https://cdn.jsdelivr.net/npm/chart.js">` | empacotado em `vendor/` (4.4.1, MIT) com SRI sha384 |
| S9 | Custo ilimitado: `n_sensibilidade` arbitrário | 10⁹ sorteios aceitos | limite 20.000 |
| S10 | Mensagens de erro com caminhos absolutos | erro do Python devolvido ao navegador | caminhos substituídos por `<…>` |

Verificações automáticas: `bandit` (0 achados em 3.033 linhas), `pip-audit` (2 vulnerabilidades em
dependências de desenvolvimento — pytest 8.4.2 e requests 2.32.5 — atualizadas; árvore completa sem
vulnerabilidades conhecidas), `ruff`.

Rodada 3 (mesmo dia): mais 6 achados — DNS rebinding, proxy reverso local, triagem rápida sem validação,
metadados sem validação, injeção de fórmulas nos relatórios e negação de serviço — e a validação em caixa-preta
de 3 versões e do Docker. Detalhes, evidências e riscos residuais em `docs/SEGURANCA.md`.

## 6. Persistência (rodada 2)

| # | Achado | Evidência | Correção |
|---|---|---|---|
| P1 | Importações simultâneas **corrompiam** `arquivos.json` (temporário de nome fixo compartilhado) | 16 processos, commit `b1414c0`: `JSONDecodeError` e falha da importação | trava `fcntl` por projeto; temporário único + `fsync` + `rename`; 80/80 importações registradas |
| P2 | Execução que falhava deixava pasta parcial (sem manifesto) | código | montagem em `.em_andamento_<id>`, renomeação atômica; falhas em `.falhas/<id>/erro.txt` + evento |
| P3 | Nada impedia executar sobre arquivo de entrada alterado | código | SHA-256 reconferido antes de cada execução; cópia somente leitura; manifesto com SHA-256 de cada saída; `verificar_execucao`, `recuperar`, `reconstruir_registro` |

Limite: o processo roda como root em ambientes sem Docker; `chmod 0444` não impede root de alterar
arquivos — a detecção por SHA-256 continua valendo.

## 7. Comparação com os resultados originais do R (rodada 2)

`tests/test_comparacao_r.py` (com `CIENTOMETRIA_CORPUS_PUBLICADO` = CSV lido pelo R e
`CIENTOMETRIA_RESULTADOS_R`). A réplica `cientometria/compat_r.py` reproduz **exatamente**: bases (5),
"áreas" (= estratos), periódicos (724), países (727 nomes, 2.363 afiliações), autores (6.759),
coautoria (19.628 arestas; 1.582 com peso ≥ 2), palavras-chave (31) e coocorrência (203 arestas),
clusters (1 componente), séries de artigos/citações/média por ano (35 anos), scores médios por ano
(140 valores), tecnologias por ano (175 valores) e sobreposição entre bases (matriz e nº de bases).
Para isso foi preciso reproduzir a transliteração ICU `Latin-ASCII` (aspas curvas, travessões,
largura total, "ı" turco; cirílico preservado) e o `str_to_title` do ICU ("Seq2Seq" → "Seq2seq").

Diferenças das funções padrão (`bibliometria.py`), todas intencionais e testadas:

| Análise | R | Padrão | Motivo |
|---|---|---|---|
| Países | conta afiliações (China 364; 727 nomes) | conta documentos por país, nomes unificados (China 145; 333 nomes) | evitar que um artigo com várias afiliações do mesmo país pese mais; "USA" = "United States" |
| Áreas | contagem de `fascia` | área temática da base | rótulo do R estava errado |
| Anos sem publicação | NA | 0 | série contínua |
| Scores por ano | A\* médio até **438** (CSV corrompido) | A\* ≤ 1 (com A\* corrigido) | Achado 2 |
| Tecnologias | menções repetidas no mesmo registro contam | únicas por registro | diferença < 1% (totais iguais neste corpus) |
| Autores únicos | 6.759 | 6.758 | ponto final removido de um nome |

**Não comparáveis:** co-citação e acoplamento (o corpus publicado não tem referências citadas e o R não os
calculou); áreas temáticas (sem coluna de área). Exigem exportações com `References`/`CR`.

## 8. Reexecução com as exportações reais (09/12/2026)

Executada pela autora na interface (projeto local, Linux/Fedora, Python 3.12.16, dependências fixadas em
`requirements.txt`: pandas 2.3.3, numpy 2.4.6, rapidfuzz 3.14.6, networkx 3.4.2, matplotlib 3.9.2), app
**0.3.0**. Os dados licenciados não estão no repositório; os SHA-256 abaixo identificam as entradas.

| Arquivo | Base | Registros | SHA-256 |
|---|---|---:|---|
| `lens-export.csv` | Lens (EN) | 10.840 | `07eb7c3644336a048ff8b2ed4f1476dd4ddf85d5c0cfe2b210ae20b9ec41fa50` |
| `lens-export-port.csv` | Lens (PT) | 268 | `9f7edd83e9960d9a798030e24a7c50fe9df836b7d3113aa41e7260701f5a00fc` |
| `scopus-sem-filtro.csv` | Scopus (Sem Filtro) | 2.670 | `6439e06537f849a6912eca4414cfe66b61a94899109fbee442cf26a7a52b486a` |
| `scopus-com-filtro.csv` | Scopus (Com Filtro) | 2.449 | `0d485e745d0bc3a66396609f931807206e91a4ba7e4ce18d5b7cafaee8b761e7` |
| `scopus-port.csv` | Scopus (PT) | 1 | `9a282ae53b73ebb4bee59897f4b98db23f9c1b8b3a6171d6ad133ffee1d66acf` |
| `ieee-export.csv` | IEEE Xplore | 612 | `15d3d14474d597167cdf0be328c08422f19a2d687a10c150dfe75f1e02f2b330` |
| `SciELO.csv` | SciELO (EN) | 4 | `2d6c79d3a705744f5abf6760ddc685fdc29cafd4ae5fef1a85ce23a3f2469027` |
| `SciELO-port.csv` | SciELO (PT) | 1 | `f2468eed4052e7951cead8fd6fb97f8189d1a3ed74e063bd87c9dccdd43b0c89` |

Impressão digital da entrada: `35311edee46d6ae5902931342f42b5839c9bded43e9d92708165b1aa21fb86fe`.

| Execução | Modo / versão | Únicos | Candidatos | Excluídos | Corpus | A / B / P / D |
|---|---|---:|---:|---:|---:|---|
| `24a8e1d9f46d` | original / `original-2026.01` | 11.547 | 2.694 | 626 | 2.068 | 13 / 494 / 1.508 / 53 |
| `208d5d8cc8c7` | original / `original-2026.01` (10.000 sorteios) | 11.547 | 2.694 | 626 | 2.068 | 13 / 494 / 1.508 / 53 |
| (comparação de modos) | variante / `variante-1` | 11.547 | — | — | 2.566 | 1 / 283 / 2.054 / 228 |
| `e3a4a79296b5` | corrigida / `corrigida-2` | 12.084 | 3.147 | 152 | 2.995 | 1 / 261 / 2.363 / 370 |

Detalhe do modo original (`24a8e1d9f46d`): 539 sem DOI, 3.836 duplicatas por DOI, 12.470 após DOI, 923
removidos por título, 616 títulos ausentes antes da deduplicação, 2.493 no núcleo obrigatório, 498 excluídos
só por trecho de texto (`dam` ⊂ `damage`), `hash_corpus` =
`0bea8b65b88c6a7caa3402a02f4a3b7b1c4949aaeb8c18290df2199b54f490f2`. Modo corrigido: nenhum registro sem DOI
descartado, 4.171 duplicatas por DOI (inclui DOIs que diferem só na caixa), 12.674 após DOI.

**Conclusões.** (1) O fluxo do artigo é reproduzido exatamente com o código atual, e a diferença de 1 registro
do achado 11 está resolvida. (2) A variante confirma o corpus de 2.566 citado na dissertação. (3) No modo
corrigido o corpus cresce 45% e o Núcleo A cai para 1 artigo (Mosavi et al. 2018, excluído no original por
`dam`), o que reforça que o rótulo depende do corpus. (4) Sensibilidade com 2.000 sorteios (seed 42, k = 13):
±15% → mínimo 11, média 12,18, Núcleo A entre 9 e 41; Dirichlet → média 9,0; pesos iguais → Núcleo A com 308
artigos. A rodada com 10.000 sorteios (`208d5d8cc8c7`) é a que deve ser citada como "10.000 simulações".

**Rodada com 10.000 sorteios (seed 42, k = 13, modo original)**, conferida pela autora na interface ("Robustez e
modos", 10/12/2026) — são os números citados no artigo:

| cenário | ranking (média / mín.) | todos os 13 retidos | ≥ 11 retidos | corte ≥ 70 (média) | Núcleo A (mín.–máx.) |
|---|---:|---:|---:|---:|---:|
| uniforme ±15% | 12,175 / 11 | 24,8% | 100% | 11,602 | 7–45 |
| Dirichlet | 9,085 / 0 | 0,4% | 35,6% | 11,678 | 3–1.996 |

Pesos iguais: 11 retidos no ranking, 13 pelo corte, Núcleo A com 308 artigos. Diferenças em relação à rodada
de 2.000 sorteios (12,18; 9–41; 9,0; 3–1.997) vêm só do número de sorteios.

### 8.1 Antes × depois das correções (09/12/2026)

Rodado pela autora com `scripts/comparar_modos_artigo.py` sobre as mesmas 8 exportações (SHA-256 acima) e
`exemplos/referencias_dias2025.csv`, na `main` de 09/12/2026 (app 0.3.1; a triagem é a mesma da 0.3.0). O fluxo dos três modos e a sensibilidade do modo original
(10.000 sorteios, seed 42) repetiram exatamente os números da tabela acima e da execução `208d5d8cc8c7`.

| | original | corrigida |
|---|---:|---:|
| Corpus | 2.068 | 2.995 |
| Obras do corpus com registro no IEEE Xplore | 160 | 281 |
| Obras exclusivas do IEEE Xplore | 0 | 75 |
| Obras da SciELO | 0 | 0 |
| Obras sem DOI | 0 | 191 |
| Referências de Dias et al. localizadas nos brutos (limiar 90) | 10 | 11 |
| … que passam no filtro / chegam ao corpus | 8 / 5 | 9 / 9 |
| … entre as 100 primeiras do ranking | 2 (posições 15 e 72) | 2 (posições 1 e 24) |

(Na variante, 209 obras do corpus têm registro no IEEE, 1 exclusiva.)

**Os 13 do Núcleo A original no ranking corrigido:** 12 ficam entre as posições 5 e 21. O 10º original
(`10.3390/rs12020266`, Sentinel-1, 303 citações) cai para a posição **403** (escore 71,09 → 48,81). O registro
é o mesmo nas duas execuções (Lens EN, mesmas 303 citações, mesmo resumo; conferido nos `corpus.csv` de
`24a8e1d9f46d` e `e3a4a79296b5`); muda o C\* da normalização mínimo–máximo: o máximo de citações do corpus
passa de 555 para 1.008 com a entrada da revisão de Mosavi et al., e o C\* desse artigo cai de 0,546 para
0,301. Um único registro novo reordena o ranking: o escore é relativo ao corpus (METHODOLOGY.md).

**Topo da corrigida:** 1º Mosavi et al. 2018 (100,00). Em 11º está o *preprint* da mesma revisão
(`10.20944/preprints201810.0098.v2`, "…Machine Learning, Literature Review"), com DOI e título diferentes:
duplicata não reconhecida pela deduplicação por DOI/título. Em 3º, "Natural Disaster Hotspots" (Banco Mundial,
2005, `10.1596/0-8213-5930-4`), cuja pertinência ao tema não foi conferida. Ambos ilustram limites da triagem e
da deduplicação lexicais; nenhum foi tratado.

**Referências de Dias et al.:** a leitura dos títulos do IEEE localizou só 1 referência a mais (ref. 13);
as outras 11 não constam das exportações, o que aponta para a estratégia de busca, e não para a leitura dos
arquivos. Entram no corpus corrigido 4 referências: 3, 18 e 19 (removidas no original pelo termo `dam`; a 3 é
Mosavi et al., que vai ao 1º lugar) e 13. Fora a 3, todas no Periférico; a ref. 14 cai da posição 72 para 344.

**SciELO:** nenhum dos 5 registros chega ao corpus nem no modo corrigido, que os mantém (não há DOI) e lê o
ano. Causa provável, não verificada registro a registro: a exportação não traz resumo nem palavras-chave, e só
o título raramente reúne os três grupos de termos do núcleo obrigatório.

**Sensibilidade no modo corrigido:** com k = 1 (Núcleo A de um artigo) o teste é trivial: ±15% → o artigo
fica em 1º em 100% dos sorteios; Dirichlet → 98,7%, Núcleo A de 1 a 2.803; pesos iguais → Núcleo A com 5.
Não informa sobre a estabilidade do ranking; a estabilidade deve ser relatada com o modo original.

Pendente: conferir a pertinência de "Natural Disaster Hotspots"; decidir se o *preprint* duplicado deve virar
regra de deduplicação (mudaria números: nova versão do método).

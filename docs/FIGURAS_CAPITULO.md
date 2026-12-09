# Figuras e tabelas no formato do capítulo

Saídas adicionais de cada execução, pensadas para uso direto no texto da dissertação. **Nenhuma delas altera a
triagem**: o modo `original` (`original-2026.01`) continua dando os mesmos números, estratos e hash do corpus
(`tests/test_figuras_capitulo.py`, `tests/test_equivalencia_original.py`, `tests/test_equivalencia_titulos_ausentes.py`).
A versão do método não mudou.

## Onde ficam

`execucoes/<pasta>/relatorios/figuras_capitulo/` (também listadas na interface, seção 5, e incluídas no PDF):

| Arquivo | Conteúdo |
|---|---|
| `categorias_tecnologicas.png` / `.csv` | Evolução de Deep Learning, ML clássico e Ensemble a partir de 2018: (a) frequência anual; (b) participação no total de menções de tecnologia do ano (todas as categorias). O ano mais recente é **excluído** por ser parcial; o aviso aparece no rodapé e na coluna `aviso` |
| `mapa_tematico.png` / `.csv` | Agrupamentos de palavras-chave (Louvain) no plano centralidade × densidade (Callon); área proporcional à frequência; linhas tracejadas nas medianas; cor **e** forma por quadrante; números dos agrupamentos; tabela com rótulo, nº de termos, frequência e quadrante |

As mesmas tabelas entram em `relatorios/resultados.xlsx` e `relatorios/csv/` como `bib_cap_categorias_tecnologicas`
e `bib_cap_mapa_tematico`.

Padrão gráfico: rótulos em português, PNG 300 dpi, rodapé "Fonte: Elaborado pelos autores com <nome> <versão>, execução <id>." (nome e versão vêm de
`APP_NOME` e `APP_VERSAO` em `cientometria/versao.py`; trocar o nome lá muda as figuras geradas depois, a interface e o PDF). Paleta validada com o
verificador de paletas (separação para daltonismo e visão normal); como dois tons têm contraste < 3:1 com o fundo, a
identidade nunca depende só da cor (rótulos diretos, formas de marcador e a tabela).

## Novas tabelas bibliométricas

| Tabela | Conteúdo |
|---|---|
| `bibliometria/tecnologias_reconciliacao.csv` | Para cada tecnologia do dicionário (`bibliometria.TECNOLOGIAS`): documentos com o termo **só no título**, em **título+resumo** e em **título+resumo+palavras-chave** (= contagem do dashboard), e o acréscimo devido às palavras-chave. Se o corpus tiver a coluna `technologies` (corpus publicado), inclui a contagem dela. Explica diferenças entre contagens feitas com campos ou listas diferentes |
| `bibliometria/coocorrencia_normalizacao.csv` | Termos distintos, termos na rede, arestas e nº de agrupamentos **sem** e **com** normalização de variantes, sempre calculados (independem da opção abaixo) |

## Opção "normalização de palavras-chave" (desligada por padrão)

Interface (seção 3, "normalizar variantes de palavras-chave"), API (`params.normalizar_palavras_chave: true`) ou
CLI (`python -m cientometria executar <projeto> --normalizar-palavras-chave`).

`bibliometria.normalizar_termo` funde: hífen/espaço/sublinhado; sigla entre parênteses; plural simples (com
exceções como *series*, *analysis*); formas por extenso → sigla (`long short term memory` → `lstm`,
`convolutional neural network` → `cnn`, `artificial neural network` → `ann`, …) e siglas curtas ambíguas →
extenso (`ml` → `machine learning`). A lista é pequena e explícita (`bibliometria.SIGLAS`).

Afeta **só** a coocorrência de palavras-chave (frequências, arestas, agrupamentos, mapa temático). Fica registrada em
`manifesto.json` → `opcoes_analise` (fora de `parametros`, portanto sem mudar a impressão digital da execução), em
`relatorios/parametros.json` → `opcoes_analise` e na seção 10 do relatório metodológico, com o nº de agrupamentos sem e
com normalização.

Efeito nos dados de jan/2026 (modo original, 2.068 documentos, campo `author_keywords`): termos distintos 4.795 → 4.360;
arestas 7.864 → 6.831; agrupamentos **8 → 5**. "machine learning" passa de 335 para 346 documentos (não 442: 96
documentos têm as duas grafias).

## Limitação conhecida (ver docs/AUDITORIA.md, achado 15)

A partição de Louvain depende da ordem das arestas com o mesmo peso. As mesmas 7.864 arestas, em ordem diferente,
deram 8 agrupamentos de tamanhos 175/172/98/… (execução `052b2a400fc1`, outra máquina) e 214/126/116/… (esta
verificação). Os números do mapa temático devem ser citados com o identificador da execução que os gerou.

"""Leitura guiada dos gráficos: o que cada gráfico mostra, fatos calculados com os números da execução
e perguntas para o estudante pensar estatisticamente sobre os dados.

Só DESCREVE resultados já prontos (contagens do manifesto, corpus.csv, tabelas de bibliometria); não
altera triagem, corpus, escores ou estratos, e não há julgamento automático de "bom" ou "ruim". Os fatos
são números; as perguntas são convites à verificação — nenhuma delas tem resposta embutida.
Calculado ao abrir a execução, a partir dos arquivos salvos, então vale também para execuções antigas.
"""
from __future__ import annotations

import re

import pandas as pd

# título, o que o gráfico mostra, perguntas (estáticas). Chave = nome do PNG sem número e sem extensão.
GUIA = {
    "fluxo": ("Fluxo da triagem",
              "Quantos registros sobram a cada etapa: exportações somadas, após a deduplicação por DOI, após a "
              "deduplicação por título (obras únicas), candidatos do filtro temático e corpus final.",
              ["Qual etapa remove mais registros? O que sai são duplicatas reais ou perdas (por exemplo, registros "
               "sem DOI)?",
               "Se a regra para registros sem DOI mudasse, quanto o corpus mudaria? Compare os modos na aba 4.",
               "A fração que chega ao corpus é plausível para o tema? Leia alguns registros que ficaram de fora."]),
    "estratos": ("Estratos do corpus",
                 "Quantos artigos do corpus caem em cada estrato (Núcleo A, Núcleo B, Periférico, Descarte), "
                 "definidos por cortes fixos no escore final.",
                 ["Os cortes são uma convenção do método. Quantos artigos mudariam de estrato com um corte alguns "
                  "pontos acima ou abaixo? (veja a sensibilidade aos pesos na aba 4)",
                  "Leia uma amostra do Periférico e do Descarte: algum deveria estar mais acima? Isso é um achado.",
                  "Contagem não é relevância: um estrato pequeno pode concentrar os trabalhos mais importantes."]),
    "escore": ("Distribuição do escore",
               "Histograma do escore final (0–100) dos artigos do corpus, com os cortes que separam os estratos "
               "(linhas tracejadas). O escore é reescalado min–max dentro do corpus.",
               ["Média e mediana estão próximas? Uma diferença grande indica assimetria (cauda longa).",
                "Há muitos artigos encostados nos cortes? Nesses casos o estrato depende de detalhes do método.",
                "Como o escore é relativo ao corpus (min–max), faz sentido comparar o escore de um artigo entre "
                "execuções com arquivos diferentes?"]),
    "producao-anual": ("Produção científica por ano",
                       "Número de documentos do corpus por ano de publicação (barras) e total de citações recebidas "
                       "pelos documentos de cada ano (linha).",
                       ["O crescimento é do tema ou da ciência em geral? O número de publicações cresce em quase "
                        "todas as áreas; compare com uma busca ampla de referência.",
                        "Por que documentos recentes têm menos citações? Pense no tempo de exposição antes de "
                        "concluir que são menos relevantes.",
                        "O último ano está completo? Uma busca feita no meio do ano subestima esse ano.",
                        "Anos com poucos documentos tornam a taxa de crescimento instável: olhe os valores "
                        "absolutos antes das porcentagens."]),
    "periodicos": ("Periódicos",
                   "Periódicos (ou fontes) com mais documentos no corpus.",
                   ["A produção se concentra em poucos periódicos (lei de Bradford) ou está espalhada?",
                    "O mesmo periódico pode aparecer com nomes diferentes entre as bases (abreviações, idioma)?",
                    "O que essa lista sugere sobre onde a comunidade publica e onde você procuraria primeiro?"]),
    "paises": ("Países",
               "Países das afiliações dos autores, por número de documentos.",
               ["Como um artigo com autores de vários países é contado aqui? Isso muda a leitura do ranking?",
                "O ranking acompanha o tamanho da produção científica geral de cada país? O que seria uma "
                "comparação justa (por exemplo, proporção em relação à produção total)?",
                "Quantos documentos não têm país identificado? A ausência é aleatória ou concentrada em uma base?"]),
    "autores": ("Autores",
                "Autores com mais documentos no corpus.",
                ["Nomes iguais podem ser pessoas diferentes e a mesma pessoa pode aparecer grafada de formas "
                 "diferentes. Isso afeta o topo da lista?",
                 "Muitos documentos de um autor indicam liderança no tema ou um grupo que publica muito?",
                 "A maioria dos autores aparece em um único documento? O que isso diz sobre a maturidade do tema?"]),
    "instituicoes": ("Instituições",
                     "Instituições das afiliações, por número de documentos.",
                     ["Variações de grafia (siglas, idioma, departamentos) separam a mesma instituição?",
                      "As instituições do topo coincidem com os autores do topo? Por quê?"]),
    "areas": ("Áreas",
              "Áreas temáticas atribuídas pelas bases, por número de documentos.",
              ["As áreas vêm da classificação da base (em geral do periódico), não do conteúdo do artigo. "
               "O que isso implica?",
               "Um documento pode ter várias áreas: a soma das barras passa do total de documentos?"]),
    "palavras-chave": ("Palavras-chave",
                       "Palavras-chave mais frequentes nos documentos do corpus.",
                       ["Plural, sigla e hífen podem separar o mesmo conceito. Compare com a normalização de "
                        "palavras-chave.",
                        "As palavras do topo são termos da própria busca? Se sim, elas medem o tema ou a estratégia "
                        "de busca?",
                        "Que termo relevante você esperava ver e não aparece? Por que poderia faltar?"]),
    "tecnologias": ("Tecnologias",
                    "Técnicas identificadas no título, resumo e palavras-chave dos documentos.",
                    ["Um artigo pode citar várias técnicas: citar não é usar como método principal.",
                     "Termos genéricos (como 'machine learning') competem com termos específicos (como 'LSTM'). "
                     "Isso infla alguma barra?"]),
    "rede-coautoria": ("Rede de coautoria",
                       "Autores (nós) ligados quando assinam documentos juntos; cores indicam comunidades "
                       "detectadas automaticamente. Mostra só os nós mais conectados.",
                       ["Os grupos de cor correspondem a equipes ou instituições reais?",
                        "Há autores que ligam grupos diferentes (pontes)? Que papel eles têm?",
                        "A figura mostra só parte da rede: o que pode ter ficado de fora?"]),
    "rede-palavras": ("Rede de coocorrência de palavras-chave",
                      "Palavras-chave (nós) ligadas quando aparecem no mesmo documento; espessura e cores indicam "
                      "força e agrupamentos.",
                      ["Coocorrência é associação, não causa nem método: duas palavras juntas não dizem como "
                       "se relacionam.",
                       "Os agrupamentos fazem sentido como subtemas? Dê um nome a cada um e confira nos títulos.",
                       "Os agrupamentos mudam com a normalização das palavras-chave?"]),
    "mapa-tematico": ("Mapa temático",
                      "Agrupamentos de palavras-chave posicionados por centralidade (ligação com o resto do campo) "
                      "e densidade (coesão interna), em quatro quadrantes: temas motores, de nicho, emergentes ou "
                      "em declínio, e básicos.",
                      ["Os quadrantes são relativos às medianas deste corpus, não categorias absolutas.",
                       "Um tema 'emergente ou em declínio' é qual dos dois? Confira na produção por ano.",
                       "Os agrupamentos dependem da execução (AUDITORIA, achado 15): o mapa se mantém se você "
                       "reexecutar com outra opção de palavras-chave?"]),
    "cocitacao": ("Co-citação",
                  "Referências (nós) ligadas quando são citadas juntas pelos documentos do corpus.",
                  ["Obras citadas juntas formam a base intelectual do tema. Você reconhece os clássicos?",
                   "A co-citação depende de as bases exportarem as referências: todas exportaram?"]),
    "tecnologias-ano": ("Evolução das tecnologias por ano",
                        "Participação (%) de cada categoria de técnica entre os documentos de cada ano.",
                        ["Em anos com poucos documentos, uma única publicação muda muito a porcentagem. Olhe "
                         "também os valores absolutos.",
                         "A troca de categoria dominante é mudança do campo ou da forma de nomear as técnicas?"]),
    "sobreposicao": ("Obras em comum entre bases (mapa de calor)",
                     "Quantas obras cada par de bases tem em comum (diagonal: obras de cada base).",
                     ["Bases com muita sobreposição são redundantes para este tema? E as que quase não se "
                      "sobrepõem trazem literatura diferente ou só registros com metadados ruins?",
                      "A identificação de obra em comum usa DOI e título: o que acontece com obras sem DOI?"]),
    "sobreposicao-combinacoes": ("Sobreposição entre bases (UpSet)",
                                 "Cada obra conta uma vez, na combinação exata de bases em que aparece; à esquerda, "
                                 "o total e as obras exclusivas de cada base.",
                                 ["Se você retirasse uma base, quantas obras perderia (as exclusivas dela)?",
                                  "Uma base com poucas obras exclusivas vale o custo de exportar e limpar?",
                                  "As exclusivas de uma base são relevantes (estão no Núcleo) ou ruído?"]),
    "categorias_tecnologicas": ("Categorias tecnológicas (formato do capítulo)",
                                "Figura do capítulo: evolução da participação de Deep Learning, ML clássico e "
                                "Ensemble ao longo dos anos, com a tabela correspondente em resultados.xlsx.",
                                ["A tendência se mantém se você olhar os números absolutos por ano?",
                                 "As categorias agrupam técnicas por convenção do capítulo: outro agrupamento "
                                 "contaria a mesma história?"]),
    "mapa_tematico": ("Mapa temático (formato do capítulo)",
                      "Figura do capítulo: centralidade × densidade dos agrupamentos de palavras-chave, com a "
                      "tabela correspondente em resultados.xlsx.",
                      ["Os quadrantes são relativos às medianas deste corpus.",
                       "Os agrupamentos dependem da execução (AUDITORIA, achado 15): confira antes de citar."]),
}
CAPITULO = {"categorias_tecnologicas", "mapa_tematico"}
_BARRAS = {"periodicos": ("periodicos", "periodico"), "paises": ("paises", "pais"),
           "autores": ("autores_frequencia", "autor"), "instituicoes": ("instituicoes", "instituicao"),
           "areas": ("areas", "area"), "palavras-chave": ("coocorrencia_frequencia", "termo"),
           "tecnologias": ("tecnologias_frequencia", "tecnologia")}
_REDES = {"rede-coautoria": ("coautoria_arestas", "autor_1", "autor_2"),
          "rede-palavras": ("coocorrencia_arestas", "termo_1", "termo_2"),
          "cocitacao": ("cocitacao_arestas", "ref_1", "ref_2")}


def _n(v) -> str:
    return f"{int(round(float(v))):,}".replace(",", ".")


def _p(parte, todo) -> str:
    return "—" if not todo else f"{100 * float(parte) / float(todo):.1f}%".replace(".", ",")


def _d(v, casas=1) -> str:
    return f"{float(v):.{casas}f}".replace(".", ",")


def chave(nome_arquivo: str) -> str:
    return re.sub(r"^\d+-", "", nome_arquivo.rsplit("/", 1)[-1].removesuffix(".png"))


def _fluxo(c: dict) -> list:
    if not c.get("registros"):
        return []
    f = [f"{_n(c['registros'])} registros nas exportações somadas."]
    sem = int(c.get("removidos_etapa_doi", 0)) - int(c.get("duplicatas_doi", 0))
    txt = f"Etapa DOI: saíram {_n(c['removidos_etapa_doi'])} ({_p(c['removidos_etapa_doi'], c['registros'])})"
    f.append(txt + (f", sendo {_n(c['duplicatas_doi'])} DOIs repetidos e {_n(sem)} registros sem DOI descartados "
                    "(não são duplicatas)." if sem > 0 else ", todos por DOI repetido."))
    f.append(f"Etapa título: saíram {_n(c['removidos_titulo'])}; restaram {_n(c['unicos'])} obras únicas.")
    if "corpus" in c:
        f.append(f"Corpus final: {_n(c['corpus'])} obras = {_p(c['corpus'], c['unicos'])} das únicas e "
                 f"{_p(c['corpus'], c['registros'])} dos registros iniciais.")
    return f


def _estratos(est: dict) -> list:
    tot = sum(est.values())
    if not tot:
        return []
    f = ["; ".join(f"{k}: {_n(v)} ({_p(v, tot)})" for k, v in est.items()) + "."]
    nucleo = est.get("Núcleo A", 0) + est.get("Núcleo B", 0)
    f.append(f"Núcleos A + B somam {_n(nucleo)} artigos, {_p(nucleo, tot)} do corpus.")
    return f


def _escore(corpus: pd.DataFrame, cortes: list) -> list:
    if corpus is None or "score_final_100" not in corpus or not len(corpus):
        return []
    s = pd.to_numeric(corpus["score_final_100"], errors="coerce").dropna()
    if not len(s):
        return []
    f = [f"Média {_d(s.mean())}, mediana {_d(s.median())}, desvio-padrão {_d(s.std(ddof=0))} "
         f"(n = {_n(len(s))})."]
    dif = s.mean() - s.median()
    if abs(dif) >= 2:
        f.append(f"A média está {_d(abs(dif))} pontos {'acima' if dif > 0 else 'abaixo'} da mediana: "
                 f"distribuição assimétrica, com cauda para {'valores altos' if dif > 0 else 'valores baixos'}.")
    if cortes:
        perto = int(sum(((s - c).abs() <= 2).sum() for c in cortes))
        f.append(f"{_n(perto)} artigos ({_p(perto, len(s))}) estão a até 2 pontos de algum corte "
                 f"({', '.join(_d(c, 0) for c in cortes)}).")
    return f


def _producao(df: pd.DataFrame) -> list:
    if df is None or not len(df) or "ano" not in df:
        return []
    d = df.dropna(subset=["ano"]).sort_values("ano")
    d = d[d["n_documentos"] > 0]
    if not len(d):
        return []
    tot = d["n_documentos"].sum()
    pico = d.loc[d["n_documentos"].idxmax()]
    ult = int(d["ano"].max())
    rec = d[d["ano"] > ult - 5]["n_documentos"].sum()
    f = [f"{_n(tot)} documentos entre {int(d['ano'].min())} e {ult}; pico em {int(pico['ano'])} "
         f"({_n(pico['n_documentos'])} documentos).",
         f"Os últimos 5 anos ({ult - 4}–{ult}) concentram {_p(rec, tot)} dos documentos."]
    if "citacoes_total" in d and d["citacoes_total"].sum() > 0:
        pc = d.loc[d["citacoes_total"].idxmax()]
        f.append(f"O ano cujos documentos mais acumulam citações é {int(pc['ano'])} "
                 f"({_n(pc['citacoes_total'])} citações).")
    return f


def _barras(df: pd.DataFrame, rot: str, n_corpus: int) -> list:
    if df is None or not len(df) or rot not in df or "n_documentos" not in df:
        return []
    d = df.sort_values("n_documentos", ascending=False)
    top = d.iloc[0]
    f = [f"{_n(len(d))} itens distintos. O primeiro, “{top[rot]}”, aparece em {_n(top['n_documentos'])} documentos"
         + (f" ({_p(top['n_documentos'], n_corpus)} do corpus)." if n_corpus else ".")]
    if len(d) >= 4:
        t3 = d.head(3)["n_documentos"].sum()
        f.append(f"Os 3 primeiros somam {_n(t3)} ocorrências, {_p(t3, d['n_documentos'].sum())} de todas as "
                 "ocorrências da lista.")
    um = int((d["n_documentos"] == 1).sum())
    if um:
        f.append(f"{_n(um)} itens ({_p(um, len(d))}) aparecem em um único documento (cauda longa).")
    return f


def _rede(df: pd.DataFrame, a: str, b: str) -> list:
    if df is None or not len(df) or a not in df or b not in df:
        return []
    nos = pd.concat([df[a], df[b]]).nunique()
    f = [f"{_n(nos)} nós e {_n(len(df))} ligações na tabela completa; densidade "
         f"{_d(2 * len(df) / (nos * (nos - 1)), 3) if nos > 1 else '—'} (proporção das ligações possíveis)."]
    if "peso" in df and len(df):
        m = df.loc[df["peso"].idxmax()]
        f.append(f"Ligação mais forte: “{m[a]}” — “{m[b]}” ({_n(m['peso'])} documentos em comum).")
    return f


def _mapa(df: pd.DataFrame) -> list:
    if df is None or not len(df) or "quadrante" not in df:
        return []
    f = [f"{_n(len(df))} agrupamentos."]
    for q, g in df.groupby("quadrante"):
        rot = " · ".join(str(x) for x in g.get("rotulo", g["cluster"]).head(3))
        f.append(f"{q}: {_n(len(g))} agrupamento(s) — {rot}{' …' if len(g) > 3 else ''}.")
    return f


def _tec_ano(pct: pd.DataFrame, n_ano: pd.DataFrame | None) -> list:
    if pct is None or not len(pct) or "ano" not in pct:
        return []
    cats = [c for c in pct.columns if c != "ano"]
    if not cats:
        return []
    d = pct.dropna(subset=["ano"]).sort_values("ano")
    ult = d.iloc[-1]
    lider = max(cats, key=lambda c: float(ult[c] or 0))
    f = [f"Em {int(ult['ano'])}, a categoria com maior participação é {lider} ({_d(ult[lider])}%)."]
    ini = d.iloc[0]
    lider0 = max(cats, key=lambda c: float(ini[c] or 0))
    if lider0 != lider:
        f.append(f"No primeiro ano ({int(ini['ano'])}) a maior era {lider0}: houve troca de liderança.")
    if n_ano is not None and len(n_ano) and "n_documentos" in n_ano:
        poucos = int((n_ano["n_documentos"].between(1, 4)).sum())
        if poucos:
            f.append(f"{_n(poucos)} anos têm menos de 5 documentos: as porcentagens desses anos são instáveis.")
    return f


def _categorias_capitulo(tab: pd.DataFrame) -> list:
    """Fatos da figura do capítulo, lidos da própria tabela dela (figuras_capitulo.tabela_categorias)."""
    if tab is None or not len(tab) or "ano" not in tab:
        return []
    d = tab.sort_values("ano")
    pcts = [c for c in d.columns if c.endswith("(participação %)")]
    if not pcts:
        return []
    ini, fim = d.iloc[0], d.iloc[-1]
    f = [f"Período da figura: {int(ini['ano'])}–{int(fim['ano'])}."]
    for c in pcts:
        nome = c.replace(" (participação %)", "")
        dif = float(fim[c]) - float(ini[c])
        f.append(f"{nome}: {_d(ini[c])}% → {_d(fim[c])}% das menções do ano "
                 f"({'+' if dif >= 0 else '−'}{_d(abs(dif))} pontos percentuais).")
    if "total_mencoes_ano" in d:
        menor = d.loc[d["total_mencoes_ano"].idxmin()]
        f.append(f"Ano com menos menções: {int(menor['ano'])} ({_n(menor['total_mencoes_ano'])}); "
                 "porcentagens sobre totais pequenos variam muito.")
    return f


def _sobrep_matriz(m: pd.DataFrame) -> list:
    if m is None or not len(m) or "base" not in m:
        return []
    d = m.set_index("base")
    melhor, par = -1, None
    for i, a in enumerate(d.index):
        for b in d.index[i + 1:]:
            if b in d.columns and float(d.loc[a, b]) > melhor:
                melhor, par = float(d.loc[a, b]), (a, b)
    return [f"Par com mais obras em comum: {par[0]} e {par[1]} ({_n(melhor)} obras)."] if par else []


def _upset(por_base: pd.DataFrame, comb: pd.DataFrame) -> list:
    f = []
    if comb is not None and len(comb) and "n_bases" in comb:
        tot = comb["n_obras"].sum()
        so1 = comb[comb["n_bases"] == 1]["n_obras"].sum()
        f.append(f"{_n(so1)} de {_n(tot)} obras ({_p(so1, tot)}) aparecem em uma única base.")
        top = comb.sort_values("n_obras", ascending=False).iloc[0]
        f.append(f"Combinação mais frequente: {top['combinacao']} ({_n(top['n_obras'])} obras).")
    if por_base is not None and len(por_base) and "exclusivas" in por_base:
        b = por_base.sort_values("exclusivas", ascending=False).iloc[0]
        f.append(f"Base com mais obras exclusivas: {b['base']} ({_n(b['exclusivas'])}, "
                 f"{_d(b.get('pct_exclusivas_da_base', 0))}% das obras dela).")
    return f


def leituras(nomes: list, contagens: dict, estratos: dict, corpus: pd.DataFrame | None, cortes: list,
             biblio: dict) -> dict:
    """{nome do arquivo PNG: {titulo, o_que_mostra, nesta_execucao: [...], perguntas: [...], capitulo}}."""
    b = biblio or {}
    n_corpus = int(len(corpus)) if corpus is not None else int(contagens.get("corpus", 0) or 0)
    saida = {}
    for nome in nomes:
        k = chave(nome)
        if k not in GUIA:
            continue
        titulo, mostra, perguntas = GUIA[k]
        try:
            if k == "fluxo":
                fatos = _fluxo(contagens)
            elif k == "estratos":
                fatos = _estratos(estratos)
            elif k == "escore":
                fatos = _escore(corpus, cortes)
            elif k == "producao-anual":
                fatos = _producao(b.get("producao_anual"))
            elif k in _BARRAS:
                fatos = _barras(b.get(_BARRAS[k][0]), _BARRAS[k][1], n_corpus)
            elif k in _REDES:
                t, a, c = _REDES[k]
                fatos = _rede(b.get(t), a, c)
            elif k in ("mapa-tematico", "mapa_tematico"):
                fatos = _mapa(b.get("coocorrencia_mapa_tematico"))
            elif k == "tecnologias-ano":
                fatos = _tec_ano(b.get("tecnologias_percentual_por_ano"), b.get("producao_anual"))
            elif k == "categorias_tecnologicas":
                fatos = _categorias_capitulo(b.get("capitulo_categorias_tecnologicas"))
            elif k == "sobreposicao":
                fatos = _sobrep_matriz(b.get("sobreposicao_bases_matriz"))
            elif k == "sobreposicao-combinacoes":
                fatos = _upset(b.get("sobreposicao_bases_por_base"), b.get("sobreposicao_bases_combinacoes"))
            else:
                fatos = []
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            fatos = []   # leitura é acessória: nunca impede abrir a execução
        saida[nome] = {"titulo": titulo, "o_que_mostra": mostra, "nesta_execucao": fatos,
                       "perguntas": perguntas, "capitulo": k in CAPITULO}
    return saida

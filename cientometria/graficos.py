"""Gráficos em alta resolução (PNG 300 dpi), no MESMO padrão de publicação das figuras do capítulo:
rótulos em português, tipografia e cores de `figuras_capitulo`, e rodapé "Fonte: Elaborado pelos autores
com <APP_NOME> <APP_VERSAO>, execução <id>." (via `figuras_capitulo.fonte`). Só desenham resultados prontos;
não alteram triagem, corpus, escores ou estratos."""
from __future__ import annotations
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from .figuras_capitulo import GRADE, TINTA, TINTA_2, fonte

DPI = 300
AZUL, VERMELHO, CINZA = "#2a78d6", "#eb6834", "#7a7a7a"
# Estratos: verde/azul/âmbar/cinza (distinguíveis entre si; o rótulo de cada barra também é escrito)
CORES_ESTRATO = {"Núcleo A": "#1b7f4c", "Núcleo B": "#2a78d6", "Periférico": "#c58b00", "Descarte": "#9e9e9e"}
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#6b4fbb", "#52514e", "#0f8b8d"]
ROTULOS_EIXO = {"n_documentos": "Número de documentos", "citacoes_total": "Citações (total)"}
_FONTE = [fonte()]   # rodapé atual; gerar_todos põe o ID da execução enquanto desenha


@contextmanager
def _com_fonte(execucao: str):
    anterior = _FONTE[0]
    _FONTE[0] = fonte(execucao)
    try:
        yield
    finally:
        _FONTE[0] = anterior


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from cycler import cycler
    plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": TINTA_2, "axes.labelcolor": TINTA,
                         "axes.titlecolor": TINTA, "xtick.color": TINTA_2, "ytick.color": TINTA_2,
                         "axes.grid": True, "axes.axisbelow": True, "grid.color": GRADE, "grid.alpha": .6, "figure.dpi": 100,
                         "axes.prop_cycle": cycler(color=SERIES)})
    return plt


def _salvar(fig, caminho, dpi=DPI, ajustar=True):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    altura = fig.get_size_inches()[1]
    margem = min(0.12, 0.32 / altura)          # espaço do rodapé (~0,3 pol.), em fração da altura
    if ajustar:
        fig.tight_layout(rect=(0, margem, 1, 1))
    fig.text(0.01, 0.01, _FONTE[0], ha="left", va="bottom", fontsize=8, color=TINTA_2)
    fig.savefig(caminho, dpi=dpi, facecolor="white")
    _plt().close(fig)
    return str(caminho)


def barras_horizontais(df, rotulo, valor, titulo, caminho, top=20, cor=AZUL):
    plt = _plt()
    d = df.head(top).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, max(3, .32 * len(d) + 1)))
    ax.barh(d[rotulo].astype(str).str.slice(0, 60), d[valor], color=cor)
    for i, v in enumerate(d[valor]):
        ax.text(v, i, f" {v:g}", va="center", fontsize=8)
    ax.set_title(titulo)
    ax.set_xlabel(ROTULOS_EIXO.get(valor, valor.replace("_", " ")))
    ax.grid(axis="y", visible=False)
    return _salvar(fig, caminho)


def serie_anual(df, caminho, titulo="Produção científica por ano"):
    plt = _plt()
    fig, ax1 = plt.subplots(figsize=(10, 4.5))
    ax1.bar(df["ano"], df["n_documentos"], color=AZUL, label="Documentos")
    ax1.set_ylabel("Documentos")
    ax2 = ax1.twinx()
    ax2.plot(df["ano"], df["citacoes_total"], color=VERMELHO, marker="o", ms=3, label="Citações")
    ax2.set_ylabel("Citações (total)")
    ax2.grid(False)
    ax1.set_xlabel("Ano")
    ax1.grid(axis="x", visible=False)
    ax1.set_title(titulo)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper left", frameon=False)
    return _salvar(fig, caminho)


def estratos(contagens: dict, caminho, titulo="Estratos do corpus"):
    plt = _plt()
    k = list(contagens)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(k, [contagens[x] for x in k], color=[CORES_ESTRATO.get(x, CINZA) for x in k])
    for i, x in enumerate(k):
        ax.text(i, contagens[x], f"{contagens[x]:,}".replace(",", "."), ha="center", va="bottom")
    ax.set_ylabel("Artigos")
    ax.grid(axis="x", visible=False)
    ax.set_title(titulo)
    return _salvar(fig, caminho)


def histograma_escore(corpus, cortes, caminho):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(corpus["score_final_100"], bins=40, color=AZUL)
    for c in cortes:
        ax.axvline(c, color=VERMELHO, ls="--", lw=1)
    ax.set_xlabel("Escore final (0–100, min–max no corpus)")
    ax.set_ylabel("Artigos")
    ax.set_title("Distribuição do escore e cortes")
    return _salvar(fig, caminho)


def fluxo(contagens: dict, caminho):
    plt = _plt()
    etapas = [("Registros", contagens["registros"]), ("Após DOI", contagens["apos_doi"]),
              ("Únicos", contagens["unicos"]), ("Candidatos", contagens["candidatos_antes_da_exclusao"]),
              ("Corpus", contagens["corpus"])]
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.bar([e[0] for e in etapas], [e[1] for e in etapas], color=AZUL)
    for i, (_, v) in enumerate(etapas):
        ax.text(i, v, f"{v:,}".replace(",", "."), ha="center", va="bottom")
    ax.set_ylabel("Registros")
    ax.grid(axis="x", visible=False)
    ax.set_title("Fluxo da triagem")
    return _salvar(fig, caminho)


def rede(arestas, a, b, caminho, titulo, top_nos=60, comunidades: dict | None = None):
    import networkx as nx
    from matplotlib.colors import ListedColormap
    plt = _plt()
    g = nx.Graph()
    for x, y, w in arestas[[a, b, "peso"]].itertuples(index=False):
        g.add_edge(x, y, weight=float(w))
    if g.number_of_nodes() == 0:
        return None
    forca = dict(g.degree(weight="weight"))
    nos = sorted(forca, key=forca.get, reverse=True)[:top_nos]
    s = g.subgraph(nos)
    pos = nx.spring_layout(s, seed=123, k=1.2 / np.sqrt(max(len(s), 1)))
    fig, ax = plt.subplots(figsize=(11, 9))
    ax.axis("off")
    pesos = np.array([d["weight"] for _, _, d in s.edges(data=True)] or [1])
    nx.draw_networkx_edges(s, pos, ax=ax, alpha=.25, width=.4 + 2.5 * pesos / pesos.max(), edge_color=CINZA)
    cores = [comunidades.get(n, 0) if comunidades else 0 for n in s.nodes]
    tam = np.array([forca[n] for n in s.nodes])
    nx.draw_networkx_nodes(s, pos, ax=ax, node_size=40 + 600 * tam / tam.max(), node_color=cores,
                           cmap=ListedColormap(SERIES), alpha=.85)
    rot = {n: n[:30] for n in nos[:25]}
    nx.draw_networkx_labels(s, pos, labels=rot, ax=ax, font_size=7)
    ax.set_title(titulo)
    return _salvar(fig, caminho)


def mapa_tematico(mapa, caminho):
    plt = _plt()
    if mapa is None or mapa.empty:
        return None
    fig, ax = plt.subplots(figsize=(8, 7))
    import textwrap
    ax.scatter(mapa["centralidade"], mapa["densidade"], s=40 + mapa["frequencia"] * 3, alpha=.5, color=AZUL)
    for _, r in mapa.iterrows():
        # rótulo cortado em fronteira de palavra (com "…"), em até duas linhas, legível sobre a bolha
        rot = textwrap.fill(textwrap.shorten(str(r["rotulo"]), 48, placeholder="…"), 26)
        ax.annotate(rot, (r["centralidade"], r["densidade"]), fontsize=7, ha="center", va="center",
                    bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none", "alpha": .7})
    # margens para as bolhas maiores e os rótulos não ficarem cortados na borda do gráfico
    cx, cy = mapa["centralidade"], mapa["densidade"]
    dx, dy = (cx.max() - cx.min()) or 1.0, (cy.max() - cy.min()) or 1.0
    ax.set_xlim(cx.min() - 0.15 * dx, cx.max() + 0.15 * dx)
    ax.set_ylim(cy.min() - 0.15 * dy, cy.max() + 0.15 * dy)
    ax.axvline(mapa["centralidade"].median(), color=CINZA, ls="--")
    ax.axhline(mapa["densidade"].median(), color=CINZA, ls="--")
    ax.set_xlabel("Centralidade (relevância)")
    ax.set_ylabel("Densidade (desenvolvimento)")
    ax.set_title("Mapa temático (Callon)")
    return _salvar(fig, caminho)


def tecnologias_ano(pct, caminho):
    plt = _plt()
    if pct is None or pct.empty:
        return None
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for c in pct.columns[1:]:
        ax.plot(pct["ano"], pct[c], marker="o", ms=3, label=c)
    ax.set_xlabel("Ano")
    ax.set_ylabel("% das menções no ano")
    ax.legend(fontsize=8, frameon=False)
    ax.set_title("Evolução das tecnologias por ano")
    return _salvar(fig, caminho)


def heatmap_sobreposicao(matriz, caminho):
    plt = _plt()
    if matriz is None or matriz.empty:
        return None
    m = matriz.set_index("base")
    fig, ax = plt.subplots(figsize=(1.2 * len(m) + 3, 1.0 * len(m) + 2))
    im = ax.imshow(m.values, cmap="Blues")
    ax.set_xticks(range(len(m.columns)), [c[:25] for c in m.columns], rotation=45, ha="right")
    ax.set_yticks(range(len(m.index)), [c[:25] for c in m.index])
    for i in range(len(m)):
        for j in range(len(m.columns)):
            ax.text(j, i, int(m.values[i, j]), ha="center", va="center", fontsize=8)
    ax.grid(False)
    fig.colorbar(im, ax=ax, label="Obras em comum")
    ax.set_title("Obras em comum entre bases")
    return _salvar(fig, caminho)


def upset_bases(por_base, combinacoes, caminho, top=15):
    """Gráfico UpSet: barras = obras em cada combinação EXATA de bases (sem dupla contagem, ao contrário de
    uma pizza); pontos ligados = quais bases formam a combinação; barras à esquerda = total por base."""
    plt = _plt()
    if por_base is None or combinacoes is None or por_base.empty or combinacoes.empty:
        return None
    bases = list(por_base["base"])[::-1]          # maior no topo
    comb = combinacoes.head(top)
    n, k = len(comb), len(bases)
    fig = plt.figure(figsize=(max(9, 0.55 * n + 6), 3.4 + 0.38 * k))
    # colunas: [nomes das bases] [total por base] [matriz de combinações]
    gs = fig.add_gridspec(2, 3, width_ratios=[1.5, 1, max(3, 0.45 * n)], height_ratios=[2.2, 0.32 * k + 0.4],
                          wspace=0.03, hspace=0.04, left=0.02, right=0.98, top=0.9, bottom=0.12)
    ax_bar, ax_mat, ax_tot = fig.add_subplot(gs[0, 2]), fig.add_subplot(gs[1, 2]), fig.add_subplot(gs[1, 1])
    ax_nom = fig.add_subplot(gs[1, 0])
    x = range(n)
    b = ax_bar.bar(x, comb["n_obras"], color=AZUL)
    for r, pct in zip(b, comb["pct_obras"]):
        ax_bar.annotate(f"{int(r.get_height())}\n{pct:.1f}%".replace(".", ","), (r.get_x() + r.get_width() / 2, r.get_height()),
                        ha="center", va="bottom", fontsize=7)
    ax_bar.set_xticks([])
    ax_bar.set_xlim(-0.6, n - 0.4)
    ax_bar.set_ylabel("Obras na combinação")
    ax_bar.set_title("Sobreposição entre bases (combinações exatas; cada obra conta uma vez)")
    ax_bar.margins(y=0.25)
    for i, c in enumerate(comb["combinacao"]):
        membros = c.split(" + ")
        ys = [bases.index(m) for m in membros if m in bases]
        ax_mat.scatter([i] * k, range(k), color=GRADE, s=40, zorder=1)
        ax_mat.scatter([i] * len(ys), ys, color=TINTA, s=40, zorder=2)
        if len(ys) > 1:
            ax_mat.plot([i, i], [min(ys), max(ys)], color=TINTA, lw=1.5, zorder=2)
    ax_mat.set_xlim(-0.6, n - 0.4)
    ax_mat.set_ylim(-0.6, k - 0.4)
    ax_mat.set_yticks([])
    ax_mat.set_xticks([])
    ax_mat.grid(False)
    for s_ in ax_mat.spines.values():
        s_.set_visible(False)
    tot = por_base.set_index("base").loc[bases]
    ax_tot.barh(range(k), tot["n_obras"], color="#9ca3af")
    ax_tot.set_ylim(-0.6, k - 0.4)
    ax_tot.set_yticks([])
    ax_tot.invert_xaxis()
    ax_tot.set_xlabel("Total na base", fontsize=8)
    ax_tot.tick_params(axis="x", labelsize=7)
    ax_tot.grid(False)
    ax_tot.spines["left"].set_visible(False)
    for i, (bb, p) in enumerate(zip(bases, tot["pct_do_total"])):
        ax_nom.text(1, i, f"{bb[:30]} ({p:.1f}%)".replace(".", ","), ha="right", va="center", fontsize=8)
    ax_nom.set_ylim(-0.6, k - 0.4)
    ax_nom.set_xlim(0, 1)
    ax_nom.axis("off")
    return _salvar(fig, caminho, ajustar=False)


def embutidos(res, dpi: int = 150) -> dict:
    """Gráficos da triagem rápida (sem projeto) como data URI PNG: fluxo, estratos e escore.
    Mesmo desenho dos gráficos das execuções; gerados em pasta temporária e apagados em seguida."""
    import base64
    import tempfile
    saida = {}
    with tempfile.TemporaryDirectory() as tmp, _com_fonte(""):
        pasta = Path(tmp)
        arquivos = {"flow": fluxo(res.contagens, pasta / "fluxo.png")}
        if len(res.corpus):
            arquivos["core_distribution"] = estratos(res.estratos(), pasta / "estratos.png")
            arquivos["score_histogram"] = histograma_escore(res.corpus, res.cfg.cortes, pasta / "escore.png")
        for chave, arq in arquivos.items():
            saida[chave] = "data:image/png;base64," + base64.b64encode(Path(arq).read_bytes()).decode("ascii")
    return saida


def gerar_todos(res, biblio: dict, pasta, execucao: str = "") -> list:
    """Gera os gráficos disponíveis (rodapé com o ID da execução). Devolve a lista de arquivos criados."""
    with _com_fonte(execucao):
        return _gerar_todos(res, biblio, Path(pasta))


def _gerar_todos(res, biblio: dict, pasta: Path) -> list:
    feitos = [fluxo(res.contagens, pasta / "01-fluxo.png")]
    if len(res.corpus):
        feitos.append(estratos(res.estratos(), pasta / "02-estratos.png"))
        feitos.append(histograma_escore(res.corpus, res.cfg.cortes, pasta / "03-escore.png"))
    b = biblio
    if "producao_anual" in b:
        feitos.append(serie_anual(b["producao_anual"], pasta / "04-producao-anual.png"))
    for nome, rot, arq, tit in [("periodicos", "periodico", "05-periodicos.png", "Periódicos"),
                                ("paises", "pais", "06-paises.png", "Países"),
                                ("autores_frequencia", "autor", "07-autores.png", "Autores"),
                                ("instituicoes", "instituicao", "08-instituicoes.png", "Instituições"),
                                ("areas", "area", "09-areas.png", "Áreas"),
                                ("coocorrencia_frequencia", "termo", "10-palavras-chave.png", "Palavras-chave"),
                                ("tecnologias_frequencia", "tecnologia", "11-tecnologias.png", "Tecnologias")]:
        if nome in b and len(b[nome]):
            feitos.append(barras_horizontais(b[nome], rot, "n_documentos", tit, pasta / arq))
    if "coautoria_arestas" in b and len(b["coautoria_arestas"]):
        com = dict(zip(b["coautoria_nos"]["autor"], b["coautoria_nos"]["comunidade"])) if "coautoria_nos" in b else None
        feitos.append(rede(b["coautoria_arestas"], "autor_1", "autor_2", pasta / "12-rede-coautoria.png",
                           "Rede de coautoria (núcleo)", comunidades=com))
    if "coocorrencia_arestas" in b and len(b["coocorrencia_arestas"]):
        com = dict(zip(b["coocorrencia_clusters"]["termo"], b["coocorrencia_clusters"]["cluster"])) \
            if "coocorrencia_clusters" in b else None
        feitos.append(rede(b["coocorrencia_arestas"], "termo_1", "termo_2", pasta / "13-rede-palavras.png",
                           "Coocorrência de palavras-chave", comunidades=com))
        feitos.append(mapa_tematico(b.get("coocorrencia_mapa_tematico"), pasta / "14-mapa-tematico.png"))
    if "cocitacao_arestas" in b and len(b["cocitacao_arestas"]):
        feitos.append(rede(b["cocitacao_arestas"], "ref_1", "ref_2", pasta / "15-cocitacao.png", "Co-citação"))
    feitos.append(tecnologias_ano(b.get("tecnologias_percentual_por_ano"), pasta / "16-tecnologias-ano.png"))
    feitos.append(heatmap_sobreposicao(b.get("sobreposicao_bases_matriz"), pasta / "17-sobreposicao.png"))
    feitos.append(upset_bases(b.get("sobreposicao_bases_por_base"), b.get("sobreposicao_bases_combinacoes"),
                              pasta / "18-sobreposicao-combinacoes.png"))
    return [f for f in feitos if f]

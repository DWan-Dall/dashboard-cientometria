"""Figuras e tabelas no formato usado no capítulo da dissertação.

Só DESENHAM resultados bibliométricos já calculados (`bibliometria.analisar`); não leem as
exportações nem alteram triagem, corpus, escores ou estratos.

Saídas (pasta `relatorios/figuras_capitulo/` de cada execução):
- categorias_tecnologicas.png / .csv — evolução de Deep Learning, ML clássico e Ensemble
  (a) frequência anual e (b) participação no total de menções de tecnologia do ano; o ano mais
  recente é excluído por padrão (extração parcial), com aviso no rodapé e na tabela.
- mapa_tematico.png / .csv — centralidade × densidade dos agrupamentos de palavras-chave
  (Callon), área proporcional à frequência, linhas nas medianas, cor e forma por quadrante.

Convenções: rótulos em português, 300 dpi, rodapé "Fonte: Elaborado pelos autores com <APP_NOME> <APP_VERSAO>, execução <id>." (ver
`fonte()`). Paleta
validada (dataviz, scripts/validate_palette.js): categorias = slots 1–3 da paleta de referência
(pares adjacentes); quadrantes = 4 tons que passam a checagem de todos os pares. Como dois tons
têm contraste < 3:1 com o fundo, a identidade nunca depende só da cor: há rótulos diretos,
formas de marcador e a tabela correspondente.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .versao import APP_NOME, APP_VERSAO

DPI = 300


def fonte(execucao: str = "") -> str:
    """Linha "Fonte" das figuras. O nome vem de `versao.APP_NOME`: renomear a ferramenta lá
    muda todas as figuras geradas depois. O ID da execução permite rastrear a figura
    (os agrupamentos do mapa temático dependem da execução: AUDITORIA, achado 15)."""
    txt = f"Fonte: Elaborado pelos autores com {APP_NOME} {APP_VERSAO}"
    return txt + (f", execução {execucao}." if execucao else ".")


FONTE = fonte()  # sem ID de execução (compatibilidade)
TINTA, TINTA_2, GRADE = "#0b0b0b", "#52514e", "#d9d8d4"
CATEGORIAS = {  # categoria -> (rótulo, cor, marcador)
    "Deep Learning": ("Deep Learning", "#2a78d6", "o"),
    "Machine Learning Clássico": ("ML clássico", "#eb6834", "s"),
    "Ensemble": ("Ensemble", "#1baf7a", "^"),
}
QUADRANTES = {  # quadrante (bibliometria.coocorrencia) -> (rótulo, cor, marcador)
    "motor": ("Motores", "#2a78d6", "o"),
    "nicho": ("Nicho (especializados)", "#1baf7a", "s"),
    "básico/transversal": ("Básicos/transversais", "#eda100", "D"),
    "emergente ou em declínio": ("Emergentes ou em declínio", "#e87ba4", "^"),
}


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": TINTA_2, "axes.labelcolor": TINTA,
                         "xtick.color": TINTA_2, "ytick.color": TINTA_2, "axes.spines.top": False,
                         "axes.spines.right": False, "font.family": "DejaVu Sans"})
    return plt


def _rodape(fig, nota: str = "", fonte_: str = ""):
    texto = (fonte_ or FONTE) + (f" {nota}" if nota else "")
    fig.text(0.01, 0.01, texto, ha="left", va="bottom", fontsize=8.5, color=TINTA_2, wrap=True)


def _salvar(fig, caminho: Path) -> Path:
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=DPI, facecolor="white")
    import matplotlib.pyplot as plt
    plt.close(fig)
    return caminho


# ------------------------------------------------------------------ categorias tecnológicas
def tabela_categorias(por_ano: pd.DataFrame, inicio: int = 2018, fim: int | None = None,
                      excluir_ultimo_ano: bool = True) -> tuple[pd.DataFrame, str]:
    """Frequência e participação (% das menções de tecnologia do ano, todas as categorias)
    de DL, ML clássico e Ensemble entre `inicio` e `fim`. Devolve (tabela, aviso)."""
    t = por_ano.set_index("ano").sort_index()
    ultimo = int(t.index.max())
    aviso = ""
    if fim is None:
        fim = ultimo - 1 if excluir_ultimo_ano else ultimo
        if excluir_ultimo_ano:
            aviso = f"Ano {ultimo} excluído por ser parcial (extração incompleta)."
    total = t.sum(axis=1)
    linhas = []
    for ano in range(inicio, fim + 1):
        if ano not in t.index:
            continue
        d = {"ano": ano, "total_mencoes_ano": int(total.loc[ano])}
        for cat, (rot, _, _) in CATEGORIAS.items():
            f = int(t.loc[ano, cat]) if cat in t else 0
            d[f"{rot} (frequência)"] = f
            d[f"{rot} (participação %)"] = round(100 * f / total.loc[ano], 1) if total.loc[ano] else 0.0
        linhas.append(d)
    tab = pd.DataFrame(linhas)
    tab.attrs["aviso"] = aviso
    return tab, aviso


def figura_categorias(tab: pd.DataFrame, caminho, aviso: str = "", fonte_: str = "") -> Path:
    plt = _plt()
    fig, eixos = plt.subplots(1, 2, figsize=(11, 4.6))
    anos = tab["ano"].tolist()
    for eixo, sufixo, titulo, ylab in ((eixos[0], "frequência", "(a) Frequência anual", "Menções no ano"),
                                       (eixos[1], "participação %", "(b) Participação no total do ano",
                                        "% das menções de tecnologia")):
        for rot, cor, marc in CATEGORIAS.values():
            y = tab[f"{rot} ({sufixo})"].tolist()
            eixo.plot(anos, y, color=cor, lw=2, marker=marc, ms=6, mec="white", mew=1, label=rot, zorder=3)
            eixo.annotate(rot, (anos[-1], y[-1]), xytext=(6, 0), textcoords="offset points", va="center",
                          fontsize=9, color=TINTA)
        eixo.set_title(titulo, loc="left", fontsize=11, color=TINTA)
        eixo.set_xlabel("Ano")
        eixo.set_ylabel(ylab)
        eixo.grid(axis="y", color=GRADE, lw=0.6)
        eixo.set_xticks(anos)
        eixo.tick_params(axis="x", rotation=0)
        eixo.set_xlim(anos[0] - 0.4, anos[-1] + 1.6)
        eixo.set_ylim(bottom=0)
    h, lab = eixos[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", bbox_to_anchor=(0.5, 0.055), ncol=3, frameon=False, fontsize=9)
    fig.suptitle(f"Evolução das categorias tecnológicas, {anos[0]}–{anos[-1]}", x=0.01, ha="left",
                 fontsize=12.5, color=TINTA)
    nota = ("Categorias não excludentes: um artigo pode contar em mais de uma. " + aviso).strip()
    _rodape(fig, nota, fonte_)
    fig.tight_layout(rect=(0, 0.12, 1, 0.95))
    return _salvar(fig, caminho)


# ------------------------------------------------------------------ mapa temático
def tabela_mapa(mapa: pd.DataFrame) -> pd.DataFrame:
    t = mapa.rename(columns={"cluster": "agrupamento", "rotulo": "rótulo (3 termos mais frequentes)",
                             "n_termos": "nº de termos", "frequencia": "frequência",
                             "centralidade": "centralidade", "densidade": "densidade",
                             "quadrante": "quadrante", "termos": "termos principais"})
    return t[[c for c in ["agrupamento", "rótulo (3 termos mais frequentes)", "nº de termos", "frequência",
                          "centralidade", "densidade", "quadrante", "termos principais"] if c in t]]


def figura_mapa_tematico(mapa: pd.DataFrame, caminho, nota: str = "", fonte_: str = "") -> Path:
    plt = _plt()
    from matplotlib.lines import Line2D
    fig, ax = plt.subplots(figsize=(8.6, 6.8))
    mc, md = mapa["centralidade"].median(), mapa["densidade"].median()
    fmax = max(float(mapa["frequencia"].max()), 1.0)
    for q, (_rot, cor, marc) in QUADRANTES.items():
        sub = mapa[mapa["quadrante"] == q]
        if sub.empty:
            continue
        ax.scatter(sub["centralidade"], sub["densidade"], s=80 + 2400 * sub["frequencia"] / fmax, c=cor,
                   marker=marc, alpha=0.85, edgecolors="white", linewidths=1.5, zorder=3)
    for r in mapa.itertuples():
        ax.annotate(str(r.cluster), (r.centralidade, r.densidade), ha="center", va="center", fontsize=9,
                    fontweight="bold", color=TINTA, zorder=4)
    ax.axvline(mc, color=TINTA_2, lw=1, ls="--", zorder=1)
    ax.axhline(md, color=TINTA_2, lw=1, ls="--", zorder=1)
    # margens para as bolhas maiores e para os rótulos dos quadrantes não sobreporem os dados
    cx, cy = mapa["centralidade"], mapa["densidade"]
    dx, dy = (cx.max() - cx.min()) or 1.0, (cy.max() - cy.min()) or 1.0
    ax.set_xlim(cx.min() - 0.12 * dx, cx.max() + 0.12 * dx)
    ax.set_ylim(cy.min() - 0.16 * dy, cy.max() + 0.16 * dy)
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    for (x, y, ha, va, q) in ((x1, y1, "right", "top", "motor"), (x0, y1, "left", "top", "nicho"),
                              (x1, y0, "right", "bottom", "básico/transversal"),
                              (x0, y0, "left", "bottom", "emergente ou em declínio")):
        ax.text(x, y, QUADRANTES[q][0], ha=ha, va=va, fontsize=9, color=TINTA_2, style="italic")
    ax.set_xlabel("Centralidade (relevância: ligações com outros agrupamentos)")
    ax.set_ylabel("Densidade (desenvolvimento: ligações internas)")
    ax.grid(color=GRADE, lw=0.5)
    handles = [Line2D([], [], ls="", marker=m, ms=9, mfc=c, mec="white", label=r) for r, c, m in QUADRANTES.values()]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Mapa temático dos agrupamentos de palavras-chave", x=0.01, ha="left", fontsize=12.5, color=TINTA)
    _rodape(fig, ("Área proporcional à frequência; linhas tracejadas nas medianas; números = agrupamentos. "
                  + nota).strip(), fonte_)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    return _salvar(fig, caminho)


# ------------------------------------------------------------------ geração conjunta
def gerar(biblio: dict, pasta, inicio_categorias: int = 2018, nota_normalizacao: str = "",
          execucao: str = "") -> dict:
    """Gera as figuras e devolve {'arquivos': [...], 'tabelas': {nome: DataFrame}}.
    Ausência de dados (ex.: sem palavras-chave) apenas omite a figura correspondente."""
    pasta = Path(pasta)
    arquivos, tabelas = [], {}
    fonte_ = fonte(execucao)
    por_ano = biblio.get("tecnologias_por_ano")
    if isinstance(por_ano, pd.DataFrame) and len(por_ano) and int(por_ano["ano"].max()) > inicio_categorias:
        tab, aviso = tabela_categorias(por_ano, inicio=inicio_categorias)
        if len(tab) >= 2:
            tabelas["cap_categorias_tecnologicas"] = tab
            pasta.mkdir(parents=True, exist_ok=True)
            tab.assign(aviso=aviso).to_csv(pasta / "categorias_tecnologicas.csv", index=False)
            arquivos.append(figura_categorias(tab, pasta / "categorias_tecnologicas.png", aviso, fonte_))
            arquivos.append(pasta / "categorias_tecnologicas.csv")
    mapa = biblio.get("coocorrencia_mapa_tematico")
    if isinstance(mapa, pd.DataFrame) and len(mapa):
        tm = tabela_mapa(mapa)
        tabelas["cap_mapa_tematico"] = tm
        pasta.mkdir(parents=True, exist_ok=True)
        tm.to_csv(pasta / "mapa_tematico.csv", index=False)
        arquivos.append(figura_mapa_tematico(mapa, pasta / "mapa_tematico.png", nota_normalizacao,
                                             fonte_))
        arquivos.append(pasta / "mapa_tematico.csv")
    return {"arquivos": [Path(a) for a in arquivos], "tabelas": tabelas}


def resumo_crescimento(por_ano: pd.DataFrame, a: int = 2018, b: int | None = None) -> pd.DataFrame:
    """Frequência, razão b/a e participação em a e b por categoria (verificação de frases de texto)."""
    t = por_ano.set_index("ano")
    b = b or int(t.index.max()) - 1
    tot = t.sum(axis=1)
    linhas = []
    for cat in t.columns:
        fa, fb = int(t.loc[a, cat]), int(t.loc[b, cat])
        linhas.append({"categoria": cat, f"freq_{a}": fa, f"freq_{b}": fb,
                       "razao": round(fb / fa, 1) if fa else np.nan,
                       f"part_{a}_%": round(100 * fa / tot.loc[a], 1), f"part_{b}_%": round(100 * fb / tot.loc[b], 1)})
    return pd.DataFrame(linhas)

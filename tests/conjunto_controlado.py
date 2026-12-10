"""Conjunto CONTROLADO e ANOTADO para medir a deduplicação e o mapeamento de campos.

Não são dados reais: são registros construídos à mão para conter os casos difíceis conhecidos de buscas
multibase, cada um com o gabarito (`obra`) de qual obra ele representa. Os arquivos saem com os nomes e as
colunas das exportações reais de cada base (Lens, Scopus, IEEE Xplore, SciELO), e o gabarito fica num CSV à
parte, ligado pela (arquivo, linha) de cada registro.

Categorias de grupo (obra com 2+ registros, ou par de obras distintas parecidas):
- doi_identico: mesmo DOI, mesma grafia, em duas bases;
- doi_formato: mesmo DOI escrito de outra forma (https://doi.org/, dx.doi.org, doi:, caixa alta, espaços);
- triplicata: mesma obra em três bases;
- sem_doi_em_uma_base: uma base traz o DOI, a outra não;
- titulo_pontuacao_caixa: sem DOI numa base e título com outra pontuação/caixa;
- titulo_acentos: sem DOI numa base e título sem acentos;
- preprint_publicado: preprint (DOI de repositório) e versão publicada, mesmo título — mesma pesquisa;
- preprint_titulo_mudou: preprint e versão publicada com título levemente diferente;
- titulos_parecidos_distintos: obras DIFERENTES com títulos quase iguais e DOIs distintos;
- titulos_identicos_distintos: obras DIFERENTES com o MESMO título (ex.: "Editorial") e DOIs distintos;
- unica_com_doi / unica_sem_doi: obras que aparecem uma vez só.

Decisão de gabarito: preprint e versão publicada contam como a MESMA obra (mesmo estudo), como em
revisões sistemáticas; o relatório mostra essa categoria à parte para quem preferir o critério oposto.
"""
from __future__ import annotations

import csv
import os

import numpy as np
import pandas as pd

# colunas como nas exportações reais (as do mapeamento original de cada base estão em entrada.py)
COLUNAS = {
    "lens": dict(title="Title", year="Publication Year", abstract="Abstract", keywords="Keywords",
                 citations="Citing Works Count", doi="DOI", source="Source Title"),
    "scopus": dict(title="Title", year="Year", abstract="Abstract", keywords="Author Keywords",
                   citations="Cited by", doi="DOI", source="Source title"),
    "ieee": dict(title="Document Title", year="Publication Year", abstract="Abstract", keywords="Author Keywords",
                 citations="Article Citation Count", doi="DOI", source="Publication Title"),
    "scielo": dict(title="Title", year="Year", abstract="Abstract", keywords="Keywords",
                   citations=None, doi="DOI", source="Source"),
}
ARQUIVOS = {"lens": "lens-export.csv", "scopus": "scopus-sem-filtro.csv", "ieee": "ieee-export.csv",
            "scielo": "SciELO.csv"}

TEMAS = ["flood forecasting", "flood susceptibility mapping", "river discharge prediction", "urban flood risk",
         "flash flood early warning", "rainfall-runoff modelling", "coastal flooding", "inundation mapping"]
METODOS = ["LSTM networks", "random forest", "convolutional neural networks", "gradient boosting",
           "support vector machines", "graph neural networks", "transformers", "ensemble learning"]
LUGARES = ["Brazil", "China", "India", "Vietnam", "Italy", "the Amazon basin", "Bangladesh", "Iran"]


def _doi(rng, prefixo="10.1016/j.jhydrol"):
    return f"{prefixo}.{int(rng.integers(2015, 2026))}.{int(rng.integers(100000, 999999))}"


def _formatos_doi(doi: str, i: int) -> str:
    return [f"https://doi.org/{doi}", f"http://dx.doi.org/{doi}", f"doi:{doi}", doi.upper(), f" {doi} ",
            f"DOI: {doi}"][i % 6]


def gerar(pasta, seed: int = 2027) -> pd.DataFrame:
    """Grava os 4 arquivos em `pasta` e devolve o gabarito (um registro por linha de exportação)."""
    rng = np.random.default_rng(seed)
    os.makedirs(pasta, exist_ok=True)
    registros = {b: [] for b in COLUNAS}     # linhas por base
    gabarito = []
    n_obra = [0]

    combos = [(t, m, lg) for t in TEMAS for m in METODOS for lg in LUGARES]
    ordem = list(rng.permutation(len(combos)))
    moldes = ["{T} with {m} in {l}", "Improving {t} in {l} using {m}", "A {m} approach to {t}: evidence from {l}",
              "{T} in {l}: comparing {m} with physically based models", "On the use of {m} for {t} in {l}",
              "Data-driven {t} for {l} based on {m}"]

    def obra(titulo=None, doi=None, ano=None):
        n_obra[0] += 1
        if titulo is None:   # combinação única de tema × método × lugar, com molde variado
            t, m, lg = combos[ordem.pop()]
            titulo = moldes[n_obra[0] % len(moldes)].format(T=t.capitalize(), t=t, m=m, l=lg)
        t = titulo
        return {"obra": f"O{n_obra[0]:04d}", "titulo": t, "doi": doi if doi is not None else _doi(rng),
                "ano": ano or int(rng.integers(2010, 2026)),
                "resumo": f"We assess {t.lower()} using observed data and report accuracy metrics."}

    def add(base, o, categoria, titulo=None, doi=None, citacoes=None):
        linha = {"title": titulo if titulo is not None else o["titulo"],
                 "year": o["ano"], "abstract": o["resumo"],
                 "keywords": "flood; machine learning", "citations": citacoes if citacoes is not None
                 else int(rng.integers(0, 300)), "doi": o["doi"] if doi is None else doi,
                 "source": "Journal of Hydrology"}
        registros[base].append(linha)
        gabarito.append({"arquivo": ARQUIVOS[base], "linha": len(registros[base]), "base": base,
                         "obra": o["obra"], "categoria": categoria, **{f"v_{k}": v for k, v in linha.items()}})

    pares = [("lens", "scopus"), ("scopus", "ieee"), ("lens", "ieee"), ("lens", "scielo"), ("scopus", "scielo")]
    for i in range(20):
        o = obra()
        a, b = pares[i % len(pares)]
        add(a, o, "doi_identico")
        add(b, o, "doi_identico")
    for i in range(18):
        o = obra()
        a, b = pares[i % len(pares)]
        add(a, o, "doi_formato")
        add(b, o, "doi_formato", doi=_formatos_doi(o["doi"], i))
    for _ in range(10):
        o = obra()
        add("lens", o, "triplicata")
        add("scopus", o, "triplicata")
        add("ieee", o, "triplicata")
    for i in range(10):
        o = obra()
        a = ["lens", "scopus"][i % 2]
        add(a, o, "sem_doi_em_uma_base")
        add("scielo" if i % 2 else "ieee", o, "sem_doi_em_uma_base", doi="")
    for i in range(10):
        o = obra()
        a, b = pares[i % len(pares)]
        variante = o["titulo"].upper() if i % 3 == 0 else o["titulo"].replace(":", " -") if i % 3 == 1 \
            else o["titulo"] + "."
        add(a, o, "titulo_pontuacao_caixa")
        add(b, o, "titulo_pontuacao_caixa", titulo=variante, doi="")
    acentuados = ["Previsão de enchentes com redes LSTM na bacia do Itajaí", "Mapeamento de áreas de inundação em São Paulo",
                  "Análise de risco de cheias urbanas no Paraná", "Predição de vazão com aprendizado de máquina no Ceará",
                  "Alerta precoce de inundações bruscas em Petrópolis"]
    for t in acentuados:
        o = obra(titulo=t)
        sem = t.translate(str.maketrans("ãáâàéêíóôõúçÃÁÂÀÉÊÍÓÔÕÚÇ", "aaaaeeiooouc" + "AAAAEEIOOOUC"))
        add("scielo", o, "titulo_acentos")
        add("lens", o, "titulo_acentos", titulo=sem, doi="")
    for _ in range(8):
        o = obra()
        add("lens", o, "preprint_publicado", doi=_doi(rng, "10.31223/X5"))
        add("scopus", o, "preprint_publicado")
    for _ in range(4):
        o = obra()
        add("lens", o, "preprint_titulo_mudou", titulo=o["titulo"] + " (preprint)",
            doi=_doi(rng, "10.31223/X5"))
        add("scopus", o, "preprint_titulo_mudou")
    for i in range(10):
        base_t = f"{rng.choice(TEMAS).capitalize()} with {rng.choice(METODOS)}"
        sufixos = [(" in Brazil", " in China"), (": Part I", ": Part II"), (" (2019)", " (2020)"),
                   ("", " revisited"), (" - a review", " - a case study")][i % 5]
        o1, o2 = obra(titulo=base_t + sufixos[0]), obra(titulo=base_t + sufixos[1])
        add("lens", o1, "titulos_parecidos_distintos")
        add("scopus", o2, "titulos_parecidos_distintos")
    for t in ["Editorial", "Introduction", "Flood forecasting", "Preface", "Correction"]:
        o1, o2 = obra(titulo=t), obra(titulo=t)
        add("lens", o1, "titulos_identicos_distintos")
        add("scopus", o2, "titulos_identicos_distintos")
    for i in range(60):
        add(["lens", "scopus", "ieee", "scielo"][i % 4], obra(), "unica_com_doi")
    for i in range(20):
        o = obra(doi="")
        add(["lens", "scopus", "ieee", "scielo"][i % 4], o, "unica_sem_doi")

    for base, linhas in registros.items():
        cols = COLUNAS[base]
        df = pd.DataFrame([{cols[k]: v for k, v in r.items() if cols.get(k)} for r in linhas])
        df.to_csv(os.path.join(pasta, ARQUIVOS[base]), index=False, quoting=csv.QUOTE_MINIMAL)
    return pd.DataFrame(gabarito)


def gerar_escala(pasta, total: int, seed: int = 5, sobreposicao: float = .3) -> str:
    """Exportações SINTÉTICAS em escala para medir tempo e memória: `total` registros nos 8 arquivos
    esperados, com ~`sobreposicao` dos registros repetindo obras de outra base (mesmo DOI ou mesmo título),
    ~12% sem DOI e resumos de ~150 palavras. Não são dados reais."""
    from cientometria.entrada import BASES_ESPERADAS
    rng = np.random.default_rng(seed)
    os.makedirs(pasta, exist_ok=True)
    # vocabulário de preenchimento NEUTRO (sem termos dos filtros temáticos nem de exclusão)
    vocab = ["analysis", "approach", "results", "framework", "evaluation", "regional", "temporal", "spatial",
             "performance", "comparison", "uncertainty", "scenario", "management", "policy", "community",
             "dataset", "validation", "method", "impact", "assessment", "variability", "trend", "indicator",
             "resolution", "calibration", "sample", "observed", "simulated", "index", "region", "season"]
    n_obras = int(total * (1 - sobreposicao))
    obras = []
    moldes = ["{p} {t} with {m} in {l}", "{m} for {t}: {p} in {l}", "Assessing {p} {t} in {l}",
              "{l}: {p} and {t} using {m}", "Towards {p} {t} based on {m}", "{p} effects on {t} ({l})"]
    for i in range(n_obras):
        t, m, lg = rng.choice(TEMAS), rng.choice(METODOS), rng.choice(LUGARES)
        palavras = " ".join(rng.choice(vocab, 4))
        titulo = moldes[i % len(moldes)].format(p=palavras, t=t, m=m, l=lg)
        # ~20% dos resumos citam tema + método + dado (passam no filtro temático); o resto é vocabulário solto
        frase = (f"We address flood prediction using {m} with rainfall and satellite data. "
                 if rng.random() < .2 else "")
        obras.append((titulo[0].upper() + titulo[1:] + f" {i}",
                      f"10.{1000 + i % 9000}/w{i}" if rng.random() > .12 else "",
                      int(rng.integers(1995, 2026)), frase + " ".join(rng.choice(vocab, 150)),
                      f"{t}; {m}; {rng.choice(vocab)}", int(rng.pareto(1.1) * 4)))
    escolha = np.concatenate([np.arange(n_obras), rng.integers(0, n_obras, total - n_obras)])
    rng.shuffle(escolha)
    arquivos = list(BASES_ESPERADAS.items())
    pesos = np.array([.3, .03, .3, .15, .03, .15, .02, .02])
    destino = rng.choice(len(arquivos), size=total, p=pesos / pesos.sum())
    for k, (arq, (_rot, tipo)) in enumerate(arquivos):
        cols = COLUNAS[tipo] if tipo != "ieee" else {**COLUNAS["ieee"], "title": "Title", "citations": "Citations"}
        linhas = []
        for j in escolha[destino == k]:
            t, d, a, r, kw, c = obras[j]
            linha = {"title": t, "year": a, "abstract": r, "keywords": kw, "citations": c, "doi": d,
                     "source": "Journal"}
            linhas.append({cols[x]: v for x, v in linha.items() if cols.get(x)})
        pd.DataFrame(linhas, columns=[v for v in cols.values() if v]).to_csv(os.path.join(pasta, arq), index=False)
    return pasta

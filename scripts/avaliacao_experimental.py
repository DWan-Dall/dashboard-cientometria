#!/usr/bin/env python3
"""Avaliação experimental do pipeline (deduplicação, reprodutibilidade, sensibilidade, desempenho e
consistência analítica). Grava JSON + Markdown em --saida.

    python scripts/avaliacao_experimental.py --saida docs/avaliacao            # tudo, dados controlados/sintéticos
    python scripts/avaliacao_experimental.py --so dedup sensibilidade
    python scripts/avaliacao_experimental.py --dados /caminho/exportacoes --so sensibilidade desempenho_real

Sem --dados, usa o conjunto CONTROLADO anotado (tests/conjunto_controlado.py) e o gerador SINTÉTICO
(tests/sinteticos.py). Esses resultados medem o comportamento das regras em casos conhecidos; NÃO
comprovam a reprodução do artigo nem substituem a execução sobre as 16.845 entradas reais.

Nenhuma etapa ajusta parâmetros: as medidas descrevem o que o método faz. Divergências são achados
(docs/AUDITORIA.md), não alvos de calibração.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import platform
import subprocess
import sys
import tempfile
import time

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from cientometria import Config, executar, ler_pasta  # noqa: E402
from cientometria.avaliacao import (estabilidade_ranking, grupos_deduplicacao, indice_rand_ajustado,  # noqa: E402
                                    metricas_pares)
from cientometria.versao import APP_VERSAO  # noqa: E402

MODOS = ["original", "variante_exclusao", "corrigida"]
CAMPOS = ["title", "year", "citations", "abstract"]


def _r(x, n=3):
    return round(float(x), n)


# ======================================================================= 1. deduplicação e mapeamento
def _verdade(gab: pd.DataFrame, bruto: pd.DataFrame) -> pd.DataFrame:
    idx = pd.MultiIndex.from_arrays([bruto["arquivo_origem"].astype(str), bruto["linha_origem"].astype(int)])
    g = gab.set_index(["arquivo", "linha"]).reindex(idx)
    g.index = bruto.index
    return g


def _campo_ok(campo, lido, esperado) -> bool:
    if campo in ("year", "citations"):
        try:
            return int(float(lido)) == int(esperado)
        except (TypeError, ValueError):
            return False
    return str(lido).strip() == str(esperado).strip() and str(lido) not in ("Unknown", "nan", "")


def dedup(saida: dict):
    from cientometria.consolidacao import correspondencias_duvidosas
    from tests.conjunto_controlado import gerar
    pasta = tempfile.mkdtemp(prefix="controlado_")
    gab = gerar(pasta)
    out = {"registros": len(gab), "obras": int(gab["obra"].nunique()),
           "por_categoria": gab.groupby("categoria").size().to_dict(), "modos": {}}
    for modo in MODOS:
        t0 = time.perf_counter()
        res = executar(ler_pasta(pasta), Config.do_modo(modo))
        seg = time.perf_counter() - t0
        v = _verdade(gab, res.bruto)
        rep = grupos_deduplicacao(res)
        geral = metricas_pares(v["obra"], rep)
        cat = {}
        for c, idx in v.groupby("categoria").groups.items():
            m = metricas_pares(v.loc[idx, "obra"], rep.loc[idx])
            cat[c] = {"registros": len(idx), "pares_verdadeiros": m["pares_verdadeiros"], "vp": m["vp"],
                      "fp": m["fp"], "fn": m["fn"], "revocacao": _r(m["revocacao"]), "precisao": _r(m["precisao"]),
                      "registros_descartados": m["registros_descartados"]}
        campos = {}
        for base, d in v.groupby("base"):
            lin = res.bruto.loc[d.index]
            campos[base] = {f: _r(np.mean([_campo_ok(f, a, b) for a, b in zip(lin[f], d[f"v_{f}"])]))
                            if f != "citations" or base != "scielo" else None for f in CAMPOS}
        # lista de pares duvidosos do sistema (para revisão humana) contra o gabarito
        cons = res.consolidado
        vc = v.loc[cons.index, "obra"].reset_index(drop=True)
        duv = correspondencias_duvidosas(cons)
        restantes = metricas_pares(vc, pd.Series(range(len(vc))))["pares_verdadeiros"]
        acertos = int(sum(vc.iloc[int(a)] == vc.iloc[int(b)] for a, b in zip(duv["id_a"], duv["id_b"])))
        out["modos"][modo] = {
            "tempo_s": _r(seg), "geral": {k: (_r(x) if isinstance(x, float) else x) for k, x in geral.items()},
            "por_categoria": cat, "mapeamento_campos": campos,
            "pares_para_revisao": {"sugeridos": int(len(duv)), "corretos": acertos,
                                   "duplicatas_que_restaram": int(restantes),
                                   "precisao": _r(acertos / len(duv)) if len(duv) else None,
                                   "revocacao": _r(acertos / restantes) if restantes else None},
        }
    saida["dedup"] = out


# ======================================================================= 2. reprodutibilidade
_RUNNER = r'''
import hashlib, json, pathlib, sys
sys.path.insert(0, sys.argv[1])
from cientometria import Config
from cientometria.projetos import Projeto
from tests.sinteticos import gerar
raiz, dados = pathlib.Path(sys.argv[2]), gerar(sys.argv[3])
p = Projeto.criar("Reprodutibilidade", "", raiz=str(raiz))
for f in sorted(pathlib.Path(dados).glob("*.csv")):
    p.importar(str(f))
r = p.executar(Config.original(), n_sensibilidade=200)
pasta = p.pasta_execucao(r["id"])
arq = {str(f.relative_to(pasta)): hashlib.sha256(f.read_bytes()).hexdigest()
       for f in sorted(pasta.rglob("*")) if f.is_file()}
man = json.loads((pasta / "manifesto.json").read_text(encoding="utf-8"))
import pandas as pd
c = pd.read_csv(pasta / "corpus.csv")
conteudo = {}
cap = pasta / "relatorios" / "figuras_capitulo" / "mapa_tematico.csv"
for f in sorted((pasta / "bibliometria").glob("*.csv")) + ([cap] if cap.exists() else []):
    try:
        t = pd.read_csv(f)
    except Exception:
        continue
    # texto derivado da ordem dos termos (rótulo e lista de termos principais)
    t = t.drop(columns=[x for x in t.columns if x in ("rotulo", "termos", "termos principais") or x.startswith("rótulo")])
    conteudo["cap_" + f.name if f == cap else f.name] = hashlib.sha256(t.sort_values(list(t.columns)).to_csv(index=False).encode()).hexdigest()
print(json.dumps({"conteudo_bibliometria": conteudo, "id": r["id"], "arquivos": arq, "contagens": man["contagens"], "estratos": man["estratos"],
                  "hash_corpus": man.get("hash_corpus") or man.get("corpus_sha256"),
                  "ranking": [[str(a), round(float(b), 9)] for a, b in zip(c["title"], c["score_final_100"])]}))
'''


def _executar_limpo(semente_hash: str, tz: str) -> dict:
    raiz = tempfile.mkdtemp(prefix=f"repro_{semente_hash}_")
    dados = tempfile.mkdtemp(prefix="dados_")
    env = {**os.environ, "PYTHONHASHSEED": semente_hash, "TZ": tz, "MPLBACKEND": "Agg",
           "CIENTOMETRIA_PROJETOS": raiz}
    out = subprocess.run([sys.executable, "-c", _RUNNER, str(RAIZ), raiz, dados], capture_output=True,
                         text=True, env=env, cwd=tempfile.mkdtemp(), check=True).stdout
    return json.loads(out.strip().splitlines()[-1])


def reprodutibilidade(saida: dict):
    a = _executar_limpo("0", "UTC")
    b = _executar_limpo("4242", "America/Sao_Paulo")
    nomes = sorted(set(a["arquivos"]) | set(b["arquivos"]))
    iguais = [n for n in nomes if a["arquivos"].get(n) == b["arquivos"].get(n)]
    difs = [n for n in nomes if n not in iguais]
    explica = {}
    for n in difs:
        nome = n.rsplit("/", 1)[-1].removeprefix("bib_")
        if n.startswith("relatorios/figuras_capitulo/"):
            nome = "cap_" + nome
        if nome in a["conteudo_bibliometria"] and a["conteudo_bibliometria"][nome] == b["conteudo_bibliometria"].get(nome):
            explica[n] = ("mesmo conteúdo (mesma partição e mesmos números); muda só a ordem de termos empatados "
                          "dentro de um agrupamento e, com ela, o rótulo (3 primeiros termos) — achado 16")
        elif n.endswith((".png", ".pdf")):
            explica[n] = "imagem/PDF: rodapé com o ID da execução (e metadados de data no PDF)"
        elif n.endswith(".xlsx"):
            explica[n] = "planilha: aba de procedência com ID/data da execução e metadados de data do XLSX"
        elif "manifesto" in n or n.endswith((".md", "parametros.json", "procedencia.csv", "procedencia_fontes.csv")):
            explica[n] = "registro de procedência: ID, data/hora e caminhos da execução (por definição únicos)"
        else:
            explica[n] = "VERIFICAR: diferença não esperada"
    saida["reprodutibilidade"] = {
        "execucoes": [{"PYTHONHASHSEED": "0", "TZ": "UTC", "id": a["id"]},
                      {"PYTHONHASHSEED": "4242", "TZ": "America/Sao_Paulo", "id": b["id"]}],
        "contagens_identicas": a["contagens"] == b["contagens"], "estratos_identicos": a["estratos"] == b["estratos"],
        "hash_corpus_identico": a["hash_corpus"] == b["hash_corpus"] and a["hash_corpus"] is not None,
        "ranking_identico": a["ranking"] == b["ranking"], "n_ranking": len(a["ranking"]),
        "arquivos": len(nomes), "arquivos_identicos": len(iguais), "arquivos_diferentes": explica,
        "dados_identicos": sorted(n for n in iguais if n.endswith((".csv", ".json"))),
    }


def mutacoes(saida: dict):
    """Mutação de UMA decisão por vez a partir do modo original: a primeira etapa que muda deve ser a
    etapa que a decisão afeta (isolamento do impacto)."""
    from tests.sinteticos import gerar
    pasta = gerar(tempfile.mkdtemp(prefix="sint_"))
    bases = ler_pasta(pasta)
    o = Config.original()
    casos = {
        "original": (o, "—"),
        "variante_exclusao (modo)": (Config.variante_exclusao(), "exclusão"),
        "corrigida (modo)": (Config.corrigida(), "várias"),
        "mapeamento_tolerante": (o.com(mapeamento_tolerante=True), "leitura"),
        "normalizar_doi": (o.com(normalizar_doi=True), "deduplicação DOI"),
        "manter_sem_doi": (o.com(manter_sem_doi=True), "deduplicação DOI"),
        "sem o termo de exclusão 'dam'": (o.com(exclusao=tuple(t for t in o.exclusao if t != "dam")), "exclusão"),
        "cortes +5": (o.com(cortes=tuple(c + 5 for c in o.cortes)), "estratos"),
        "peso de citações +15%": (o.com(pesos=(o.pesos[0] * 1.15,) + tuple(o.pesos[1:])), "escore/estratos"),
    }
    etapas = ["registros", "apos_doi", "unicos", "candidatos_antes_da_exclusao", "corpus"]
    linhas = []
    ref = None
    for nome, (cfg, alvo) in casos.items():
        r = executar(bases, cfg)
        c = {**{e: r.contagens[e] for e in etapas}, **r.estratos()}
        if ref is None:
            ref = c
        primeira = next((k for k in c if c[k] != ref[k]), "nenhuma")
        linhas.append({"mutacao": nome, "etapa_alvo": alvo, "primeira_etapa_alterada": primeira,
                       **{k: c[k] - ref[k] if nome != "original" else c[k] for k in c}})
    saida["mutacoes"] = linhas


# ======================================================================= 3. sensibilidade
def sensibilidade(saida: dict, dados: str | None, n: int):
    from cientometria.robustez import sensibilidade_pesos
    if dados:
        res = executar(ler_pasta(dados), Config.original())
        origem = f"exportações em {dados}"
    else:
        from tests.sinteticos import gerar
        res = executar(ler_pasta(gerar(tempfile.mkdtemp(prefix="sint_"), n=1500, seed=11)), Config.original())
        origem = "sintético (gerador de tests/sinteticos.py, n=1500, seed=11)"
    t0 = time.perf_counter()
    est = estabilidade_ranking(res, n=n, faixa=.15, ks=(10, 13, 50, 100), n_kendall=min(n, 1000))
    saida["sensibilidade"] = {"origem": origem, "estratos": res.estratos(), "tempo_s": _r(time.perf_counter() - t0, 1),
                              "estabilidade_ranking": est,
                              "nucleo_a": sensibilidade_pesos(res, n=n) if res.estratos()["Núcleo A"] else None}


# ======================================================================= 4. desempenho e consistência
_MEDIR = r'''
import json, resource, sys, time, tempfile
sys.path.insert(0, sys.argv[1])
import os; os.environ["MPLBACKEND"] = "Agg"
from cientometria import Config, executar, ler_pasta, bibliometria
from cientometria.consolidacao import correspondencias_duvidosas
from tests.conjunto_controlado import gerar_escala
t = {}
pasta = sys.argv[2] if not sys.argv[2].isdigit() else gerar_escala(tempfile.mkdtemp(), total=int(sys.argv[2]), seed=5)
t0 = time.perf_counter(); bases = ler_pasta(pasta); t["leitura"] = time.perf_counter() - t0
t0 = time.perf_counter(); res = executar(bases, Config.original()); t["triagem"] = time.perf_counter() - t0
t0 = time.perf_counter(); b = bibliometria.analisar(res.corpus, bruto=res.bruto); t["bibliometria"] = time.perf_counter() - t0
t0 = time.perf_counter(); d = correspondencias_duvidosas(res.consolidado); t["pares_duvidosos"] = time.perf_counter() - t0
from cientometria.consolidacao import chave_titulo_estrita
PARE = {"a", "an", "the", "of", "on", "in", "for", "and", "to", "using", "based", "with"}
def _bloco(t):
    return next((w for w in t.split() if w not in PARE and len(w) > 2), t[:5])
tt = res.consolidado["title"].map(chave_titulo_estrita)
blocos = tt[tt.str.len() > 15].map(_bloco).value_counts()
print(json.dumps({"maior_bloco_revisao": int(blocos.max()) if len(blocos) else 0,
                  "registros_em_blocos_ignorados": int(blocos[blocos > 3000].sum()),
                  "registros": res.contagens["registros"], "unicos": res.contagens["unicos"],
                  "corpus": res.contagens["corpus"], "tempos_s": {k: round(v, 3) for k, v in t.items()},
                  "total_s": round(sum(t.values()), 3),
                  "memoria_pico_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}))
'''


def desempenho(saida: dict, alvos):
    linhas = []
    for alvo in alvos:
        out = subprocess.run([sys.executable, "-c", _MEDIR, str(RAIZ), str(alvo)], capture_output=True, text=True,
                             check=True, env={**os.environ, "MPLBACKEND": "Agg"}).stdout
        linhas.append({"alvo": alvo, **json.loads(out.strip().splitlines()[-1])})
    saida["desempenho"] = {"maquina": {"python": platform.python_version(), "cpu": os.cpu_count(),
                                       "sistema": platform.platform()}, "medidas": linhas}


def consistencia(saida: dict):
    """Recalcula indicadores com implementações de referência independentes sobre o MESMO corpus."""
    import networkx as nx
    from cientometria import bibliometria
    from tests.sinteticos import gerar
    res = executar(ler_pasta(gerar(tempfile.mkdtemp(prefix="sint_"), n=1500, seed=11)), Config.original())
    corpus = res.corpus
    b = bibliometria.analisar(corpus, bruto=res.bruto)
    out = {}
    # (a) produção anual × contagem direta
    pa = b["producao_anual"].set_index("ano")["n_documentos"]
    ref = corpus["year"].dropna().astype(int).value_counts()
    out["producao_anual_igual"] = bool(all(pa.get(a, 0) == ref.get(a, 0) for a in set(pa.index) | set(ref.index)))
    # (b) arestas de coocorrência × contagem independente
    kw = corpus["keywords"].fillna("").astype(str).map(
        lambda s: sorted({x.strip().lower() for x in s.split(";") if x.strip()}))
    freq = pd.Series([t for xs in kw for t in xs]).value_counts()
    manter = set(freq[freq >= 3].index)
    cont = {}
    for xs in kw:
        xs = [x for x in xs if x in manter]
        for i in range(len(xs)):
            for j in range(i + 1, len(xs)):
                cont[(xs[i], xs[j])] = cont.get((xs[i], xs[j]), 0) + 1
    ref_e = {k: v for k, v in cont.items() if v >= 2}
    sis = b["coocorrencia_arestas"]
    sis_e = {tuple(sorted((a, c))): int(w) for a, c, w in zip(sis["termo_1"], sis["termo_2"], sis["peso"])}
    out["arestas_coocorrencia"] = {"sistema": len(sis_e), "referencia": len(ref_e), "iguais": sis_e == ref_e}
    # (c) Louvain do NetworkX sobre o mesmo grafo, mesma semente × partição do sistema
    g = nx.Graph()
    g.add_weighted_edges_from((a, c, w) for (a, c), w in ref_e.items())
    from cientometria.bibliometria import SEMENTE
    com = nx.community.louvain_communities(g, weight="weight", seed=SEMENTE)
    ref_c = {n: i for i, c in enumerate(com) for n in c}
    cl = b["coocorrencia_clusters"].set_index("termo")["cluster"]
    nos = sorted(set(ref_c) & set(cl.index))
    out["louvain"] = {"nos": len(nos), "ari_mesma_semente": _r(indice_rand_ajustado([ref_c[n] for n in nos],
                                                                                     [cl[n] for n in nos]))}
    aris = []
    for s in range(20):
        c2 = nx.community.louvain_communities(g, weight="weight", seed=1000 + s)
        m2 = {n: i for i, c in enumerate(c2) for n in c}
        aris.append(indice_rand_ajustado([ref_c[n] for n in nos], [m2[n] for n in nos]))
    out["louvain"]["ari_outras_20_sementes"] = {"media": _r(np.mean(aris)), "min": _r(min(aris))}
    # (d) Callon: centralidade = soma dos pesos externos; densidade = média dos pesos internos
    mapa = b["coocorrencia_mapa_tematico"].set_index("cluster")
    difs = []
    for k, grupo in b["coocorrencia_clusters"].groupby("cluster"):
        m = set(grupo["termo"])
        ext = sum(w for (a, c), w in ref_e.items() if (a in m) != (c in m))
        intr = [w for (a, c), w in ref_e.items() if a in m and c in m]
        difs.append(abs(mapa.loc[k, "centralidade"] - ext) + abs(mapa.loc[k, "densidade"] - (np.mean(intr) if intr else 0)))
    out["callon_diferenca_maxima"] = _r(max(difs) if difs else 0, 9)
    out["bibliometrix"] = "não executado: R/bibliometrix indisponível neste ambiente"
    saida["consistencia"] = out


# ======================================================================= 6. usuários (SUS)
def resumo_sus(df: pd.DataFrame) -> dict:
    from cientometria.avaliacao import sus_escore
    esc = df[[f"q{i}" for i in range(1, 11)]].apply(lambda r: sus_escore(r.tolist()), axis=1)
    n = len(esc)
    ic = 1.96 * esc.std(ddof=1) / np.sqrt(n) if n > 1 else float("nan")
    extra = {c: _r(df[c].mean(), 2) for c in df.columns if c in {f"q{i}" for i in range(11, 17)}}
    return {"n": n, "sus_media": _r(esc.mean(), 1), "sus_dp": _r(esc.std(ddof=1), 1) if n > 1 else None,
            "ic95": [_r(esc.mean() - ic, 1), _r(esc.mean() + ic, 1)] if n > 1 else None,
            "sus_mediana": _r(esc.median(), 1), "por_participante": [_r(x, 1) for x in esc], "dominio_medias": extra}


# ======================================================================= relatório
def markdown(s: dict) -> str:
    L = [f"# Avaliação experimental — resultados gerados ({s['gerado_em']})", "",
         f"Versão {s['versao']}, Python {platform.python_version()}. Gerado por `scripts/avaliacao_experimental.py`.",
         "", "> Dados CONTROLADOS (anotados à mão) e SINTÉTICOS. Medem o comportamento das regras em casos",
         "> conhecidos; não comprovam a reprodução do artigo nem substituem a execução sobre as exportações reais.", ""]
    if "dedup" in s:
        d = s["dedup"]
        L += ["## 1. Deduplicação (conjunto controlado)", "",
              f"{d['registros']} registros, {d['obras']} obras, 4 bases. Métricas sobre pares de registros.", "",
              "| modo | precisão | revocação | F1 | VP | FP | FN | obras perdidas | descartados |", "|---|---|---|---|---|---|---|---|---|"]
        for m, r in d["modos"].items():
            g = r["geral"]
            L.append(f"| {m} | {g['precisao']} | {g['revocacao']} | {g['f1']} | {g['vp']} | {g['fp']} | {g['fn']} | "
                     f"{g['obras_perdidas']} de {g['obras']} | {g['registros_descartados']} |")
        L += ["", "Por categoria (revocação; FP = fusões indevidas):", "",
              "| categoria | registros | " + " | ".join(d["modos"]) + " |", "|---|---|" + "---|" * len(d["modos"])]
        for c in sorted(next(iter(d["modos"].values()))["por_categoria"]):
            cel = []
            for m in d["modos"]:
                x = d["modos"][m]["por_categoria"][c]
                rev = f"rev {x['revocacao']}" if x["pares_verdadeiros"] else "rev —"
                cel.append(f"{rev} · FP {x['fp']}" + (f" · desc {x['registros_descartados']}"
                                                     if x["registros_descartados"] else ""))
            L.append(f"| {c} | {d['modos'][m]['por_categoria'][c]['registros']} | " + " | ".join(cel) + " |")
        L += ["", "Mapeamento de campos (fração de registros com o valor lido igual ao exportado):", "",
              "| modo | base | " + " | ".join(CAMPOS) + " |", "|---|---|" + "---|" * len(CAMPOS)]
        for m, r in d["modos"].items():
            for b, v in r["mapeamento_campos"].items():
                L.append(f"| {m} | {b} | " + " | ".join("—" if v[f] is None else str(v[f]) for f in CAMPOS) + " |")
        L += ["", "Lista de pares para revisão humana (`correspondencias_duvidosas`) contra o gabarito:", ""]
        for m, r in d["modos"].items():
            p = r["pares_para_revisao"]
            L.append(f"- {m}: restaram {p['duplicatas_que_restaram']} pares duplicados após a deduplicação; a lista sugeriu "
                     f"{p['sugeridos']} pares, {p['corretos']} corretos (precisão {p['precisao']}, revocação {p['revocacao']}).")
        L.append("")
    if "reprodutibilidade" in s:
        r = s["reprodutibilidade"]
        L += ["## 2. Reprodutibilidade", "",
              "Duas execuções do mesmo projeto em processos e pastas limpos, com PYTHONHASHSEED e fuso diferentes.", "",
              f"- contagens idênticas: **{r['contagens_identicas']}**; estratos: **{r['estratos_identicos']}**; "
              f"hash do corpus: **{r['hash_corpus_identico']}**; ranking ({r['n_ranking']} artigos, escore com 9 casas): "
              f"**{r['ranking_identico']}**",
              f"- {r['arquivos_identicos']} de {r['arquivos']} arquivos com SHA-256 idêntico "
              f"(todos os CSV/JSON de dados: {len(r['dados_identicos'])}).", "- Diferentes, e por quê:", ""]
        L += [f"  - `{n}`: {e}" for n, e in r["arquivos_diferentes"].items()]
        L.append("")
    if "mutacoes" in s:
        L += ["### Mutações (uma decisão por vez a partir do modo original)", "",
              "| mutação | etapa alvo | primeira etapa alterada | Δ após DOI | Δ únicos | Δ candidatos | Δ corpus | Δ A | Δ B | Δ P | Δ D |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for x in s["mutacoes"][1:]:
            L.append(f"| {x['mutacao']} | {x['etapa_alvo']} | {x['primeira_etapa_alterada']} | {x['apos_doi']} | {x['unicos']} | "
                     f"{x['candidatos_antes_da_exclusao']} | {x['corpus']} | {x['Núcleo A']} | {x['Núcleo B']} | "
                     f"{x['Periférico']} | {x['Descarte']} |")
        L.append("")
    if "sensibilidade" in s:
        e = s["sensibilidade"]["estabilidade_ranking"]
        L += ["## 3. Sensibilidade do escore (Monte Carlo)", "", f"Origem: {s['sensibilidade']['origem']}; "
              f"estratos {s['sensibilidade']['estratos']}; {e['n']} simulações, cada peso × U(1−{e['faixa']}, 1+{e['faixa']}).", "",
              f"- Spearman com a ordenação original: média {_r(e['spearman']['media'], 4)}, P5 {_r(e['spearman']['p05'], 4)}, "
              f"mín. {_r(e['spearman']['min'], 4)}",
              f"- Kendall tau-b ({e['kendall_tau_b']['n']} simulações): média {_r(e['kendall_tau_b']['media'], 4)}, "
              f"P5 {_r(e['kendall_tau_b']['p05'], 4)}, mín. {_r(e['kendall_tau_b']['min'], 4)}", ""]
        L += ["| Top-k | retenção média | P5 | mín. | simulações com 100% |", "|---|---|---|---|---|"]
        L += [f"| {k} | {_r(v['media'])} | {_r(v['p05'])} | {_r(v['min'])} | {_r(v['fracao_100pct'])} |"
              for k, v in e["retencao_topk"].items()]
        na = s["sensibilidade"].get("nucleo_a")
        if na:
            u = na["uniforme_15"]
            L += ["", f"Núcleo A (k={na['k_referencia']}) com corte fixo: média {_r(u['corte_media'], 2)} permanecem; "
                  f"todos permanecem em {_r(100 * u['corte_todos'], 1)}% das simulações; tamanho do Núcleo A entre "
                  f"{u['tamanho_nucleo_min']} e {u['tamanho_nucleo_max']}. Pelo ranking (top-{na['k_referencia']}): "
                  f"todos em {_r(100 * u['ranking_todos'], 1)}%."]
        L.append("")
    if "desempenho" in s:
        d = s["desempenho"]
        L += ["## 4. Desempenho", "", f"Máquina: {d['maquina']['cpu']} CPU, Python {d['maquina']['python']}. "
              "Dados sintéticos em escala (`gerar_escala`: ~30% de registros repetidos entre bases, ~12% sem DOI, resumos de "
              "~150 palavras); tempo de parede por etapa; memória = pico do processo. A deduplicação do pipeline usa "
              "tabelas de hash (`drop_duplicates`), não comparação O(n²); a lista de pares para revisão usa blocagem.", "",
              "| registros | únicos | corpus | leitura (s) | triagem (s) | bibliometria (s) | pares p/ revisão (s) | total (s) | memória (MB) | maior bloco (revisão) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for x in d["medidas"]:
            t = x["tempos_s"]
            L.append(f"| {x['registros']:,} | {x['unicos']:,} | {x['corpus']:,} | {t['leitura']} | {t['triagem']} | "
                     f"{t['bibliometria']} | {t['pares_duvidosos']} | {x['total_s']} | {x['memoria_pico_mb']} | "
                     f"{x.get('maior_bloco_revisao', '—')} |".replace(",", "."))
        ign = sum(x.get("registros_em_blocos_ignorados", 0) for x in d["medidas"])
        L += ["", f"A lista de pares para revisão ignora blocos com mais de 3.000 títulos (mesma primeira palavra "
              f"significativa); registros em blocos ignorados nestas medidas: {ign}."]
        L.append("")
    if "consistencia" in s:
        c = s["consistencia"]
        L += ["## 5. Consistência analítica (referências independentes, mesmo corpus)", "",
              f"- Produção anual igual à contagem direta por ano: **{c['producao_anual_igual']}**",
              f"- Arestas de coocorrência iguais à contagem independente: **{c['arestas_coocorrencia']['iguais']}** "
              f"({c['arestas_coocorrencia']['sistema']} × {c['arestas_coocorrencia']['referencia']})",
              f"- Louvain (NetworkX, mesma semente) × partição do sistema: ARI = {c['louvain']['ari_mesma_semente']} "
              f"({c['louvain']['nos']} nós); com 20 outras sementes: ARI médio {c['louvain']['ari_outras_20_sementes']['media']}, "
              f"mín. {c['louvain']['ari_outras_20_sementes']['min']}",
              f"- Mapa temático (Callon), diferença máxima entre o sistema e o recálculo: {c['callon_diferenca_maxima']}",
              f"- bibliometrix: {c['bibliometrix']}", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--saida", default="docs/avaliacao")
    ap.add_argument("--so", nargs="*", default=["dedup", "reprodutibilidade", "mutacoes", "sensibilidade",
                                                 "desempenho", "consistencia"])
    ap.add_argument("--dados", help="pasta com as 8 exportações reais (só para sensibilidade/desempenho_real)")
    ap.add_argument("--n", type=int, default=10000, help="simulações de Monte Carlo")
    ap.add_argument("--tamanhos", type=int, nargs="*", default=[1000, 10000, 16845, 50000])
    ap.add_argument("--sus", help="CSV de respostas (q1..q10, opcional q11..q16): só calcula o SUS e sai")
    a = ap.parse_args()
    if a.sus:
        print(json.dumps(resumo_sus(pd.read_csv(a.sus)), ensure_ascii=False, indent=1))
        return
    s = {"versao": APP_VERSAO, "gerado_em": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    for etapa in a.so:
        t0 = time.perf_counter()
        if etapa == "dedup":
            dedup(s)
        elif etapa == "reprodutibilidade":
            reprodutibilidade(s)
        elif etapa == "mutacoes":
            mutacoes(s)
        elif etapa == "sensibilidade":
            sensibilidade(s, a.dados, a.n)
        elif etapa == "desempenho":
            desempenho(s, a.tamanhos)
        elif etapa == "desempenho_real":
            if not a.dados:
                raise SystemExit("--dados é obrigatório para desempenho_real")
            out = subprocess.run([sys.executable, "-c", _MEDIR, str(RAIZ), str(pathlib.Path(a.dados).resolve())],
                                 capture_output=True, text=True, check=True, env={**os.environ, "MPLBACKEND": "Agg"}).stdout
            s["desempenho"] = {"maquina": {"python": platform.python_version(), "cpu": os.cpu_count(),
                                           "sistema": platform.platform()},
                               "medidas": [{"alvo": "exportações reais", **json.loads(out.strip().splitlines()[-1])}]}
        elif etapa == "consistencia":
            consistencia(s)
        print(f"{etapa}: {time.perf_counter() - t0:.1f} s", file=sys.stderr)
    out = pathlib.Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    (out / "resultados.json").write_text(json.dumps(s, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (out / "RESULTADOS.md").write_text(markdown(s), encoding="utf-8")
    print(out / "RESULTADOS.md")


if __name__ == "__main__":
    main()

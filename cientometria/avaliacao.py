"""Medidas para a avaliação experimental (deduplicação, ranking, partições, usabilidade).

Só MEDEM resultados já produzidos pelo pipeline; nenhuma função aqui altera triagem, corpus, escores ou
estratos, e nenhuma deve ser usada para escolher parâmetros que aproximem números do artigo.
"""
from __future__ import annotations

from collections import Counter
from math import comb

import numpy as np
import pandas as pd

from .pipeline import Resultado
from .robustez import _escore_bruto


# ---------------------------------------------------------------- deduplicação
def grupos_deduplicacao(res: Resultado) -> pd.Series:
    """Para cada registro de `res.bruto`, o índice do registro que o representa no consolidado.
    -1 = registro descartado sem representante (ex.: sem DOI quando a receita os descarta).

    Parte do que `pipeline.consolidar` decidiu (o índice de `bruto` é preservado) e só reconstrói a
    cadeia: removido por DOI → primeiro registro com a mesma chave de DOI; removido por título → registro
    do consolidado com o mesmo título normalizado."""
    bruto = res.bruto
    mantidos = set(res.consolidado.index)
    chave = bruto["doi_chave"].astype(str)
    com_doi = chave != ""
    primeiro_doi = bruto[com_doi].reset_index().drop_duplicates("doi_chave").set_index("doi_chave")["index"]
    por_titulo = res.consolidado.reset_index().drop_duplicates("title_normalized").set_index("title_normalized")["index"]
    sem_doi_descartado = ~com_doi & (not res.cfg.manter_sem_doi)

    def rep(i, profundidade=0):
        if i in mantidos:
            return i
        if profundidade > 3 or sem_doi_descartado.loc[i]:
            return -1
        if com_doi.loc[i] and primeiro_doi.loc[chave.loc[i]] != i:
            return rep(int(primeiro_doi.loc[chave.loc[i]]), profundidade + 1)
        t = bruto.at[i, "title_normalized"]
        return int(por_titulo.loc[t]) if t in por_titulo.index else -1

    return pd.Series({i: rep(i) for i in bruto.index}, dtype=int)


def _pares(rotulos) -> int:
    return sum(comb(n, 2) for n in Counter(rotulos).values())


def metricas_pares(verdade: pd.Series, previsto: pd.Series) -> dict:
    """Precisão, revocação e F1 sobre PARES de registros (mesma obra × agrupados juntos).
    `verdade`: obra de cada registro; `previsto`: representante (-1 = descartado, conta como sozinho)."""
    v = verdade.astype(str)
    p = previsto.copy().astype(object)
    sozinhos = p == -1
    p[sozinhos] = [f"descartado:{i}" for i in p.index[sozinhos]]
    tp = _pares(zip(v, p.astype(str)))
    prev, real = _pares(p.astype(str)), _pares(v)
    prec = tp / prev if prev else 1.0
    rev = tp / real if real else 1.0
    f1 = 2 * prec * rev / (prec + rev) if prec + rev else 0.0
    obras = v.groupby(v).apply(lambda s: bool((previsto.loc[s.index] != -1).any()))
    return {"pares_verdadeiros": real, "pares_previstos": prev, "vp": tp, "fp": prev - tp, "fn": real - tp,
            "precisao": prec, "revocacao": rev, "f1": f1, "obras": int(len(obras)),
            "obras_perdidas": int((~obras).sum()), "registros_descartados": int(sozinhos.sum())}


# ---------------------------------------------------------------- ranking
def _postos(x: np.ndarray) -> np.ndarray:
    return pd.Series(x).rank(method="average").to_numpy()


def spearman(a, b) -> float:
    ra, rb = _postos(np.asarray(a, float)), _postos(np.asarray(b, float))
    return float(np.corrcoef(ra, rb)[0, 1])


def kendall_tau_b(a, b) -> float:
    """Tau-b de Kendall (trata empates), O(n²) vetorizado em blocos."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = len(a)
    conc = disc = ta = tb = 0
    for i0 in range(0, n, 512):
        da = np.sign(a[i0:i0 + 512, None] - a[None, :])
        db = np.sign(b[i0:i0 + 512, None] - b[None, :])
        mask = np.arange(i0, min(i0 + 512, n))[:, None] < np.arange(n)[None, :]
        s = (da * db)[mask]
        conc += int((s > 0).sum())
        disc += int((s < 0).sum())
        ta += int(((da == 0) & (db != 0))[mask].sum())
        tb += int(((db == 0) & (da != 0))[mask].sum())
    den = np.sqrt((conc + disc + ta) * (conc + disc + tb))
    return float((conc - disc) / den) if den else 1.0


def estabilidade_ranking(res: Resultado, n: int = 10000, faixa: float = .15, ks=(10, 50, 100),
                         n_kendall: int = 1000, seed: int = 42) -> dict:
    """Perturba cada peso do escore em ±`faixa` (uniforme, independente) e mede, contra a ordenação
    original: correlação de Spearman (todas as simulações), tau-b de Kendall (as `n_kendall` primeiras) e
    retenção do Top-k (fração dos k primeiros originais que continuam entre os k primeiros).
    Usa o escore não arredondado, como `robustez.sensibilidade_pesos`."""
    c = res.corpus.reset_index(drop=True)
    if len(c) < 3:
        return {"n": 0}
    base = np.asarray(res.cfg.pesos, float)
    s0 = _escore_bruto(c, base)
    ordem0 = np.argsort(-s0, kind="stable")
    ks = [k for k in ks if k <= len(c)]
    top0 = {k: set(ordem0[:k]) for k in ks}
    rng = np.random.default_rng(seed)
    sp, kd, ret = [], [], {k: [] for k in ks}
    for i in range(n):
        s = _escore_bruto(c, base * (1 + rng.uniform(-faixa, faixa, len(base))))
        sp.append(spearman(s0, s))
        if i < n_kendall:
            kd.append(kendall_tau_b(s0, s))
        o = np.argsort(-s, kind="stable")
        for k in ks:
            ret[k].append(len(top0[k] & set(o[:k])) / k)

    def resumo(x):
        x = np.asarray(x)
        return {"media": float(x.mean()), "p05": float(np.quantile(x, .05)), "min": float(x.min())}

    return {"n": n, "faixa": faixa, "seed": seed, "n_corpus": int(len(c)), "spearman": resumo(sp),
            "kendall_tau_b": {**resumo(kd), "n": len(kd)},
            "retencao_topk": {str(k): {**resumo(v), "fracao_100pct": float(np.mean(np.asarray(v) == 1))}
                              for k, v in ret.items()}}


# ---------------------------------------------------------------- partições
def indice_rand_ajustado(a, b) -> float:
    """ARI entre duas partições (mesmos itens, rótulos arbitrários)."""
    a, b = list(a), list(b)
    n = len(a)
    cont = Counter(zip(a, b))
    soma = sum(comb(v, 2) for v in cont.values())
    sa = sum(comb(v, 2) for v in Counter(a).values())
    sb = sum(comb(v, 2) for v in Counter(b).values())
    esperado = sa * sb / comb(n, 2) if n > 1 else 0
    maximo = (sa + sb) / 2
    return float((soma - esperado) / (maximo - esperado)) if maximo != esperado else 1.0


# ---------------------------------------------------------------- usabilidade
def sus_escore(respostas) -> float:
    """System Usability Scale (Brooke, 1996): 10 itens de 1 a 5. Ímpares: r-1; pares: 5-r; soma × 2,5."""
    r = [int(x) for x in respostas]
    if len(r) != 10 or not all(1 <= x <= 5 for x in r):
        raise ValueError("SUS exige 10 respostas entre 1 e 5")
    return 2.5 * sum((x - 1) if i % 2 == 0 else (5 - x) for i, x in enumerate(r))

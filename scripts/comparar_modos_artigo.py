"""Comparação original × variante × corrigida sobre as mesmas exportações (docs/AUDITORIA.md §8.1).

Uso (na pasta do repositório, com o ambiente virtual ativado):
    python scripts/comparar_modos_artigo.py PASTA_DAS_EXPORTACOES [exemplos/referencias_dias2025.csv]

A pasta deve conter só as exportações, com os nomes originais (o modo original usa os nomes para a ordem
canônica). referencias (opcional): CSV com colunas id,titulo. N_SORTEIOS (variável de ambiente, padrão
10000) controla a análise de sensibilidade.

Imprime só agregados, posições no ranking e DOIs/títulos do topo; nada das exportações brutas. Não altera
nada: usa as mesmas funções da interface (carregar_fontes, executar, validacao, robustez).
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # roda a partir da raiz do repositório

from cientometria import Config, carregar_fontes, executar, robustez
from cientometria.consolidacao import normalizar_doi
from cientometria.validacao import _nt, ler_referencias, validar_referencias

EXTENSOES = {".csv", ".xlsx", ".txt", ".tsv"}


def ranking(r):
    c = r.corpus.sort_values("score_final_100", ascending=False).reset_index(drop=True)
    return c.assign(posicao=c.index + 1, _doi=c["doi"].map(normalizar_doi))


def principal(argv):
    pasta = Path(argv[1])
    refs = ler_referencias(argv[2]) if len(argv) > 2 else None
    arquivos = sorted(str(p) for p in pasta.iterdir() if p.suffix.lower() in EXTENSOES)
    n = int(os.environ.get("N_SORTEIOS", "10000"))

    res = {}
    for nome in ("original", "variante_exclusao", "corrigida"):
        cfg = getattr(Config, nome)()
        bases, _ = carregar_fontes(arquivos, cfg)
        res[nome] = executar(bases, cfg)

    print("== 1. Fluxo por modo")
    for nome, r in res.items():
        print(nome, r.cfg.metodo_versao, r.contagens, r.estratos())

    print("\n== 2. Obras do corpus por base (corpus só de uma base = exclusiva)")
    for nome, r in res.items():
        c = r.corpus
        col = "bases_encontradas" if "bases_encontradas" in c else "source_db"
        so = c[col].astype(str)
        print(nome, {
            "com IEEE": int(so.str.contains("IEEE").sum()),
            "só IEEE": int((so == "IEEE Xplore").sum()),
            "com SciELO": int(so.str.contains("SciELO").sum()),
            "só SciELO": int((so.str.startswith("SciELO") & ~so.str.contains(";")).sum()),
            "sem DOI": int((c["doi"].map(normalizar_doi) == "").sum()),
        })

    print("\n== 3. Os 13 do Núcleo A original no ranking da corrigida")
    ro, rc = ranking(res["original"]), ranking(res["corrigida"])
    pos = dict(zip(rc["_doi"], rc["posicao"]))
    esc = dict(zip(rc["_doi"], rc["score_final_100"].round(2)))
    for _, linha in ro[ro["fascia"] == "Núcleo A"].iterrows():
        print(f"  orig {linha.posicao:>2} -> corrigida {pos.get(linha._doi, 'fora do corpus')!s:>5}  "
              f"escore {esc.get(linha._doi, '-')}  {linha['doi']}  {str(linha['title'])[:70]}")
    print("  Topo 13 da corrigida:")
    for _, linha in rc.head(13).iterrows():
        print(f"   {linha.posicao:>2}  {linha['score_final_100']:.2f}  {linha['doi']}  {str(linha['title'])[:70]}")

    if refs:
        print("\n== 4. Referências (limiar 90) com posição no ranking")
        tn = {k: _nt(t) for k, t in refs.items()}
        for nome in ("original", "corrigida"):
            v = validar_referencias(refs, res[nome])
            rk = ranking(res[nome])
            p = dict(zip(rk["title"].map(_nt), rk["posicao"]))
            v["posicao"] = [p.get(tn[k], "") for k in v["ref"]]
            print(nome, "recuperadas", (v.recuperada == "sim").sum(), "| no corpus", (v.no_corpus == "sim").sum(),
                  "| top100", sum(1 for x in v.posicao if x != "" and int(x) <= 100))
            print(v.to_string(index=False))

    print(f"\n== 5. Sensibilidade dos pesos, {n} sorteios, seed 42")
    for nome in ("original", "corrigida"):
        print(nome)
        print(robustez.sensibilidade_pesos(res[nome], n=n, seed=42))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    principal(sys.argv)

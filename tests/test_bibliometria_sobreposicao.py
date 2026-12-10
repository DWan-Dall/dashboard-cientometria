"""Sobreposição entre bases: combinações EXATAS (cada obra em uma só combinação) e totais por base.
Análise descritiva sobre os registros brutos; não altera triagem, corpus nem estratos."""
import pandas as pd

from cientometria import graficos
from cientometria.consolidacao import sobreposicao


def _bruto():
    linhas = []
    for i, bases in enumerate([["Lens"], ["Lens"], ["Lens", "Scopus"], ["Scopus"], ["Lens", "Scopus", "IEEE"]]):
        linhas += [{"doi": f"10.1/{i}", "title": f"titulo {i}", "source_db": b} for b in bases]
    return pd.DataFrame(linhas)


def test_combinacoes_exatas_somam_o_total_sem_dupla_contagem():
    so = sobreposicao(_bruto())
    c = so["combinacoes"].set_index("combinacao")
    assert c["n_obras"].sum() == 5 and abs(c["pct_obras"].sum() - 100) < 0.05
    assert c.loc["Lens", "n_obras"] == 2 and c.loc["Lens + Scopus", "n_obras"] == 1
    assert c.loc["IEEE + Lens + Scopus", "n_bases"] == 3
    b = so["por_base"].set_index("base")
    assert (b.loc["Lens", "n_obras"], b.loc["Lens", "exclusivas"], b.loc["Lens", "compartilhadas"]) == (4, 2, 2)
    assert b.loc["Lens", "pct_do_total"] == 80.0
    # coerente com a distribuição por número de bases já existente
    dist = so["por_numero_de_bases"].set_index("n_bases")["n_obras"]
    assert c.groupby("n_bases")["n_obras"].sum().to_dict() == dist.to_dict()


def test_grafico_upset_gerado(tmp_path):
    so = sobreposicao(_bruto())
    arq = graficos.upset_bases(so["por_base"], so["combinacoes"], tmp_path / "u.png")
    assert arq and (tmp_path / "u.png").stat().st_size > 1000
    assert graficos.upset_bases(None, None, tmp_path / "v.png") is None

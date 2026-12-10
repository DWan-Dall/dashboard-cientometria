"""Listagem dos removidos na deduplicação (triagem rápida): só classifica o que `consolidar` já
decidiu; as quantidades precisam bater com as contagens do fluxo em todos os modos.
Dados sintéticos: não comprovam a reprodução do artigo."""
import pytest

from cientometria import Config, executar, ler_pasta
from cientometria.diagnostico import removidos_na_deduplicacao
from cientometria.saida import resumo
from .sinteticos import gerar


@pytest.fixture(scope="module")
def pasta(tmp_path_factory):
    return gerar(str(tmp_path_factory.mktemp("rm")))


@pytest.mark.parametrize("modo", ["original", "variante_exclusao", "corrigida"])
def test_removidos_batem_com_as_contagens(pasta, modo):
    res = executar(ler_pasta(pasta), Config.do_modo(modo))
    d = removidos_na_deduplicacao(res, limite=None)
    assert d["consistente"]
    assert len(d["doi_removed"]) == res.contagens["removidos_etapa_doi"]
    assert len(d["title_removed"]) == res.contagens["removidos_titulo"]
    assert sum(d["por_motivo"].values()) == res.contagens["removidos_total"]
    removidos = {(r["source_file"], r["linha"]) for r in d["doi_removed"] + d["title_removed"]}
    mantidos = set(zip(res.consolidado["arquivo_origem"].astype(str), res.consolidado["linha_origem"].astype(str)))
    assert not removidos & mantidos
    if res.cfg.manter_sem_doi:
        assert not any(r["motivo"].startswith("sem DOI") for r in d["doi_removed"])


def test_resumo_traz_removidos_limitados_e_graficos_embutidos(pasta):
    res = executar(ler_pasta(pasta), Config.original())
    r = resumo(res, n_sensibilidade=0, graficos=True)
    assert len(r["dedup_removed"]["doi_removed"]) == min(1000, res.contagens["removidos_etapa_doi"])
    assert r["dedup_removed"]["counts"]["title_removed"] == res.contagens["removidos_titulo"]
    for k in ("flow", "core_distribution", "score_histogram"):
        assert r["plot_urls"][k].startswith("data:image/png;base64,")
    assert "flow" not in resumo(res, n_sensibilidade=0)["plot_urls"]

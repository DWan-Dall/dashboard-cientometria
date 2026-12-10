"""Medidas da avaliação experimental (cientometria.avaliacao) e conjunto controlado de deduplicação.
Dados controlados/sintéticos: medem as regras em casos conhecidos; não comprovam a reprodução do artigo."""
import pandas as pd
import pytest

from cientometria import Config, executar, ler_pasta
from cientometria.avaliacao import (grupos_deduplicacao, indice_rand_ajustado, kendall_tau_b, metricas_pares,
                                    spearman, sus_escore)
from .conjunto_controlado import gerar


def test_correlacoes_e_ari_em_casos_conhecidos():
    assert spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1)
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1)
    # tau-b com um par discordante em 4 itens: (5 - 1) / 6
    assert kendall_tau_b([1, 2, 3, 4], [1, 2, 4, 3]) == pytest.approx(4 / 6)
    assert indice_rand_ajustado([0, 0, 1, 1], ["a", "a", "b", "b"]) == pytest.approx(1)
    assert indice_rand_ajustado([0, 0, 1, 1], [0, 1, 0, 1]) < 0


def test_sus_exemplo_de_brooke():
    assert sus_escore([5, 1] * 5) == 100
    assert sus_escore([3] * 10) == 50
    with pytest.raises(ValueError):
        sus_escore([3] * 9)


def test_metricas_pares_conta_descartados_como_perda():
    verdade = pd.Series(["A", "A", "B", "C", "C"])
    previsto = pd.Series([0, 0, 2, 3, -1])      # C perdeu um registro (descartado), sem fusão indevida
    m = metricas_pares(verdade, previsto)
    assert (m["vp"], m["fp"], m["fn"]) == (1, 0, 1)
    assert m["obras_perdidas"] == 0 and m["registros_descartados"] == 1


@pytest.fixture(scope="module")
def controlado(tmp_path_factory):
    pasta = str(tmp_path_factory.mktemp("ctl"))
    return pasta, gerar(pasta)


@pytest.mark.parametrize("modo", ["original", "corrigida"])
def test_grupos_reconstroem_a_deduplicacao(controlado, modo):
    pasta, gab = controlado
    res = executar(ler_pasta(pasta), Config.do_modo(modo))
    rep = grupos_deduplicacao(res)
    assert set(rep[rep >= 0]) == set(res.consolidado.index)          # todo representante está no consolidado
    assert int((rep == -1).sum()) == (res.contagens["sem_doi"] if not res.cfg.manter_sem_doi else 0)
    idx = pd.MultiIndex.from_arrays([res.bruto["arquivo_origem"], res.bruto["linha_origem"].astype(int)])
    assert gab.set_index(["arquivo", "linha"]).reindex(idx)["obra"].notna().all()   # gabarito cobre tudo

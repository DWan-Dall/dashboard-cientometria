"""Termos editáveis nas execuções de projeto: a interface lê a receita do modo (ação 'receita', só leitura)
e, se a pessoa editar, envia `terms`; o pacote Python converte em Config e marca a execução como
personalizada. Sem edição, nada muda (a receita volta idêntica)."""
import pytest

from cientometria.api import despachar
from cientometria.config import Config
from cientometria.parametros import config_de_parametros


@pytest.mark.parametrize("modo", ["original", "variante_exclusao", "corrigida"])
def test_receita_devolvida_sem_edicao_nao_personaliza(modo):
    r = despachar("receita", {"modo": modo})["params"]
    assert r["modo"] == modo
    cfg = config_de_parametros({"modo": modo, "terms": r["terms"]})
    assert cfg.nucleo == Config.do_modo(modo).nucleo
    assert cfg.exclusao == Config.do_modo(modo).exclusao
    assert not cfg.alteracoes_em_relacao_a_receita()


def test_termos_editados_personalizam_e_ficam_registrados():
    r = despachar("receita", {"modo": "original"})["params"]["terms"]
    novos = dict(r, topic1=["drought", "seca"], exclude=["drought insurance"])
    cfg = config_de_parametros({"modo": "original", "terms": novos})
    assert cfg.nucleo["flood_prediction"] == ["drought", "seca"]
    assert cfg.exclusao == ("drought insurance",)
    assert cfg.alteracoes_em_relacao_a_receita()


def test_receita_recusa_modo_desconhecido():
    with pytest.raises(ValueError):
        despachar("receita", {"modo": "xx"})

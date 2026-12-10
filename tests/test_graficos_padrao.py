"""Padrão de publicação dos gráficos: todos levam o rodapé "Fonte" (nome e versão da ferramenta e ID da
execução) e saem em 300 dpi. Só apresentação; dados SINTÉTICOS."""
import pathlib

import pytest
from PIL import Image

from cientometria import Config, graficos
from cientometria.figuras_capitulo import fonte
from cientometria.projetos import Projeto
from cientometria.versao import APP_NOME, APP_VERSAO
from .sinteticos import gerar


def test_rodape_usa_fonte_da_execucao_e_restaura():
    assert graficos._FONTE[0] == fonte()
    with graficos._com_fonte("abc123"):
        assert graficos._FONTE[0] == f"Fonte: Elaborado pelos autores com {APP_NOME} {APP_VERSAO}, execução abc123."
    assert graficos._FONTE[0] == fonte()


@pytest.fixture(scope="module")
def pasta_graficos(tmp_path_factory):
    dados = gerar(str(tmp_path_factory.mktemp("dados")))
    p = Projeto.criar("Graficos", raiz=tmp_path_factory.mktemp("raiz"))
    for f in sorted(pathlib.Path(dados).glob("*.csv")):
        p.importar(f)
    r = p.executar(Config.original(), n_sensibilidade=0)
    return next(x for x in (p.pasta / "execucoes").iterdir() if x.name.endswith(r["id"])) / "graficos"


def test_todos_os_graficos_tem_rodape_e_300_dpi(pasta_graficos):
    pngs = sorted(pasta_graficos.glob("*.png"))
    assert len(pngs) >= 8
    for f in pngs:
        im = Image.open(f)
        assert round(im.info["dpi"][0]) == 300, f.name
        cinza = im.convert("L")
        w, h = cinza.size
        faixa = cinza.crop((0, int(h * 0.94), int(w * 0.5), h))   # canto inferior esquerdo: rodapé
        assert faixa.getextrema()[0] < 160, f"sem rodapé em {f.name}"

"""Procedência nas exportações: a planilha e os CSVs trazem ferramenta, versão, modo, hashes e fontes
com SHA-256, lidos do manifesto. Texto livre (rótulo/observações) sai neutralizado contra fórmulas.
Dados SINTÉTICOS; não comprovam a reprodução do artigo."""
import json
import pathlib

import pandas as pd
import pytest
from openpyxl import load_workbook

from cientometria import Config
from cientometria.projetos import Projeto
from cientometria.versao import APP_NOME, APP_VERSAO
from .sinteticos import gerar


@pytest.fixture(scope="module")
def execucao(tmp_path_factory):
    dados = gerar(str(tmp_path_factory.mktemp("dados")))
    p = Projeto.criar("Procedencia", raiz=tmp_path_factory.mktemp("raiz"))
    for f in sorted(pathlib.Path(dados).glob("*.csv")):
        p.importar(f)
    r = p.executar(Config.original(), rotulo="=1+1", observacoes="@SOMA(A1)", n_sensibilidade=0)
    pasta = next(x for x in (p.pasta / "execucoes").iterdir() if x.name.endswith(r["id"]))
    return pasta, json.loads((pasta / "manifesto.json").read_text(encoding="utf-8"))


def test_planilha_comeca_pela_procedencia(execucao):
    pasta, man = execucao
    wb = load_workbook(pasta / "relatorios" / "resultados.xlsx")
    assert wb.sheetnames[:3] == ["procedencia", "procedencia_fontes", "corpus"]
    proc = pd.read_excel(pasta / "relatorios" / "resultados.xlsx", sheet_name="procedencia").set_index("campo")["valor"]
    assert proc["ferramenta"] == f"{APP_NOME} {APP_VERSAO}"
    assert proc["execucao_id"] == man["id"]
    assert proc["hash_corpus_sha256"] == man["hash_corpus"]
    assert proc["impressao_digital_entrada_sha256"] == man["impressao_digital_entrada"]
    assert proc["versao_metodo"] == man["versao_metodo"]
    fontes = pd.read_excel(pasta / "relatorios" / "resultados.xlsx", sheet_name="procedencia_fontes")
    assert list(fontes["sha256"]) == [f["sha256"] for f in man["fontes"]]


def test_texto_livre_neutralizado_contra_formulas(execucao):
    pasta, _ = execucao
    csv = pd.read_csv(pasta / "relatorios" / "csv" / "procedencia.csv").set_index("campo")["valor"]
    assert csv["rotulo"] == "'=1+1" and csv["observacoes"] == "'@SOMA(A1)"
    wb = load_workbook(pasta / "relatorios" / "resultados.xlsx")
    # XLSX: conteúdo preservado, mas gravado como TEXTO (nunca como fórmula)
    celulas = [c for linha in wb["procedencia"].iter_rows() for c in linha]
    assert all(c.data_type != "f" for c in celulas)
    rot = next(c for c in celulas if c.value == "=1+1")
    assert rot.data_type == "s"

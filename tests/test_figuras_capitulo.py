"""Figuras/tabelas no formato do capítulo e normalização opcional de palavras-chave.

Garantias testadas (dados SINTÉTICOS; não comprovam a reprodução do artigo):
(i) o modo original dá as mesmas contagens, estratos, hash do corpus e impressão digital com as
    novas saídas e com a normalização ligada ou desligada;
(ii) normalização desligada (padrão) não muda nenhuma saída bibliométrica;
(iii) figuras (PNG 300 dpi) e tabelas (CSV, XLSX, relatório, parametros.json) são geradas."""
import json
import pathlib

import pandas as pd
import pytest
from PIL import Image

from cientometria import Config, bibliometria, executar, figuras_capitulo, ler_pasta
from cientometria.manifesto import hash_tabela
from cientometria.projetos import Projeto
from .sinteticos import gerar


@pytest.fixture(scope="module")
def pasta_dados(tmp_path_factory):
    return gerar(str(tmp_path_factory.mktemp("dados")))


@pytest.fixture(scope="module")
def execucoes(pasta_dados, tmp_path_factory):
    p = Projeto.criar("Figuras", raiz=tmp_path_factory.mktemp("raiz"))
    for f in sorted(pathlib.Path(pasta_dados).glob("*.csv")):
        p.importar(f)
    sem = p.executar(Config.original(), n_sensibilidade=0)
    com = p.executar(Config.original(), n_sensibilidade=0, normalizar_palavras_chave=True)
    return p, sem, com


# ---------------------------------------------------------------- (i) método intocado
def test_modo_original_mesmos_numeros_e_hash(pasta_dados, execucoes):
    _, sem, com = execucoes
    ref = executar(ler_pasta(pasta_dados), Config.original())
    for r in (sem, com):
        m = r["manifesto"]
        assert m["contagens"] == ref.contagens
        assert m["estratos"] == ref.estratos()
        assert m["hash_corpus"] == hash_tabela(ref.corpus)
        assert m["versao_metodo"] == "original-2026.01" and m["modo"] == "original"
    # a opção fica fora de 'parametros': impressão digital idêntica com e sem normalização
    assert sem["manifesto"]["impressao_digital_entrada"] == com["manifesto"]["impressao_digital_entrada"]
    assert sem["manifesto"]["parametros"] == com["manifesto"]["parametros"]
    assert sem["manifesto"]["opcoes_analise"]["normalizacao_palavras_chave"] is False
    assert com["manifesto"]["opcoes_analise"]["normalizacao_palavras_chave"] is True
    a, b = (pd.read_csv(pathlib.Path(r["pasta"]) / "corpus.csv") for r in (sem, com))
    pd.testing.assert_frame_equal(a, b)


# ---------------------------------------------------------------- (ii) desligada = nada muda
def _estendido(pasta_dados):
    from cientometria.ingestao import carregar_fontes
    cfg = Config.original()
    bases, _ = carregar_fontes(sorted(pathlib.Path(pasta_dados).glob("*.csv")), cfg)
    res = executar(bases, cfg)
    return Projeto._estendido(bases, res), res


def test_normalizacao_desligada_nao_muda_nada(pasta_dados):
    df, res = _estendido(pasta_dados)
    padrao = bibliometria.analisar(df, bruto=res.bruto)
    explicito = bibliometria.analisar(df, bruto=res.bruto, normalizar_palavras_chave=False)
    assert set(padrao) == set(explicito)
    for k in padrao:
        pd.testing.assert_frame_equal(padrao[k], explicito[k], check_like=False, obj=k)
    a, b = bibliometria.coocorrencia(df), bibliometria.coocorrencia(df, normalizar=False)
    for k in a:
        if isinstance(a[k], pd.DataFrame):
            pd.testing.assert_frame_equal(a[k], b[k], obj=k)


def test_normalizacao_ligada_funde_variantes_e_compara(pasta_dados):
    df, _ = _estendido(pasta_dados)
    comp = bibliometria.comparar_normalizacao(df)
    assert list(comp["cenario"]) == ["sem normalização", "com normalização"]
    assert comp.loc[1, "termos_distintos"] <= comp.loc[0, "termos_distintos"]
    ligado = bibliometria.coocorrencia(df, normalizar=True)["frequencia"]
    assert not ligado["termo"].str.contains("-").any()          # hífen virou espaço
    desligado = bibliometria.coocorrencia(df)["frequencia"]
    assert ligado["n_documentos"].sum() <= desligado["n_documentos"].sum()


@pytest.mark.parametrize("termo,esperado", [
    ("Machine-Learning", "machine learning"), ("machine learning", "machine learning"),
    ("Long Short-Term Memory (LSTM)", "lstm"), ("long short term memory", "lstm"), ("Floods", "flood"),
    ("neural networks", "neural network"), ("Convolutional Neural Networks", "cnn"), ("ML", "machine learning"),
    ("time series", "time series"), ("analysis", "analysis"), ("GIS", "gis"), ("strategies", "strategy"),
])
def test_normalizar_termo(termo, esperado):
    assert bibliometria.normalizar_termo(termo) == esperado


# ---------------------------------------------------------------- (iii) saídas geradas
def test_figuras_e_tabelas_geradas(execucoes):
    _, sem, com = execucoes
    for r in (sem, com):
        rel = pathlib.Path(r["pasta"]) / "relatorios"
        fig = rel / "figuras_capitulo"
        for nome in ("categorias_tecnologicas", "mapa_tematico"):
            png, csv = fig / f"{nome}.png", fig / f"{nome}.csv"
            assert png.exists() and csv.exists() and len(pd.read_csv(csv)) > 0
            dpi = Image.open(png).info.get("dpi")
            assert dpi and round(dpi[0]) == 300 and round(dpi[1]) == 300
        planilhas = pd.ExcelFile(rel / "resultados.xlsx").sheet_names
        for aba in ("bib_cap_categorias_tecnologicas", "bib_cap_mapa_tematico", "bib_tecnologias_reconcili",
                    "bib_coocorrencia_normalizacao"):
            assert any(p.startswith(aba[:31]) for p in planilhas), aba
        par = json.loads((rel / "parametros.json").read_text(encoding="utf-8"))
        md = (rel / "relatorio_metodologico.md").read_text(encoding="utf-8")
        assert "## 10. Opções das análises bibliométricas" in md
        usado = r["manifesto"]["opcoes_analise"]["normalizacao_palavras_chave"]
        assert par["opcoes_analise"]["normalizacao_palavras_chave"] is usado
        assert ("**usada**" if usado else "**não usada**") in md
        assert set(par["opcoes_analise"]["agrupamentos_palavras_chave"]) == {"sem normalização", "com normalização"}
    # o PDF lista as figuras do capítulo entre as imagens
    assert (pathlib.Path(sem["pasta"]) / "relatorios" / "relatorio.pdf").exists()


def test_tabela_categorias_exclui_ano_parcial():
    por_ano = pd.DataFrame({"ano": [2017, 2018, 2019, 2020], "Deep Learning": [1, 2, 6, 1],
                            "Ensemble": [0, 1, 2, 0], "Machine Learning Clássico": [1, 1, 2, 1],
                            "Metaheurísticos": [0, 0, 0, 0], "Outros": [0, 0, 0, 0]})
    tab, aviso = figuras_capitulo.tabela_categorias(por_ano, inicio=2018)
    assert list(tab["ano"]) == [2018, 2019] and "2020" in aviso
    assert tab.loc[0, "Deep Learning (participação %)"] == 50.0      # 2 de 4 menções em 2018
    r = figuras_capitulo.resumo_crescimento(por_ano, 2018, 2019)
    assert r.set_index("categoria").loc["Deep Learning", "razao"] == 3.0


def test_reconciliacao_tecnologias_soma_camadas(pasta_dados):
    df, _ = _estendido(pasta_dados)
    rec = bibliometria.reconciliacao_tecnologias(df)
    tec = bibliometria.tecnologias(df)["frequencia"].set_index("tecnologia")["n_documentos"]
    for r in rec.itertuples():
        assert r.so_titulo <= r.titulo_resumo <= r.titulo_resumo_palavras_chave
        if r.tecnologia in tec:          # a última camada é exatamente a contagem do dashboard
            assert r.titulo_resumo_palavras_chave == tec[r.tecnologia]


def test_fonte_das_figuras_usa_nome_e_versao_da_ferramenta(monkeypatch):
    """O rodapé "Fonte" vem de versao.APP_NOME/APP_VERSAO: renomear a ferramenta em um só lugar
    muda as figuras. Com o ID, a figura fica rastreável até a execução (AUDITORIA, achado 15)."""
    from cientometria import versao
    assert figuras_capitulo.fonte("abc123") == (
        f"Fonte: Elaborado pelos autores com {versao.APP_NOME} {versao.APP_VERSAO}, execução abc123.")
    monkeypatch.setattr(figuras_capitulo, "APP_NOME", "Outro Nome")
    assert figuras_capitulo.fonte().startswith("Fonte: Elaborado pelos autores com Outro Nome ")


def test_php_le_o_nome_da_ferramenta_de_versao_py():
    import shutil
    import subprocess
    from cientometria import versao
    php = shutil.which("php")
    if not php:
        pytest.skip("php ausente")
    raiz = pathlib.Path(__file__).resolve().parents[1]
    r = subprocess.run([php, "-r", 'require "seguranca.php"; echo seg_app_nome();'], cwd=raiz,
                       capture_output=True, text=True, timeout=30)
    assert r.stdout.strip().endswith(versao.APP_NOME)

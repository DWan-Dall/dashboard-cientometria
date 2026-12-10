"""Leitura guiada dos gráficos: só descreve números da execução; tolera dados ausentes.
Dados sintéticos: não comprovam a reprodução do artigo."""
import pandas as pd

from cientometria import leituras as L


def test_fatos_do_fluxo_separam_sem_doi_de_duplicatas():
    c = {"registros": 100, "removidos_etapa_doi": 30, "duplicatas_doi": 20, "removidos_titulo": 5,
         "unicos": 65, "corpus": 13}
    r = L.leituras(["01-fluxo.png"], c, {}, None, [], {})["01-fluxo.png"]
    texto = " ".join(r["nesta_execucao"])
    assert "20 DOIs repetidos e 10 registros sem DOI" in texto and "20,0% das únicas" in texto
    assert r["perguntas"] and not r["capitulo"]


def test_escore_perto_dos_cortes_e_barras():
    corpus = pd.DataFrame({"score_final_100": [10, 29, 31, 50, 69, 90]})
    r = L.leituras(["03-escore.png"], {}, {}, corpus, [70, 50, 30], {})["03-escore.png"]
    assert any("4 artigos (66,7%)" in f for f in r["nesta_execucao"])
    b = {"periodicos": pd.DataFrame({"periodico": ["J1", "J2", "J3", "J4"], "n_documentos": [5, 3, 1, 1]})}
    r = L.leituras(["05-periodicos.png"], {}, {}, corpus, [], b)["05-periodicos.png"]
    assert "“J1”, aparece em 5 documentos (83,3% do corpus)" in r["nesta_execucao"][0]
    assert any("2 itens (50,0%)" in f for f in r["nesta_execucao"])


def test_dados_ausentes_e_figuras_do_capitulo():
    nomes = ["14-mapa-tematico.png", "relatorios/figuras_capitulo/mapa_tematico.png", "99-desconhecido.png"]
    r = L.leituras(nomes, {}, {}, None, [], {})
    assert set(r) == set(nomes[:2])
    assert r[nomes[1]]["capitulo"] and r[nomes[0]]["nesta_execucao"] == []

"""Relatórios de uma execução: CSV, XLSX, PDF, relatório metodológico (Markdown) e parâmetros."""
from __future__ import annotations
import json
import textwrap
from pathlib import Path

import pandas as pd

from .versao import APP_NOME, METODO_HISTORICO

COLUNAS_EXPORTACAO = ["source_db", "bases_encontradas", "title", "year", "citations", "doi", "source",
                      "C_norm", "R_norm", "T_score", "A_score", "score_final_100", "fascia",
                      "arquivo_origem", "linha_origem"]


_INICIO_FORMULA = ("=", "+", "-", "@", "\t", "\r")


def neutralizar_formulas_csv(df: pd.DataFrame) -> pd.DataFrame:
    """Proteção contra injeção de fórmulas (CSV injection, OWASP): textos que começam com
    = + - @ TAB CR recebem o prefixo ' nos CSVs de RELATÓRIO, que são abertos em planilhas.
    Os dados brutos da execução (corpus.csv, consolidado.csv) não são alterados."""
    out = df.copy()
    for c in out.columns:
        if out[c].dtype == object:
            out[c] = out[c].map(lambda v: "'" + v if isinstance(v, str) and v.startswith(_INICIO_FORMULA) else v)
    return out


def _sem_formulas_xlsx(planilha) -> int:
    """Força como TEXTO toda célula que o openpyxl interpretaria como fórmula
    (strings que começam com '='). O conteúdo é preservado."""
    n = 0
    for linha in planilha.iter_rows():
        for celula in linha:
            if celula.data_type == "f":
                celula.data_type = "s"
                n += 1
    return n


def _fmt(n):
    return f"{n:,}".replace(",", ".") if isinstance(n, int) else str(n)


def relatorio_metodologico(manifesto: dict, diagnosticos: dict | None = None) -> str:
    m, c, e = manifesto, manifesto["contagens"], manifesto["estratos"]
    p = m["parametros"]
    L = [f"# Relatório metodológico — execução {m['id']}", "",
         f"- Data/hora (UTC): {m['data_hora_utc']}",
         f"- Aplicação: {m['versao_aplicacao']} · Modo: **{m['modo']}** · Versão do método: **{m['versao_metodo']}**",
         f"- Configuração personalizada: {'**sim**' if m['configuracao_personalizada'] else 'não'}",
         f"- Impressão digital (entradas + parâmetros): `{m['impressao_digital_entrada']}`",
         f"- Hash do corpus: `{m['hash_corpus']}`", "",
         "> A triagem é automática (casamento de termos + escore ponderado), sem revisão manual registro a "
         "registro. Os escores 0–100 são relativos ao corpus (min–max); o rótulo dos estratos depende dos "
         "cortes fixos e da composição do corpus. A posição no ranking é mais estável que o rótulo.", "",
         "## 1. Fontes", "", "| ordem | arquivo | base | tipo | registros | SHA-256 | leitura | avisos |",
         "|---|---|---|---|---|---|---|---|"]
    for i, f in enumerate(m["fontes"], 1):
        L.append(f"| {i} | {f['arquivo']} | {f['rotulo']} | {f['tipo']} | {_fmt(f['registros'])} | "
                 f"`{f['sha256'][:16]}…` | {f['leitura']} | {'; '.join(f['avisos']) or '—'} |")
    L += ["", "## 2. Consolidação", ""]
    for k, v in m["criterios_consolidacao"].items():
        L.append(f"- **{k.replace('_', ' ')}**: {v}")
    L += ["", "## 3. Fluxo", "", "| etapa | quantidade |", "|---|---|"]
    for k in ["registros", "sem_doi", "duplicatas_doi", "removidos_etapa_doi", "apos_doi", "removidos_titulo",
              "unicos", "nucleo_obrigatorio", "candidatos_antes_da_exclusao", "excluidos_entre_candidatos", "corpus"]:
        L.append(f"| {k.replace('_', ' ')} | {_fmt(c.get(k))} |")
    L += ["", "## 4. Filtros temáticos", "",
          "Núcleo expandido = (previsão de enchentes) E (IA/ML) E (dados hidrológicos OU geoespaciais) "
          "E NÃO (exclusão). Casamento por trecho de texto, sem distinção de caixa; previsão e IA/ML em "
          "título+resumo+palavras-chave; dados em resumo+palavras-chave; exclusão em título+resumo.", ""]
    for k, v in p["nucleo"].items():
        L.append(f"- **{k}** ({len(v)}): {', '.join(v)}")
    L.append(f"- **exclusão** ({len(p['exclusao'])}): {', '.join(p['exclusao'])}")
    L.append(f"- **exclusão por palavra inteira**: {', '.join(p['exclusao_palavra_inteira']) or 'nenhum (tudo por trecho)'}")
    w = m["pesos"]
    L += ["", "## 5. Escore", "",
          f"S = {w[0]}·C* + {w[1]}·R* + {w[2]}·T* + {w[3]}·A*, depois min–max para 0–100.",
          "- C*: citações min–max no corpus; R*: ano min–max; T* ∈ {1,0; 0,7; 0,4}; A* = (I+M+O+C)/4.",
          f"- Cortes: Núcleo A ≥ {m['cortes']['nucleo_a']}; Núcleo B ≥ {m['cortes']['nucleo_b']}; "
          f"Periférico ≥ {m['cortes']['periferico']}; abaixo: Descarte.", "",
          "| estrato | artigos |", "|---|---|"]
    L += [f"| {k} | {_fmt(v)} |" for k, v in e.items()]
    if m["alteracoes_em_relacao_a_receita"]:
        L += ["", "## 6. Alterações em relação à receita do modo", ""]
        for k, v in m["alteracoes_em_relacao_a_receita"].items():
            L.append(f"- **{k}**: receita `{str(v['receita'])[:120]}` → usado `{str(v['usado'])[:120]}`")
    if diagnosticos:
        L += ["", "## 7. Diagnósticos", ""]
        for k, v in diagnosticos.items():
            if isinstance(v, dict):
                L.append(f"- **{k}**: " + "; ".join(f"{a}={b}" for a, b in v.items()))
    L += ["", "## 8. Histórico de versões do método", ""]
    L += [f"- `{h['versao']}` ({h['data']}): {h['descricao']}" for h in METODO_HISTORICO]
    L += ["", "## 9. Ambiente", "", "```json", json.dumps(m["dependencias"], indent=1), "```"]
    op = m.get("opcoes_analise")
    if op is not None:
        L += ["", "## 10. Opções das análises bibliométricas (não alteram triagem, corpus nem estratos)", "",
              f"- Normalização de palavras-chave (hífen/espaço, plural, siglas): "
              f"**{'usada' if op.get('normalizacao_palavras_chave') else 'não usada'}**"]
        for cen, n in (op.get("agrupamentos_palavras_chave") or {}).items():
            L.append(f"- Agrupamentos de palavras-chave {cen}: {n}")
    return "\n".join(L) + "\n"


def _pdf(pasta: Path, manifesto: dict, md_texto: str, imagens: list) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    destino = pasta / "relatorio.pdf"
    linhas = []
    for linha in md_texto.splitlines():
        linhas += textwrap.wrap(linha, 110) or [""]
    with PdfPages(destino) as pdf:
        for i in range(0, len(linhas), 62):
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.text(.06, .97, "\n".join(linhas[i:i + 62]), va="top", family="monospace", fontsize=7)
            pdf.savefig(fig)
            plt.close(fig)
        for img in imagens:
            fig = plt.figure(figsize=(8.27, 11.69))
            ax = fig.add_axes([.05, .05, .9, .9])
            ax.imshow(plt.imread(img))
            ax.axis("off")
            ax.set_title(Path(img).stem, fontsize=9)
            pdf.savefig(fig)
            plt.close(fig)
        d = pdf.infodict()
        d["Title"] = f"{APP_NOME} — execução {manifesto['id']}"
    return destino


def procedencia(manifesto: dict) -> dict:
    """Tabelas de procedência para acompanhar os dados exportados (planilha/CSV): quem gerou, com qual versão,
    modo, parâmetros e hashes, e de quais arquivos de entrada. Só leitura do manifesto."""
    m = manifesto
    dep = m.get("dependencias") or {}
    linhas = [
        ("ferramenta", f"{APP_NOME} {m.get('versao_aplicacao', '')}".strip()),
        ("execucao_id", m.get("id")), ("rotulo", m.get("rotulo", "")), ("data_hora_utc", m.get("data_hora_utc")),
        ("modo", m.get("modo")), ("versao_metodo", m.get("versao_metodo")),
        ("configuracao_personalizada", "sim" if m.get("configuracao_personalizada") else "não"),
        ("alteracoes_em_relacao_a_receita", json.dumps(m.get("alteracoes_em_relacao_a_receita") or {}, ensure_ascii=False)),
        ("pesos_C_R_T_A", json.dumps(m.get("pesos"), ensure_ascii=False)),
        ("cortes", json.dumps(m.get("cortes"), ensure_ascii=False)),
        ("hash_corpus_sha256", m.get("hash_corpus")),
        ("impressao_digital_entrada_sha256", m.get("impressao_digital_entrada")),
        ("opcoes_analise", json.dumps(m.get("opcoes_analise") or {}, ensure_ascii=False)),
        ("origem_execucao", json.dumps(m.get("origem_execucao") or {}, ensure_ascii=False)),
        ("plataforma", m.get("plataforma")),
        ("dependencias", "; ".join(f"{k} {v}" for k, v in dep.items() if v)),
        ("observacoes", m.get("observacoes", "")),
        ("aviso", "Triagem automática (termos + escore ponderado), sem revisão manual registro a registro; "
                  "escores 0–100 relativos ao corpus (min–max). Conferência: manifesto.json e pacote ZIP da execução."),
    ]
    fontes = pd.DataFrame([{"ordem": i, "arquivo": f.get("arquivo"), "base": f.get("rotulo"), "tipo": f.get("tipo"),
                            "registros": f.get("registros"), "sha256": f.get("sha256")}
                           for i, f in enumerate(m.get("fontes") or [], 1)])
    return {"procedencia": pd.DataFrame(linhas, columns=["campo", "valor"]).astype({"valor": str}),
            "procedencia_fontes": fontes}


def exportar(res, manifesto: dict, biblio: dict, pasta, imagens: list | None = None,
             diagnosticos: dict | None = None, formatos=("csv", "xlsx", "pdf", "md", "json")) -> list:
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    feitos = []
    corpus = res.corpus.sort_values("score_final_100", ascending=False) if len(res.corpus) else res.corpus
    exp = corpus[[c for c in COLUNAS_EXPORTACAO if c in corpus]]
    tabelas = {**procedencia(manifesto), "corpus": exp, "nucleo_a": exp[exp["fascia"] == "Núcleo A"] if len(exp) else exp,
               "contagens": pd.DataFrame([res.contagens]),
               "estratos": pd.DataFrame([res.estratos()])}
    tabelas.update({f"bib_{k}": v for k, v in (biblio or {}).items() if isinstance(v, pd.DataFrame)})
    if "csv" in formatos:
        (pasta / "csv").mkdir(exist_ok=True)
        for k, v in tabelas.items():
            neutralizar_formulas_csv(v).to_csv(pasta / "csv" / f"{k}.csv", index=False, encoding="utf-8")
        feitos.append(str(pasta / "csv"))
    if "xlsx" in formatos:
        destino = pasta / "resultados.xlsx"
        with pd.ExcelWriter(destino, engine="openpyxl") as xw:
            usados = set()
            for k, v in tabelas.items():
                nome = k[:31]
                while nome in usados:
                    nome = nome[:29] + str(len(usados))
                usados.add(nome)
                v.head(1_000_000).to_excel(xw, sheet_name=nome, index=False)
                _sem_formulas_xlsx(xw.sheets[nome])
        feitos.append(str(destino))
    md_texto = relatorio_metodologico(manifesto, diagnosticos)
    if "md" in formatos:
        (pasta / "relatorio_metodologico.md").write_text(md_texto, encoding="utf-8")
        feitos.append(str(pasta / "relatorio_metodologico.md"))
    if "json" in formatos:
        saida = dict(manifesto["parametros"])
        if "opcoes_analise" in manifesto:   # opções das análises bibliométricas (não alteram a triagem)
            saida["opcoes_analise"] = manifesto["opcoes_analise"]
        (pasta / "parametros.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
        feitos.append(str(pasta / "parametros.json"))
    if "pdf" in formatos:
        feitos.append(str(_pdf(pasta, manifesto, md_texto, imagens or [])))
    return feitos

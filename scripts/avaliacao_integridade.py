#!/usr/bin/env python3
"""Experimento de adulteração: altera 1 byte de cada tipo de arquivo de uma execução e registra se a
verificação da aplicação detecta a quebra de integridade e por qual mecanismo.

    python scripts/avaliacao_integridade.py --saida docs/avaliacao

Alvos: arquivo de entrada importado, corpus.csv, contagens.json, um gráfico PNG, o próprio
manifesto.json e uma entrada de um pacote ZIP exportado (sem e com recálculo coerente do hash no
inventário do pacote). Cada caso parte de uma cópia limpa do projeto.

Dados SINTÉTICOS (tests/sinteticos.py): o experimento verifica o mecanismo de verificação, não a
reprodução do artigo. Não altera nenhum parâmetro nem resultado do método.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import sys
import tempfile
import zipfile

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from cientometria import Config  # noqa: E402
from cientometria import pacote as PK  # noqa: E402
from cientometria.projetos import IntegridadeErro, Projeto  # noqa: E402
from tests.sinteticos import gerar  # noqa: E402


def _virar_byte(caminho: pathlib.Path, pos: float = 0.5) -> int:
    """Troca um byte de dígito/letra por outro do mesmo tipo (o arquivo continua legível)."""
    dados = bytearray(caminho.read_bytes())
    i = int(len(dados) * pos)
    while i < len(dados) and not chr(dados[i]).isalnum():
        i += 1
    c = chr(dados[i])
    dados[i] = ord("1" if c == "0" else "0") if c.isdigit() else ord("b" if c == "a" else "a")
    caminho.write_bytes(bytes(dados))
    return i


def _preparar(base: pathlib.Path):
    p = Projeto.criar("Integridade", raiz=base / "raiz")
    for f in sorted(pathlib.Path(gerar(str(base / "dados"))).glob("*.csv")):
        p.importar(f)
    r = p.executar(Config.original(), n_sensibilidade=20)
    return p.pasta.parent, p.pasta.name, r["id"]


def _copia(modelo: pathlib.Path, slug: str, destino: pathlib.Path) -> Projeto:
    shutil.copytree(modelo, destino)
    return Projeto.abrir(slug, raiz=destino)


def _verificar(p: Projeto, id_: str) -> dict:
    v = p.verificar_execucao(id_)
    return {"detectado": not v["ok"], "problemas": v["problemas"]}


def experimento() -> dict:
    base = pathlib.Path(tempfile.mkdtemp(prefix="integridade_"))
    modelo, slug, id_ = _preparar(base)
    casos = []

    def caso(nome, alvo_rel, mecanismo_esperado, alterar):
        p = _copia(modelo, slug, base / f"c{len(casos)}")
        alvo = alterar(p)
        out = _verificar(p, id_)
        integ = p.verificar_integridade()
        if integ:
            out["detectado"] = True
            out["problemas"] = out["problemas"] + [f"{x['nome']}: {x['problema']}" for x in integ]
        casos.append({"caso": nome, "alvo": alvo_rel or str(alvo), "esperado": mecanismo_esperado, **out})

    p0 = Projeto.abrir(slug, raiz=modelo)
    pasta_exec = p0.pasta_execucao(id_).relative_to(p0.pasta)

    caso("controle (sem alteração)", "—", "nenhum problema", lambda p: None)
    caso("1 byte na exportação importada", "arquivos/<1ª exportação>", "SHA-256 da entrada",
         lambda p: _virar_byte(sorted((p.pasta / "arquivos").glob("*.csv"))[0]))
    for rel, mec in (("corpus.csv", "saidas_sha256 + hash do corpus recalculado"),
                     ("contagens.json", "saidas_sha256"),
                     ("graficos/01-fluxo.png", "saidas_sha256")):
        caso(f"1 byte em {rel}", rel, mec, lambda p, rel=rel: _virar_byte(p.pasta / pasta_exec / rel))

    def manifesto(p):
        m = p.pasta / pasta_exec / "manifesto.json"
        d = json.loads(m.read_text(encoding="utf-8"))
        d["contagens"]["corpus"] = int(d["contagens"]["corpus"]) + 1
        m.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    caso("contagem alterada no manifesto.json", "manifesto.json", "integridade do próprio manifesto", manifesto)

    # pacote ZIP: alteração simples e alteração com o inventário do pacote recalculado ("coerente")
    zips = base / "zips"
    zips.mkdir()
    zp = pathlib.Path(p0.exportar_execucao(id_, zips, incluir_entradas=True)["arquivo"])
    with zipfile.ZipFile(zp) as z:
        membros = {i.filename: z.read(i) for i in z.infolist()}
    alvo = next(k for k in membros if k.endswith("/corpus.csv"))
    novo = bytearray(membros[alvo])
    i = len(novo) // 2
    while not chr(novo[i]).isdigit():
        i += 1
    novo[i] = ord("1" if chr(novo[i]) == "0" else "0")

    def _zip(nome, coerente):
        m = dict(membros)
        m[alvo] = bytes(novo)
        if coerente:
            d = json.loads(m["manifesto.json"])
            d["arquivos"][alvo]["sha256"] = hashlib.sha256(bytes(novo)).hexdigest()
            m["manifesto.json"] = json.dumps(d).encode()
        dest = zips / nome
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
            for k, v in m.items():
                z.writestr(k, v)
        return dest

    for nome, coerente, esperado in (("simples.zip", False, "inventário do pacote (inspeção antes da extração)"),
                                     ("coerente.zip", True, "manifesto da execução, na restauração")):
        destino = Projeto.criar(f"Destino {nome}", raiz=base / f"d_{nome}")
        dz = _zip(nome, coerente)
        inv = PK.inspecionar(dz)
        problemas = list(inv["problemas"])
        detectado = not inv["ok"]
        if not detectado:
            rec = destino.receber_pacote(dz)
            try:
                destino.restaurar_pacote(rec["token"])
            except IntegridadeErro as e:
                detectado = True
                problemas.append(f"restauração recusada: {e}")
        casos.append({"caso": f"1 byte no corpus.csv do pacote ZIP ({'inventário recalculado' if coerente else 'sem recálculo'})",
                      "alvo": alvo.split("/", 2)[-1], "esperado": esperado, "detectado": detectado,
                      "problemas": problemas})
    shutil.rmtree(base, ignore_errors=True)
    return {"origem": "sintético (tests/sinteticos.py, n=300, seed=7), modo original", "casos": casos}


def markdown(r: dict) -> str:
    linhas = ["# Experimento de adulteração (1 byte)", "",
              f"Origem: {r['origem']}. Gerado por `scripts/avaliacao_integridade.py`.", "",
              "> Dados SINTÉTICOS: verifica o mecanismo de verificação, não a reprodução do artigo.", "",
              "| caso | alvo | mecanismo esperado | detectado | mensagem (1ª) |", "|---|---|---|---|---|"]
    for c in r["casos"]:
        msg = (c["problemas"][0] if c["problemas"] else "—").replace("|", "\\|")
        linhas.append(f"| {c['caso']} | `{c['alvo']}` | {c['esperado']} | {'sim' if c['detectado'] else 'não'} | {msg[:120]} |")
    return "\n".join(linhas) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--saida", default="docs/avaliacao")
    a = ap.parse_args()
    r = experimento()
    out = pathlib.Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    (out / "integridade.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "INTEGRIDADE.md").write_text(markdown(r), encoding="utf-8")
    print(markdown(r))


if __name__ == "__main__":
    main()

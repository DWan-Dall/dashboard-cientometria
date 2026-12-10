"""Gera as capturas de tela do README (docs/imagens/) com DADOS SINTÉTICOS.

Sobe o dashboard (`php -S router.php`) numa pasta de projetos temporária, percorre o fluxo pela interface
(como `tests/test_interface.py`, sem desligar o CSP) e salva PNGs no tema claro. Nunca use exportações reais
aqui: as imagens vão para o repositório.

    python scripts/capturas_tela.py --escala 1.5     # grava em docs/imagens/ (como no README)
    python scripts/capturas_tela.py --saida /tmp/x
"""
import argparse
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import time

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from tests.sinteticos import gerar  # noqa: E402


def _porta():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _esperar(pg, js, timeout=90):
    fim = time.time() + timeout
    while time.time() < fim:
        if pg.evaluate(js):
            return
        pg.wait_for_timeout(250)
    raise RuntimeError(f"condição não satisfeita: {js}")


def capturar(saida: pathlib.Path, escala: float = 2):
    import requests
    from playwright.sync_api import expect, sync_playwright

    saida.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="capturas_"))
    arquivos = sorted(str(p) for p in pathlib.Path(gerar(str(tmp / "dados"))).glob("*.csv"))
    porta = _porta()
    env = dict(os.environ, CIENTOMETRIA_PROJETOS=str(tmp / "projetos"), CIENTOMETRIA_DIR_UPLOAD=str(tmp / "up"),
               PHP_CLI_SERVER_WORKERS="4")
    (tmp / "up").mkdir()
    proc = subprocess.Popen(["php", "-d", "upload_max_filesize=64M", "-d", "post_max_size=64M", "-S",
                             f"127.0.0.1:{porta}", "router.php"], cwd=RAIZ, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{porta}"
    for _ in range(50):
        try:
            requests.get(base, timeout=1)
            break
        except requests.ConnectionError:
            time.sleep(.1)
    gravadas = []

    def foto(pg, nome, alvo=None):
        caminho = saida / f"{nome}.png"
        pg.wait_for_timeout(400)
        (pg.locator(alvo).first if alvo else pg).screenshot(path=str(caminho))
        gravadas.append(caminho)

    try:
        with sync_playwright() as p:
            nav = p.chromium.launch()
            ctx = nav.new_context(viewport={"width": 1600, "height": 940}, device_scale_factor=escala,
                                  color_scheme="light")
            pg = ctx.new_page()
            erros = []
            pg.on("pageerror", lambda e: erros.append(str(e)))
            pg.goto(base + "/")
            pg.fill("#pNome", "Exemplo: previsão de inundações com IA")
            pg.fill("#pDesc", "Dados sintéticos de demonstração (8 exportações de 4 bases)")
            pg.click("#btCriar")
            expect(pg.locator("#projAtual")).to_contain_text("Exemplo")
            # importação e diagnóstico
            pg.click("nav >> text=2. Importação")
            pg.set_input_files("#fArquivos", arquivos)
            pg.click("#btImportar")
            expect(pg.locator("#tbArquivos tbody tr")).to_have_count(8, timeout=60000)
            pg.click("#btDiag")
            pg.wait_for_selector("#diagOut table")
            foto(pg, "02-importacao-diagnostico")
            # triagem
            pg.click("nav >> text=3. Triagem")
            pg.click("#btExec")
            expect(pg.locator("#tStatus")).to_contain_text("concluído", timeout=180000)
            pg.locator("#nav, nav").first.scroll_into_view_if_needed()
            foto(pg, "03-triagem-corpus")
            # robustez: comparar modos
            pg.click("nav >> text=4. Robustez")
            pg.click("#btModos")
            pg.wait_for_selector("#modosOut table", timeout=180000)
            foto(pg, "04-robustez-modos")
            # análises: galeria e um gráfico ampliado com a leitura guiada
            pg.click("nav >> text=5. Análises")
            _esperar(pg, "() => [...document.querySelectorAll('#imgs img')]"
                         ".filter(i => i.complete && i.naturalWidth > 0).length >= 5")
            pg.get_by_text("Gráficos e leitura guiada", exact=True).first.evaluate("e => e.scrollIntoView()")
            foto(pg, "05-analises-galeria")
            # segunda execução e comparação
            pg.click("nav >> text=3. Triagem")
            pg.select_option("#tModo", "corrigida")
            anterior = pg.text_content("#tStatus")
            pg.click("#btExec")
            expect(pg.locator("#tStatus")).not_to_have_text(anterior, timeout=30000)
            expect(pg.locator("#tStatus")).to_contain_text("concluído", timeout=180000)
            pg.click("nav >> text=6. Execuções")
            expect(pg.locator("#tbExec tbody tr")).to_have_count(2, timeout=30000)
            pg.select_option("#cmpA", index=0)
            pg.select_option("#cmpB", index=1)
            pg.click("#btCmp")
            pg.wait_for_selector("#cmpOut table")
            foto(pg, "07-execucoes-comparacao")
            # relatórios
            pg.click("nav >> text=7. Relatórios")
            pg.wait_for_selector("#relOut a.download")
            foto(pg, "08-relatorios")
            nav.close()
            if erros:
                raise RuntimeError(f"erros de JavaScript: {erros}")
    finally:
        proc.terminate()
        proc.wait(5)
        shutil.rmtree(tmp, ignore_errors=True)
    return gravadas


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--saida", default=str(RAIZ / "docs" / "imagens"))
    ap.add_argument("--escala", type=float, default=2)
    a = ap.parse_args()
    for c in capturar(pathlib.Path(a.saida), a.escala):
        print(c.relative_to(RAIZ) if c.is_relative_to(RAIZ) else c)

"""Regressão da INTERFACE com navegador real (Chromium via Playwright) contra `php -S router.php`.

Cobre o fluxo completo do dashboard modular e da triagem rápida, conferindo que nenhum erro de
JavaScript, violação de CSP ou script injetado ocorre. Pulado se PHP ou Playwright não estiverem
instalados (no CI ambos são instalados)."""
import os
import pathlib
import shutil
import socket
import subprocess
import time

import pytest

from .sinteticos import gerar

RAIZ = pathlib.Path(__file__).resolve().parents[1]
php = shutil.which("php")
try:
    from playwright.sync_api import expect, sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

# Os testes NÃO desligam o CSP (bypass_csp): esperas usam localizadores (expect) e consultas pelo
# protocolo do navegador, porque o CSP da aplicação bloqueia eval — como deve.


def _esperar(pg, js, timeout=60):
    """Espera uma condição consultando a página periodicamente (sem eval na página)."""
    fim = time.time() + timeout
    while time.time() < fim:
        if pg.evaluate(js):
            return
        pg.wait_for_timeout(250)
    raise AssertionError(f"condição não satisfeita em {timeout}s: {js}")

pytestmark = pytest.mark.skipif(not (php and sync_playwright), reason="requer php e playwright")


def _porta():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    import requests
    porta = _porta()
    env = dict(os.environ, CIENTOMETRIA_PROJETOS=str(tmp_path_factory.mktemp("projetos")),
               CIENTOMETRIA_DIR_UPLOAD=str(tmp_path_factory.mktemp("up")), PHP_CLI_SERVER_WORKERS="4")
    proc = subprocess.Popen([php, "-d", "upload_max_filesize=64M", "-d", "post_max_size=64M", "-S",
                             f"127.0.0.1:{porta}", "router.php"], cwd=RAIZ, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{porta}"
    for _ in range(50):
        try:
            requests.get(url, timeout=1)
            break
        except requests.ConnectionError:
            time.sleep(.1)
    yield url
    proc.terminate()
    proc.wait(5)


@pytest.fixture(scope="module")
def navegador():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture()
def pagina(navegador):
    ctx = navegador.new_context(viewport={"width": 1400, "height": 1000})
    pg = ctx.new_page()
    pg.erros = []
    pg.on("pageerror", lambda e: pg.erros.append(f"pageerror: {e}"))
    pg.on("console", lambda m: pg.erros.append(f"console: {m.text}") if m.type == "error" else None)
    pg.on("dialog", lambda d: (pg.erros.append(f"dialog: {d.message}"), d.dismiss()))
    yield pg
    ctx.close()


@pytest.fixture(scope="module")
def sinteticos(tmp_path_factory):
    return sorted(str(p) for p in pathlib.Path(gerar(str(tmp_path_factory.mktemp("s")))).glob("*.csv"))


def _acao_exec(pg, acao):
    """Ações da execução (exceto abrir) ficam no menu "mais ▾" da primeira linha."""
    pg.locator("#tbExec .mais summary").first.click()
    pg.locator(f"#tbExec .mais[open] button[data-acao={acao}]").click()
    expect(pg.locator("#tbExec .mais[open]")).to_have_count(0)


def _kpi(pg, rotulo):
    return pg.locator(f".kpi:has(.l:text-is('{rotulo}')) .v").first.text_content()


def test_fluxo_completo_do_dashboard(base, pagina, sinteticos, tmp_path):
    pg = pagina
    pg.goto(base + "/")
    # nome com marcação HTML: deve aparecer como texto, sem criar elemento
    pg.fill("#pNome", "<b id=injetado>Projeto UI</b>")
    pg.fill("#pDesc", "<img src=x onerror=window.__xss=1>")
    pg.click("#btCriar")
    expect(pg.locator("#projAtual")).to_contain_text("Projeto UI")
    assert pg.locator("#injetado").count() == 0
    assert pg.text_content("#projAtual") == "<b id=injetado>Projeto UI</b>"
    # importação
    pg.click("nav >> text=2. Importação")
    pg.set_input_files("#fArquivos", sinteticos)
    pg.click("#btImportar")
    expect(pg.locator("#tbArquivos tbody tr")).to_have_count(8, timeout=60000)
    # diagnóstico
    pg.click("#btDiag")
    pg.wait_for_selector("#diagOut table")
    assert "nome canônico do procedimento original" in pg.text_content("#diagOut")
    # triagem
    pg.click("nav >> text=3. Triagem")
    pg.click("#btExec")
    expect(pg.locator("#tStatus")).to_contain_text("concluído", timeout=180000)
    assert (_kpi(pg, "Núcleo A"), _kpi(pg, "Núcleo B"), _kpi(pg, "Periférico"), _kpi(pg, "Descarte")) == ("3", "19", "56", "49")
    assert pg.locator("#triagemOut .tag", has_text="original-2026.01").count() == 1
    # selo do estrato junto ao título no corpus (valor vindo do Python, só exibido)
    expect(pg.locator("#triagemOut td .fx-A").first).to_have_text("Núcleo A")
    # coluna fascia oculta por padrão só na tela (o selo já mostra o estrato)
    assert pg.locator("#triagemOut th:visible", has_text="fascia").count() == 0
    # corpus inteiro (todos os estratos) com filtro por estrato
    assert pg.locator("#filtroEstrato button[data-estrato='Descarte']").text_content() != "Descarte (0)"
    pg.click("#filtroEstrato button[data-estrato='Descarte']")
    expect(pg.locator("#filtroEstrato button[aria-pressed=true]")).to_contain_text("Descarte")
    assert pg.locator("#corpusTab td .fx").count() > 0
    assert set(pg.locator("#corpusTab td .fx").all_text_contents()) == {"Descarte"}
    pg.click("#filtroEstrato button[data-estrato='']")
    # robustez: comparar modos
    pg.click("nav >> text=4. Robustez")
    pg.click("#btModos")
    pg.wait_for_selector("#modosOut table", timeout=180000)
    assert "corrigida" in pg.text_content("#modosOut")
    # bibliometria e gráficos
    pg.click("nav >> text=5. Análises")
    opcoes = pg.locator("#bSel option").all_text_contents()
    assert "cobertura" in opcoes and "producao_anual" in opcoes
    _esperar(pg, "() => [...document.querySelectorAll('#imgs img')].filter(i => i.complete && i.naturalWidth > 0).length >= 5")
    # cada gráfico com título legível e link para abrir em tamanho grande
    expect(pg.locator("#imgs figcaption").first).to_contain_text("1. Fluxo da triagem")
    expect(pg.locator("#imgs figcaption", has_text="Sobreposição entre bases (UpSet")).to_have_count(1)
    # galeria única: miniaturas de mesmo tamanho, leitura guiada (fatos do pacote Python) e figuras do capítulo marcadas
    tamanhos = pg.evaluate("() => [...document.querySelectorAll('#imgs .mini')].map(b => b.offsetWidth + 'x' + b.offsetHeight)")
    assert len(set(tamanhos)) == 1, tamanhos
    fluxo = pg.locator("#imgs figure.gal").first
    assert "Nesta execução" in fluxo.text_content() and "registros nas exportações somadas" in fluxo.text_content()
    expect(pg.locator("#imgs .tag", has_text="formato do capítulo")).to_have_count(2)
    pg.click("#imgs .mini >> nth=0")
    expect(pg.locator("#ampliar")).to_be_visible()
    expect(pg.locator("#ampliar .amp-titulo")).to_have_text("1. Fluxo da triagem")
    pg.click("#ampliar .amp-fechar")
    expect(pg.locator("#ampliar")).to_be_hidden()
    # segunda execução, comparação e reprodução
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
    assert "Núcleo A em ambos" in pg.text_content("#cmpOut")
    _acao_exec(pg, "reexecutar")
    expect(pg.locator("#cmpOut")).to_contain_text("mesmo corpus (hash)", timeout=180000)
    assert "NÃO" not in pg.text_content("#cmpOut .grid")
    expect(pg.locator("#tbExec tbody tr")).to_have_count(3, timeout=30000)
    expect(pg.locator("#tbExec .tag", has_text="reexecução de")).to_have_count(1)
    _acao_exec(pg, "verificar")
    expect(pg.locator("#cmpOut")).to_contain_text("resultados íntegros", timeout=60000)
    assert "NÃO" not in pg.text_content("#cmpOut .grid")
    _acao_exec(pg, "inventario")
    expect(pg.locator("#cmpOut")).to_contain_text("Exportações de origem", timeout=60000)
    # relatórios: links funcionam
    pg.click("nav >> text=7. Relatórios")
    href = pg.locator("#relOut a.download", has_text="Planilha completa").get_attribute("href")
    assert "resultados.xlsx" in href
    expect(pg.locator("#relOut button.download[data-acao=exportar]")).to_have_count(1)
    resp = pg.request.get(base + "/" + href)
    assert resp.status == 200 and resp.headers["content-type"].startswith("application/vnd.openxmlformats")
    # exportar ZIP (download pelo navegador) e restaurar noutro projeto pela interface
    pg.click("nav >> text=6. Execuções")
    with pg.expect_download(timeout=180000) as dl:
        _acao_exec(pg, "exportar")
    zp = tmp_path / dl.value.suggested_filename
    dl.value.save_as(zp)
    from cientometria.pacote import inspecionar
    inv = inspecionar(zp)
    assert inv["ok"] and len(inv["fontes"]) == 8 and all(f["incluido"] for f in inv["fontes"])
    pg.click("nav >> text=1. Projetos")
    pg.fill("#pNome", "Destino UI")
    pg.click("#btCriar")
    expect(pg.locator("#projAtual")).to_contain_text("Destino UI")
    pg.click("nav >> text=6. Execuções")
    pg.set_input_files("#fPacote", str(zp))
    pg.click("#btPacote")
    expect(pg.locator("#pacoteOut")).to_contain_text("pacote íntegro", timeout=120000)
    assert pg.locator("#pacoteOut .erro").count() == 0
    pg.click("#btRestaurar")
    expect(pg.locator("#pacoteOut")).to_contain_text("restaurada", timeout=120000)
    expect(pg.locator("#tbExec tbody tr")).to_have_count(1, timeout=30000)
    expect(pg.locator("#tbExec .tag", has_text="importada de")).to_have_count(1)
    assert pg.evaluate("() => window.__xss") is None
    assert pg.erros == []


def test_triagem_rapida(base, pagina, sinteticos, tmp_path):
    pg = pagina
    pg.goto(base + "/triagem_rapida.php")
    assert pg.get_attribute("#targetRaw", "readonly") is not None
    pg.set_input_files("#fileInput", sinteticos)
    pg.click("#runBtn")
    expect(pg.locator("#status")).to_have_text("Concluído.", timeout=180000)
    assert pg.locator("#topTable tbody tr").count() > 0
    assert pg.locator("#nucleoChart").count() == 1
    # 1ª versão: gráficos do pacote Python (antes em R) e listas de removidos preenchidas, com motivo
    expect(pg.locator("#plotsTR img")).to_have_count(3)
    assert pg.locator("#doiRemovedTable tbody tr").count() > 0
    assert pg.locator("#titleRemovedTable tbody tr").count() > 0
    assert "Por motivo:" in pg.text_content("#motivosRemocao")
    pg.click("#plotsTR .mini >> nth=0")
    expect(pg.locator("#ampliar")).to_be_visible()
    pg.click("#ampliar .amp-fechar")
    expect(pg.locator("#ampliar")).to_be_hidden()
    pg.select_option("#nucleoFilter", "Descarte")
    assert pg.locator("#topTable tbody tr").count() > 0
    assert "painel de projetos" in pg.text_content(".versao-antiga")
    # título malicioso + arquivo inválido
    x = tmp_path / "lens-export.csv"
    x.write_text('Title,Publication Year,Abstract,Keywords,Citing Works Count,DOI,Source Title\n'
                 '"<img src=x onerror=""window.__xss=1"">Flood forecasting LSTM",2020,rainfall river deep learning flood '
                 'prediction,,3,10.1000/x,W\n', encoding="utf-8")
    pg.set_input_files("#fileInput", [str(x)])
    pg.click("#runBtn")
    expect(pg.locator("#status")).not_to_have_text("Concluído.", timeout=30000)
    expect(pg.locator("#status")).to_have_text("Concluído.", timeout=120000)
    assert pg.evaluate("() => window.__xss") is None and "<img src=x" in pg.text_content("#topTable")
    ruim = tmp_path / "ruim" / "lens-export.csv"
    ruim.parent.mkdir()
    ruim.write_bytes(b"\x00\x01binario")
    pg.set_input_files("#fileInput", [str(ruim)])
    pg.click("#runBtn")
    expect(pg.locator("#status")).to_contain_text("bytes nulos", timeout=60000)
    assert [e for e in pg.erros if "422" not in e] == []      # o 422 esperado aparece como erro de rede no console


@pytest.mark.parametrize("caminho", ["/", "/triagem_rapida.php"])
def test_tema_segue_o_sistema_e_alterna_manualmente(base, navegador, caminho):
    """Tema claro/escuro: padrão = preferência do sistema; o botão alterna e a escolha persiste.
    Só apresentação (CSS); nenhum handler inline e nenhum erro/violação de CSP."""
    fundo = "() => getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()"
    for esquema, esperado in (("light", "#f8fafc"), ("dark", "#0f172a")):
        ctx = navegador.new_context(color_scheme=esquema)
        pg = ctx.new_page()
        erros = []
        pg.on("pageerror", lambda e, erros=erros: erros.append(str(e)))
        pg.on("console", lambda m, erros=erros: erros.append(m.text) if m.type == "error" else None)
        pg.goto(base + caminho)
        assert pg.evaluate(fundo) == esperado
        botao = pg.locator(".tema-btn")
        expect(botao).to_have_text("Tema: automático")
        assert botao.get_attribute("onclick") is None
        botao.click()
        expect(botao).to_have_text("Tema: claro")
        assert pg.evaluate(fundo) == "#f8fafc"
        botao.click()
        expect(botao).to_have_text("Tema: escuro")
        assert pg.evaluate(fundo) == "#0f172a"
        pg.reload()  # a escolha manual persiste (localStorage)
        expect(pg.locator(".tema-btn")).to_have_text("Tema: escuro")
        assert pg.evaluate(fundo) == "#0f172a"
        pg.locator(".tema-btn").click()  # volta ao automático
        expect(pg.locator(".tema-btn")).to_have_text("Tema: automático")
        assert pg.evaluate(fundo) == esperado
        assert erros == []
        ctx.close()


def test_tabela_paginacao_colunas_e_rotulos(base, pagina):
    """Só exibição: tabela longa paginada no navegador (todas as linhas continuam no HTML), com escolha de
    linhas por página e de colunas, ambas lembradas no navegador; sem rolagem vertical própria (só a da
    página); rótulos de indicadores com "_" aparecem com espaços e quebram dentro do quadro."""
    pg = pagina
    pg.goto(base + "/")
    desenhar = """() => { document.getElementById('msg').innerHTML =
        tabela(Array.from({length: 60}, (_, i) => ({id: i + 1, titulo: 'Título longo '.repeat(8), doi: '10.1/x' + i,
                                                     ano: 2020, citacoes: i})))
        + kpis({registros_sem_doi_descartados: 539}); }"""
    pg.evaluate(desenhar)
    assert pg.locator("#msg tbody tr").count() == 60
    expect(pg.locator("#msg tbody tr:visible")).to_have_count(25)
    expect(pg.locator("#msg .pinfo")).to_have_text("1–25 de 60")
    expect(pg.locator("#msg [data-pag='-1']")).to_be_disabled()
    pg.click("#msg [data-pag='1']")
    pg.click("#msg [data-pag='1']")
    expect(pg.locator("#msg .pinfo")).to_have_text("51–60 de 60")
    expect(pg.locator("#msg tbody tr:visible")).to_have_count(10)
    expect(pg.locator("#msg [data-pag='1']")).to_be_disabled()
    # linhas por página: "todas" esconde a navegação e não cria rolagem vertical dentro da tabela
    pg.select_option("#msg [data-porpag]", "0")
    expect(pg.locator("#msg tbody tr:visible")).to_have_count(60)
    expect(pg.locator("#msg .pager")).to_be_hidden()
    assert pg.evaluate("() => { const t = document.querySelector('#msg .tabela'); return t.scrollHeight <= t.clientHeight + 1; }")
    pg.select_option("#msg [data-porpag]", "50")
    expect(pg.locator("#msg .pinfo")).to_have_text("1–50 de 60")
    # colunas: ocultar "doi" e "titulo"
    pg.click("#msg .colsel summary")
    pg.uncheck("#msg [data-col='2']")
    pg.uncheck("#msg [data-col='1']")
    expect(pg.locator("#msg .colsel summary")).to_have_text("Colunas (3/5)")
    expect(pg.locator("#msg thead th:visible")).to_have_count(3)
    assert pg.locator("#msg tbody tr:first-child td:visible").count() == 3
    # as escolhas valem ao redesenhar (localStorage)
    pg.reload()
    pg.evaluate(desenhar)
    expect(pg.locator("#msg .pinfo")).to_have_text("1–50 de 60")
    expect(pg.locator("#msg thead th:visible")).to_have_count(3)
    pg.click("#msg .colsel summary")
    pg.click("#msg [data-cols='todas']")
    expect(pg.locator("#msg thead th:visible")).to_have_count(5)
    assert pg.locator("#msg td.longo").count() == 60
    expect(pg.locator("#msg tbody tr:first-child td[data-c='3']")).to_have_text("2020")  # ano sem separador
    pg.click("h2")  # clicar fora fecha o menu de colunas
    expect(pg.locator("#msg .colmenu")).to_be_hidden()
    rotulo = pg.locator("#msg .kpi .l")
    expect(rotulo).to_have_text("registros sem doi descartados")
    assert pg.evaluate("() => { const l = document.querySelector('#msg .kpi .l'); return l.scrollWidth <= l.clientWidth; }")
    assert pg.erros == []


def test_termos_do_projeto_vem_da_receita_e_voltar_da_triagem_rapida(base, pagina):
    """Os campos de termos da triagem de projeto vêm preenchidos com a receita do modo (ação 'receita',
    lida do pacote Python) e podem ser restaurados; a triagem rápida tem link de volta ao painel."""
    from cientometria.config import Config
    pg = pagina
    pg.goto(base + "/")
    original = ", ".join(Config.do_modo("original").exclusao)
    expect(pg.locator("#tmExcl")).to_have_value(original)
    assert pg.input_value("#tmTema").startswith(Config.do_modo("original").nucleo["flood_prediction"][0])
    # editar e depois "recarregar listas do modo" volta à receita (seção oculta sem projeto: evento direto)
    pg.fill("#tmExcl", "editado", force=True)
    pg.dispatch_event("#btReceita", "click")
    expect(pg.locator("#tmExcl")).to_have_value(original)
    assert not pg.is_checked("#tTermos")  # só aplica se a pessoa marcar
    pg.goto(base + "/triagem_rapida.php")
    pg.click("a.voltar")
    expect(pg.locator("nav h1")).to_be_visible()
    assert pg.erros == []


def test_tabela_larga_nao_alarga_a_pagina_em_janela_estreita(base, navegador):
    """Só exibição: numa janela estreita, uma tabela com muitas colunas rola dentro do próprio quadro e
    não alarga a página; as caixas de termos da triagem continuam dentro da tela (quebram linha)."""
    ctx = navegador.new_context(viewport={"width": 800, "height": 900})
    pg = ctx.new_page()
    pg.goto(base + "/")
    pg.evaluate("""() => {
        document.querySelectorAll('.secao').forEach(s => s.classList.remove('ativa'));
        document.getElementById('s-triagem').classList.add('ativa');
        document.querySelector('#s-triagem details').open = true;
        document.getElementById('triagemOut').innerHTML = tabela([Object.fromEntries(
            Array.from({length: 14}, (_, i) => ['coluna_' + i, 'texto_longo_sem_espacos_'.repeat(2) + i]))]); }""")
    assert pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth")
    assert pg.evaluate("() => document.getElementById('tmTema').getBoundingClientRect().right <= innerWidth")
    assert pg.evaluate("() => { const t = document.querySelector('#triagemOut .tabela'); return t.scrollWidth > t.clientWidth; }")
    # lista de execuções (sem quadro com rolagem, para o menu "mais" não ser cortado): cabe no cartão
    pg.set_viewport_size({"width": 1000, "height": 900})
    pg.evaluate("""() => {
        document.querySelectorAll('.secao').forEach(s => s.classList.remove('ativa'));
        document.getElementById('s-execucoes').classList.add('ativa');
        renderExecucoes([0, 1, 2].map(i => ({id: 'b933f78028e' + i, data_hora_utc: '2026-12-11T17:08:42+00:00',
            rotulo: 'reexecução de 208d5d8cc8c7', modo: 'original', personalizada: i === 1, versao_metodo: 'original-2026.01',
            contagens: {unicos: 11547, corpus: 2068}, estratos: {a: 13, b: 494, p: 1508, d: 53}, origem_execucao: '208d5d8cc8c7'}))); }""")
    assert pg.evaluate("""() => { const t = document.querySelector('#tbExec table').getBoundingClientRect();
        const c = document.getElementById('tbExec').getBoundingClientRect(); return t.right <= c.right + 1; }""")
    expect(pg.locator("#tbExec tbody tr:first-child td").nth(1)).to_have_text("2026-12-11 17:08")
    ctx.close()

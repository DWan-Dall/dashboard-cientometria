<?php require __DIR__ . '/seguranca.php'; $csrf = seg_pagina(); ?>
<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="csrf-token" content="<?= htmlspecialchars($csrf, ENT_QUOTES) ?>" />
<title><?= htmlspecialchars(seg_app_nome(), ENT_QUOTES) ?></title>
<?php seg_tema_cabecalho(); ?>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
         background: linear-gradient(180deg,var(--bg2),var(--bg)); color:var(--text); }
  .app { display:grid; grid-template-columns: 240px 1fr; min-height:100vh; }
  nav { background:var(--nav); border-right:1px solid var(--borda); padding:16px 10px; position:sticky; top:0; height:100vh; overflow:auto; }
  nav h1 { font-size:16px; margin:4px 8px 4px; }
  nav .proj { font-size:12px; color:var(--muted); margin:0 8px 14px; min-height:16px; }
  nav button { display:block; width:100%; text-align:left; background:none; border:0; color:var(--text);
               padding:9px 10px; border-radius:8px; cursor:pointer; font-size:14px; }
  nav button.ativo { background:var(--realce); color:var(--accent); }
  nav button:disabled { color:var(--desab); cursor:not-allowed; }
  nav a { display:block; color:var(--muted); font-size:12px; margin:18px 10px 0; }
  main { padding:20px 24px 80px; max-width:1300px; min-width:0; }
  .card { background:var(--card-a); border:1px solid var(--borda2); border-radius:14px; padding:16px; margin-bottom:16px; }
  h2 { margin:0 0 12px; font-size:20px; } h3 { margin:14px 0 8px; font-size:15px; }
  p, .small { color:var(--muted); font-size:13px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(170px,1fr)); gap:10px; }
  .kpi { padding:10px; border-radius:10px; background:var(--campo); border:1px solid var(--borda); }
  .kpi { min-width:0; }
  .kpi .l { color:var(--muted); font-size:12px; overflow-wrap:anywhere; line-height:1.3; } .kpi .v { font-size:24px; font-weight:700; }
  .btn { background:var(--btn); color:var(--btn-texto); border:0; border-radius:9px; font-weight:700; padding:8px 13px; cursor:pointer; }
  .btn.sec { background:var(--realce); color:var(--text); border:1px solid var(--borda); }
  .btn:disabled { opacity:.5; cursor:not-allowed; }
  input, select, textarea { background:var(--campo); color:var(--text); border:1px solid var(--borda); border-radius:8px; padding:7px; font:inherit; }
  label { font-size:13px; color:var(--text2); }
  .row { display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin:8px 0; }
  table { width:100%; border-collapse:collapse; font-size:12.5px; }
  th, td { border-bottom:1px solid var(--borda2); padding:6px; text-align:left; vertical-align:top; overflow-wrap:break-word; }
  td.longo { min-width:280px; max-width:520px; }
  th { white-space:nowrap; }
  th { color:var(--text2); position:sticky; top:0; background:var(--card); }
  .tabela { overflow-x:auto; border:1px solid var(--borda2); border-radius:10px; scrollbar-color:var(--borda) transparent; }
  .tabbarra { display:flex; gap:12px; align-items:center; justify-content:flex-end; flex-wrap:wrap; margin:6px 0; font-size:12px; color:var(--muted); }
  .tabbarra .btn { padding:4px 10px; font-size:12px; }
  .tabbarra select { padding:3px 5px; }
  .pager { display:flex; gap:8px; align-items:center; }
  .pager[hidden] { display:none; }
  .colsel { position:relative; margin-right:auto; }
  .colsel summary { list-style:none; display:inline-block; }
  .colsel summary::-webkit-details-marker { display:none; }
  .colmenu { position:absolute; z-index:5; left:0; top:calc(100% + 4px); background:var(--card); border:1px solid var(--borda);
             border-radius:10px; padding:8px 10px; min-width:220px; max-height:340px; overflow:auto; box-shadow:var(--sombra); }
  .colmenu label { display:block; padding:3px 0; color:var(--text); white-space:nowrap; }
  .colmenu .btn { margin-top:6px; }
  #tbExec th { white-space:normal; }
  #tbExec .nw { white-space:nowrap; }
  #tbExec td .small, #tbExec td .tag { overflow-wrap:anywhere; }
  #filtroEstrato { gap:6px; margin:6px 0 10px; }
  #filtroEstrato .btn.ativo { background:var(--accent); color:var(--btn-texto); border-color:var(--accent); }
  .mais { display:inline-block; position:relative; }
  .mais summary { list-style:none; display:inline-block; }
  .mais summary::-webkit-details-marker { display:none; }
  .mais .colmenu { left:auto; right:0; padding:4px; min-width:270px; }
  .mais .colmenu button { all:unset; box-sizing:border-box; display:block; width:100%; padding:6px 8px; border-radius:6px; cursor:pointer;
                          color:var(--text); white-space:normal; }
  .mais .colmenu button:hover, .mais .colmenu button:focus-visible { background:var(--realce); }
  .mais .colmenu button span { display:block; font-size:12px; color:var(--muted); }
  .aviso { border-left:4px solid var(--warn); background:var(--aviso-bg); padding:10px 12px; border-radius:8px; font-size:13px; margin:10px 0; }
  .erro { border-left:4px solid var(--bad); background:var(--erro-bg); padding:10px 12px; border-radius:8px; font-size:13px; }
  .okb { color:var(--ok); } .badb { color:var(--bad); }
  .tag { display:inline-block; padding:2px 7px; border-radius:99px; background:var(--realce); font-size:11px; margin-right:4px; }
  .imgs { display:grid; grid-template-columns:repeat(auto-fill,minmax(520px,1fr)); gap:12px; }
  .gal { margin:0; display:grid; grid-template-columns:240px 1fr; gap:14px; align-items:start;
         border:1px solid var(--borda); border-radius:10px; padding:10px; background:var(--card-a); }
  .gal .mini { all:unset; cursor:zoom-in; display:block; width:240px; height:170px; background:#fff; border-radius:8px;
               border:1px solid var(--borda); box-sizing:border-box; }
  .gal .mini:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
  .gal .mini img { width:100%; height:100%; object-fit:contain; display:block; }
  .gal figcaption { font-size:14px; font-weight:600; margin-bottom:4px; }
  .gal figcaption a { color:var(--accent); font-size:12px; font-weight:400; }
  .gal .leitura { font-size:13px; color:var(--text2); }
  .gal .leitura p { margin:4px 0; }
  .gal .leitura b { color:var(--text); }
  .gal .leitura ul { margin:2px 0 6px 18px; padding:0; }
  .gal .leitura li { margin:2px 0; }
  .gal details summary { cursor:pointer; color:var(--accent); font-size:13px; }
  @media (max-width:700px) { .imgs { grid-template-columns:1fr; } .gal { grid-template-columns:1fr; } .gal .mini { width:100%; } }
  .ampliar { max-width:96vw; max-height:94vh; padding:10px; border:1px solid var(--borda); border-radius:10px; background:var(--card); color:var(--text); }
  .ampliar img { background:#fff; border-radius:6px; }
  .ampliar::backdrop { background:rgba(0,0,0,.7); }
  .ampliar img { max-width:92vw; max-height:82vh; display:block; margin:8px auto 0; }
  .amp-topo { display:flex; gap:12px; align-items:center; flex-wrap:wrap; }
  .amp-topo .amp-titulo { flex:1; }
  .amp-topo a { color:var(--accent); }
  .termos label { display:block; margin:6px 0; }
  .termos textarea { display:block; width:100%; margin-top:3px; }
  .fx { display:inline-block; margin-top:4px; padding:1px 8px; border-radius:99px; font-size:11px; font-weight:700; white-space:nowrap; }
  .fx-A { background:rgba(34,197,94,.15); color:var(--nA); } .fx-B { background:rgba(56,189,248,.15); color:var(--nB); }
  .fx-P { background:rgba(245,158,11,.15); color:var(--nP); } .fx-D { background:rgba(239,68,68,.15); color:var(--nD); }
  .downloads { display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:10px; margin-bottom:12px; }
  .download { display:flex; flex-direction:column; gap:4px; text-align:left; padding:12px; border-radius:10px; border:1px solid var(--borda);
              background:var(--campo); color:var(--text); text-decoration:none; font:inherit; cursor:pointer; }
  .download:hover { border-color:var(--accent); }
  details > summary { cursor:pointer; margin:6px 0; }
  .secao { display:none; } .secao.ativa { display:block; }
  pre { white-space:pre-wrap; font-size:12px; background:var(--campo); padding:10px; border-radius:8px; }
  @media (max-width: 800px) { .app { grid-template-columns:1fr; } nav { position:static; height:auto; } }
</style>
</head>
<body>
<div class="app">
  <nav>
    <h1><?= htmlspecialchars(seg_app_nome(), ENT_QUOTES) ?></h1>
    <div style="margin:0 8px 10px"><?= seg_tema_botao() ?></div>
    <div class="proj" id="projAtual">nenhum projeto aberto</div>
    <button data-s="projetos" class="ativo">1. Projetos</button>
    <button data-s="importacao" data-p>2. Importação e diagnóstico</button>
    <button data-s="triagem" data-p>3. Triagem (método)</button>
    <button data-s="robustez" data-p>4. Robustez e modos</button>
    <button data-s="bibliometria" data-p>5. Análises bibliométricas</button>
    <button data-s="execucoes" data-p>6. Execuções e comparação</button>
    <button data-s="relatorios" data-p>7. Relatórios</button>
    <a href="triagem_rapida.php" title="Primeira versão do sistema: triagem avulsa, sem projeto, histórico ou relatórios">Triagem rápida — 1ª versão (sem projeto) →</a>
  </nav>
  <main>
    <div class="aviso"><b>Aviso metodológico.</b> A triagem é automática (casamento de termos + escore ponderado), sem revisão
      manual registro a registro. Escores 0–100 são relativos ao corpus (min–max). Nenhum modo deve ser escolhido para atingir uma
      quantidade predeterminada de artigos. Todos os cálculos são feitos pelo pacote Python <code>cientometria</code>.</div>
    <div id="msg"></div>

    <!-- 1. PROJETOS -->
    <section class="secao ativa" id="s-projetos">
      <div class="card"><h2>Projetos</h2>
        <div class="row">
          <input id="pNome" placeholder="Nome do projeto" style="min-width:260px">
          <input id="pDesc" placeholder="Descrição" style="flex:1; min-width:260px">
          <input id="pFontes" placeholder="Fontes bibliográficas (ex.: Scopus, Lens)" style="min-width:260px">
          <button class="btn" id="btCriar">Criar projeto</button>
        </div>
        <div id="tbProjetos"></div>
      </div>
      <div class="card" id="cardProjeto" style="display:none"><h2 id="tProjeto"></h2><div id="infoProjeto"></div>
        <h3>Histórico</h3><div id="tbHistorico"></div></div>
    </section>

    <!-- 2. IMPORTAÇÃO -->
    <section class="secao" id="s-importacao">
      <div class="card"><h2>Importação</h2>
        <p>Formatos: CSV, TSV, TXT, XLSX, RIS, BibTeX e WoS (texto). Bases identificadas automaticamente pelas colunas: Scopus, Web of
          Science, Lens, IEEE Xplore, SciELO, OpenAlex; outras usam o mapeamento genérico. Cada arquivo é guardado com seu SHA-256 e
          nunca é sobrescrito. Para reproduzir o artigo, use os 8 nomes originais (ex.: <code>lens-export.csv</code>).</p>
        <div class="row">
          <input type="file" id="fArquivos" multiple accept=".csv,.tsv,.txt,.xlsx,.xls,.ris,.bib,.bibtex,.nbib">
          <label>Tipo de base: <select id="fBase"><option value="">detectar</option><option>lens</option><option>scopus</option>
            <option>ieee</option><option>scielo</option><option>wos</option><option>openalex</option><option>generico</option></select></label>
          <button class="btn" id="btImportar">Importar</button>
        </div>
        <div id="tbArquivos"></div>
      </div>
      <div class="card"><h2>Diagnóstico das exportações</h2>
        <div class="row"><label>Leitura conforme o modo: <select id="dModo"><option value="original">original</option>
          <option value="variante_exclusao">variante_exclusao</option><option value="corrigida">corrigida</option></select></label>
          <button class="btn sec" id="btDiag">Diagnosticar</button></div>
        <div id="diagOut"></div>
      </div>
    </section>

    <!-- 3. TRIAGEM -->
    <section class="secao" id="s-triagem">
      <div class="card"><h2>Executar a triagem</h2>
        <div class="row">
          <label>Modo: <select id="tModo">
            <option value="original">original — reproduz o procedimento de jan/2026</option>
            <option value="variante_exclusao">variante_exclusao — só a exclusão dam/dike/levee muda</option>
            <option value="corrigida">corrigida — correções técnicas (muda os números)</option></select></label>
          <input id="tRotulo" placeholder="Rótulo da execução (opcional)" style="min-width:240px">
        </div>
        <details><summary class="small">Parâmetros (alterar torna a execução “personalizada” e isso fica no manifesto)</summary>
          <div class="row">Pesos: <label>C* <input id="wC" type="number" step="0.01" value="0.35" style="width:70px"></label>
            <label>R* <input id="wR" type="number" step="0.01" value="0.20" style="width:70px"></label>
            <label>T* <input id="wT" type="number" step="0.01" value="0.30" style="width:70px"></label>
            <label>A* <input id="wA" type="number" step="0.01" value="0.15" style="width:70px"></label></div>
          <div class="row">Cortes: <label>Núcleo A ≥ <input id="cA" type="number" value="70" style="width:70px"></label>
            <label>Núcleo B ≥ <input id="cB" type="number" value="50" style="width:70px"></label>
            <label>Periférico ≥ <input id="cP" type="number" value="30" style="width:70px"></label></div>
          <div class="row"><label>Sorteios de sensibilidade <input id="nSens" type="number" value="2000" style="width:90px"></label></div>
          <div class="row"><label><input type="checkbox" id="tPers"> aplicar estes pesos/cortes (senão, os da receita do modo)</label></div>
          <div class="termos">
            <div class="row"><b class="small">Termos (separe por vírgula; cada campo vem preenchido com a lista do modo escolhido)</b>
              <button class="btn sec" id="btReceita" type="button">recarregar listas do modo</button></div>
            <label>Tema (ex.: inundação + previsão) <textarea id="tmTema" rows="3"></textarea></label>
            <label>Métodos / abordagem <textarea id="tmMetodo" rows="2"></textarea></label>
            <label>Dados tipo A (ex.: hidrológicos) <textarea id="tmDadosA" rows="2"></textarea></label>
            <label>Dados tipo B (ex.: geoespaciais) <textarea id="tmDadosB" rows="2"></textarea></label>
            <label>Exclusão <textarea id="tmExcl" rows="2"></textarea></label>
            <div class="row"><label><input type="checkbox" id="tTermos"> aplicar estes termos (senão, os da receita do modo). A
              execução fica “personalizada” e as listas usadas ficam no manifesto.</label></div>
          </div>
        </details>
        <div class="row"><label><input type="checkbox" id="tNormKw"> normalizar variantes de palavras-chave (hífen/espaço,
          plural, siglas) na coocorrência e no mapa temático</label>
          <span class="small">desligado por padrão; não altera triagem, corpus nem estratos; fica registrado no manifesto e no relatório</span></div>
        <div class="row"><textarea id="tObs" rows="2" style="width:100%" placeholder="Justificativa / observações (registradas no manifesto)"></textarea></div>
        <div class="row"><button class="btn" id="btExec">Executar</button><span class="small" id="tStatus"></span></div>
      </div>
      <div id="triagemOut"></div>
    </section>

    <!-- 4. ROBUSTEZ -->
    <section class="secao" id="s-robustez">
      <div class="card"><h2>Comparação entre modos</h2>
        <p>Executa os três modos sobre os mesmos arquivos para mostrar a diferença entre eles (não para escolher um).</p>
        <button class="btn sec" id="btModos">Comparar modos</button><div id="modosOut"></div></div>
      <div class="card"><h2>Diagnósticos e sensibilidade da última execução aberta</h2><div id="robOut"><p>Abra uma execução.</p></div></div>
    </section>

    <!-- 5. BIBLIOMETRIA -->
    <section class="secao" id="s-bibliometria">
      <div class="card"><h2>Análises bibliométricas</h2><p>Calculadas sobre o corpus da execução aberta. Tabelas truncadas em 50 linhas
        (arquivos completos em Relatórios).</p>
        <div class="row"><select id="bSel"></select></div><div id="bibOut"></div></div>
      <div class="card"><h2>Gráficos e leitura guiada</h2>
        <p class="small">Todos os gráficos saem no padrão de publicação (PNG 300 dpi, rodapé "Fonte: Elaborado pelos autores com
          <?= htmlspecialchars(seg_app_nome(), ENT_QUOTES) ?> &lt;versão&gt;, execução &lt;id&gt;."). Clique na miniatura para ampliar.
          Ao lado de cada um: o que ele mostra, números desta execução calculados pelo pacote Python e perguntas para
          examinar os dados — não são conclusões prontas.</p>
        <p class="small">As figuras marcadas <span class="tag">formato do capítulo</span> são análises próprias do capítulo
          (categorias tecnológicas e mapa temático, com tabelas em resultados.xlsx e em <code>relatorios/figuras_capitulo/</code>),
          não versões reformatadas dos outros gráficos. Nenhuma delas altera o método.</p>
        <div class="imgs" id="imgs"></div><p class="small" id="semCap"></p></div>
    </section>

    <!-- 6. EXECUÇÕES -->
    <section class="secao" id="s-execucoes">
      <div class="card"><h2>Execuções do projeto</h2>
        <p class="small"><b>Abrir</b> carrega a execução nas abas 4, 5 e 7. Em <b>mais ▾</b>: <b>Exportar ZIP</b> baixa a execução completa
          (resultados, diagnósticos, bibliometria, gráficos, relatórios, manifesto com SHA-256 de cada arquivo); <b>Prévia do ZIP</b>
          lista os arquivos e o tamanho que o ZIP teria, sem gerar nada. <b>Verificar</b> reconfere os SHA-256 e o hash do corpus. <b>Reexecutar</b> cria uma
          execução NOVA (novo ID) com os mesmos arquivos e parâmetros, referenciando a de origem; exige as exportações originais.</p>
        <label class="small"><input type="checkbox" id="exEntradas" checked> incluir no ZIP as exportações bibliográficas originais
          (verifique a licença de cada base antes de compartilhar; sem elas o pacote permite conferir, mas não reexecutar)</label>
        <div id="tbExec"></div>
        <div class="row"><label>A <select id="cmpA"></select></label><label>B <select id="cmpB"></select></label>
          <button class="btn sec" id="btCmp">Comparar</button></div><div id="cmpOut"></div></div>
      <div class="card"><h2>Importar ZIP de execução</h2>
        <p class="small">O pacote é validado (estrutura, caminhos, tamanhos, SHA-256 de cada arquivo) e o inventário é mostrado
          <b>antes</b> de qualquer alteração no projeto. <b>Restaurar</b> recupera os resultados como foram calculados, com o ID e a
          procedência originais, sem recalcular nada.</p>
        <div class="row"><input type="file" id="fPacote" accept=".zip"><button class="btn" id="btPacote">Importar ZIP</button></div>
        <div id="pacoteOut"></div></div>
    </section>

    <!-- 7. RELATÓRIOS -->
    <section class="secao" id="s-relatorios">
      <div class="card"><h2>Relatórios da execução aberta</h2><div id="relOut"><p>Abra uma execução.</p></div></div>
    </section>
  </main>
</div>
<dialog id="ampliar" class="ampliar"><div class="amp-topo"><b class="amp-titulo"></b>
  <a class="amp-abrir" href="#" target="_blank" rel="noopener">abrir em nova aba ↗</a>
  <button type="button" class="btn sec amp-fechar">Fechar ✕</button></div><img alt=""></dialog>
<script nonce="<?= htmlspecialchars(seg_nonce(), ENT_QUOTES) ?>">
const CSRF = document.querySelector('meta[name="csrf-token"]').content;
const E = {projeto: null, execucao: null, dados: null};
const $ = id => document.getElementById(id);
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = v => typeof v === 'number' ? v.toLocaleString('pt-BR', {maximumFractionDigits: 3}) : esc(v);

function msg(t, tipo='aviso') { $('msg').innerHTML = t ? `<div class="${tipo}">${t}</div>` : ''; }
async function api(acao, dados = {}, form = null) {
  const h = {'X-CSRF-Token': CSRF};
  const r = await fetch('api.php?acao=' + encodeURIComponent(acao), form ? {method:'POST', headers:h, body:form, credentials:'same-origin'}
    : {method:'POST', headers:{...h, 'Content-Type':'application/json'}, body: JSON.stringify(dados), credentials:'same-origin'});
  const t = await r.text(); let j;
  try { j = JSON.parse(t); } catch (_) { throw new Error('Resposta não-JSON: ' + t.slice(0, 300)); }
  if (j.erro) throw new Error(j.erro);
  return j;
}
// Tabelas: só exibição. Todas as linhas recebidas ficam no HTML; a paginação e a escolha de colunas só
// ocultam linhas/células no navegador. Preferências (linhas por página; colunas ocultas por tipo de tabela)
// ficam no localStorage, com try/catch. Controles por delegação de eventos (sem handlers inline: CSP).
const OPCOES_PAGINA = [10, 25, 50, 100, 0];  // 0 = todas
function prefLer(k, padrao) { try { const v = localStorage.getItem(k); return v === null ? padrao : JSON.parse(v); } catch (_) { return padrao; } }
function prefGravar(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (_) { /* sem armazenamento: só nesta tela */ } }
const chaveColunas = cols => 'tab.cols.' + cols.join('|');
function porPagina() { const n = prefLer('tab.porPagina', 25); return OPCOES_PAGINA.includes(n) ? n : 25; }
// anos e identificadores sem separador de milhar (2020, não 2.020)
const SEM_MILHAR = /^(year|ano|id|id_.*|.*_id|registro|linha)$/i;
function celula(v, i, oculta, col) {
  const t = typeof v === 'object' && v !== null ? JSON.stringify(v) : (typeof v === 'number' && SEM_MILHAR.test(col) ? String(v) : v);
  const longo = typeof t === 'string' && t.length > 60;
  return `<td data-c="${i}"${longo ? ' class="longo"' : ''}${oculta ? ' hidden' : ''}>${typeof v === 'object' && v !== null ? esc(t) : fmt(t)}</td>`;
}
// selo do estrato (faixa) abaixo do título: só exibição do valor já calculado pelo pacote Python
const CLASSE_FAIXA = {'Núcleo A': 'A', 'Núcleo B': 'B', 'Periférico': 'P', 'Descarte': 'D'};
function tituloComFaixa(v, l) {
  const f = l.fascia ?? l.faixa ?? l.estrato;
  return esc(v) + (f ? `<br><span class="fx fx-${CLASSE_FAIXA[f] || 'D'}">${esc(f)}</span>` : '');
}
// `render` (opcional): {coluna: (valor, linha) => HTML JÁ ESCAPADO}
// `padraoOcultas` (opcional): colunas ocultas enquanto a pessoa não escolher outras (só na tela)
function tabela(linhas, colunas, render, padraoOcultas) {
  if (!linhas || !linhas.length) return '<p class="small">sem dados</p>';
  colunas = colunas || Object.keys(linhas[0]);
  const ocultas = new Set(prefLer(chaveColunas(colunas), padraoOcultas || []));
  const oc = colunas.map(c => ocultas.has(c) && ocultas.size < colunas.length);
  const pp = porPagina(), lim = pp || linhas.length;
  const corpo = linhas.map((l, i) => `<tr${i >= lim ? ' hidden' : ''}>${colunas.map((c, j) => render && render[c] ? `<td data-c="${j}" class="longo"${oc[j] ? ' hidden' : ''}>${render[c](l[c], l)}</td>` : celula(l[c], j, oc[j], c)).join('')}</tr>`).join('');
  const t = `<div class="tabela"><table><thead><tr>${colunas.map((c, j) => `<th data-c="${j}"${oc[j] ? ' hidden' : ''}>${esc(c)}</th>`).join('')}</tr></thead><tbody>${corpo}</tbody></table></div>`;
  const comPagina = linhas.length > OPCOES_PAGINA[0], comColunas = colunas.length > 4;
  if (!comPagina && !comColunas) return t;
  let barra = '<div class="tabbarra">';
  if (comColunas) barra += `<details class="colsel"><summary class="btn sec">Colunas (${oc.filter(x => !x).length}/${colunas.length})</summary><div class="colmenu">`
    + colunas.map((c, j) => `<label><input type="checkbox" data-col="${j}"${oc[j] ? '' : ' checked'}> ${esc(c)}</label>`).join('')
    + '<button class="btn sec" data-cols="todas">mostrar todas</button></div></details>';
  if (comPagina) barra += `<label class="small">Linhas por página <select data-porpag>${OPCOES_PAGINA.map(n =>
    `<option value="${n}"${n === pp ? ' selected' : ''}>${n || 'todas'}</option>`).join('')}</select></label>`
    + `<span class="pager"><button class="btn sec" data-pag="-1">‹ anterior</button><span class="pinfo"></span>`
    + `<button class="btn sec" data-pag="1">próxima ›</button></span>`;
  barra += '</div>';
  return `<div class="tabbox" data-pagina="0" data-colunas="${esc(JSON.stringify(colunas))}">${barra}${t}</div>`;
}
function atualizarPagina(w) {
  const linhas = w.querySelectorAll('tbody tr'), n = linhas.length;
  if (!w.querySelector('[data-porpag]')) return;
  const pp = Number(w.querySelector('[data-porpag]').value) || n, ult = Math.max(0, Math.ceil(n / pp) - 1);
  const p = Math.min(ult, Math.max(0, Number(w.dataset.pagina)));
  w.dataset.pagina = p;
  linhas.forEach((tr, i) => { tr.hidden = i < p * pp || i >= (p + 1) * pp; });
  w.querySelector('.pinfo').textContent = `${(p * pp + 1).toLocaleString('pt-BR')}–${Math.min(n, (p + 1) * pp).toLocaleString('pt-BR')} de ${n.toLocaleString('pt-BR')}`;
  w.querySelector('[data-pag="-1"]').disabled = p === 0;
  w.querySelector('[data-pag="1"]').disabled = p === ult;
  w.querySelector('.pager').hidden = ult === 0;
}
function paginar(b) {
  const w = b.closest('.tabbox'); if (!w) return;
  w.dataset.pagina = Number(w.dataset.pagina) + Number(b.dataset.pag);
  atualizarPagina(w);
  if (w.getBoundingClientRect().top < 0) w.scrollIntoView({block: 'start'});
}
function aplicarColunas(w) {
  const colunas = JSON.parse(w.dataset.colunas), caixas = [...w.querySelectorAll('[data-col]')];
  if (caixas.every(c => !c.checked)) caixas[0].checked = true;  // ao menos uma coluna visível
  const ocultas = caixas.filter(c => !c.checked).map(c => colunas[Number(c.dataset.col)]);
  prefGravar(chaveColunas(colunas), ocultas);
  caixas.forEach(c => w.querySelectorAll(`[data-c="${c.dataset.col}"]`).forEach(el => { el.hidden = !c.checked; }));
  w.querySelector('.colsel summary').textContent = `Colunas (${colunas.length - ocultas.length}/${colunas.length})`;
}
document.addEventListener('change', ev => {
  const w = ev.target.closest('.tabbox'); if (!w) return;
  if (ev.target.matches('[data-porpag]')) {
    const n = Number(ev.target.value); prefGravar('tab.porPagina', n);
    // vale para todas as tabelas abertas
    document.querySelectorAll('.tabbox [data-porpag]').forEach(sel => { sel.value = String(n); const x = sel.closest('.tabbox'); x.dataset.pagina = 0; atualizarPagina(x); });
  } else if (ev.target.matches('[data-col]')) aplicarColunas(w);
});
new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(nd => {
  if (nd.nodeType !== 1) return;
  (nd.matches('.tabbox') ? [nd] : [...nd.querySelectorAll('.tabbox')]).forEach(atualizarPagina);
}))).observe(document.body, {childList: true, subtree: true});
// rótulos dos indicadores: chave com "_" exibida com espaços (só apresentação; a chave não muda)
function kpis(obj) { return `<div class="grid">${Object.entries(obj).map(([k, v]) => `<div class="kpi"><div class="l" title="${esc(k)}">${esc(k.replaceAll('_', ' '))}</div><div class="v">${fmt(v)}</div></div>`).join('')}</div>`; }
function seguro(fn) { return async (...a) => { try { msg(''); await fn(...a); } catch (e) { msg(esc(e.message), 'erro'); } }; }

document.querySelectorAll('nav button').forEach(b => b.onclick = () => {
  if (b.disabled) return;
  document.querySelectorAll('nav button').forEach(x => x.classList.toggle('ativo', x === b));
  document.querySelectorAll('.secao').forEach(s => s.classList.toggle('ativa', s.id === 's-' + b.dataset.s));
});
function habilitar() { document.querySelectorAll('nav button[data-p]').forEach(b => b.disabled = !E.projeto); }

// ---- projetos ----
const carregarProjetos = seguro(async () => {
  const j = await api('listar_projetos');
  $('tbProjetos').innerHTML = j.projetos.length ? `<table><thead><tr><th>projeto</th><th>descrição</th><th>arquivos</th><th>execuções</th><th></th></tr></thead><tbody>${
    j.projetos.map(p => `<tr><td>${esc(p.nome)}<br><span class="small">${esc(p.slug)}</span></td><td>${esc(p.descricao)}</td><td>${p.n_arquivos}</td><td>${p.n_execucoes}</td>
    <td><button class="btn sec" data-acao="abrirProjeto" data-arg="${esc(p.slug)}">abrir</button></td></tr>`).join('')}</tbody></table>` : '<p class="small">Nenhum projeto.</p>';
});
$('btCriar').onclick = seguro(async () => {
  if (!$('pNome').value.trim()) throw new Error('Informe o nome.');
  const j = await api('criar_projeto', {nome: $('pNome').value, descricao: $('pDesc').value,
    fontes_bibliograficas: $('pFontes').value.split(',').map(s => s.trim()).filter(Boolean)});
  await carregarProjetos(); await abrirProjeto(j.projeto.slug);
});
window.abrirProjeto = seguro(async slug => {
  const j = await api('projeto', {projeto: slug});
  E.projeto = slug; E.info = j; habilitar();
  $('projAtual').textContent = j.projeto.nome;
  $('cardProjeto').style.display = '';
  $('tProjeto').textContent = j.projeto.nome;
  $('infoProjeto').innerHTML = `<p>${esc(j.projeto.descricao)}</p><p class="small">Fontes: ${esc((j.projeto.fontes_bibliograficas || []).join(', ') || '—')} · criado em ${esc(j.projeto.criado_em)}</p>`
    + kpis({arquivos: j.arquivos.filter(a => a.ativo !== false).length, execuções: j.execucoes.length});
  $('tbHistorico').innerHTML = tabela(j.historico.slice().reverse());
  renderArquivos(j.arquivos); renderExecucoes(j.execucoes);
});

// ---- importação ----
function renderArquivos(arqs) {
  $('tbArquivos').innerHTML = arqs.length ? `<table><thead><tr><th>arquivo</th><th>SHA-256</th><th>bytes</th><th>base forçada</th><th>importado em</th><th>situação</th><th></th></tr></thead><tbody>${
    arqs.map(a => `<tr><td>${esc(a.nome)}</td><td><code>${esc(a.sha256.slice(0, 16))}…</code></td><td>${fmt(a.bytes)}</td><td>${esc(a.base || '—')}</td><td>${esc(a.importado_em)}</td>
      <td>${a.ativo === false ? 'desativado' : 'ativo'}</td><td>${a.ativo === false ? '' : `<button class="btn sec" data-acao="desativar" data-arg="${esc(a.id)}">desativar</button>`}</td></tr>`).join('')}</tbody></table>`
    : '<p class="small">Nenhum arquivo importado.</p>';
}
$('btImportar').onclick = seguro(async () => {
  const fs = $('fArquivos').files; if (!fs.length) throw new Error('Selecione arquivos.');
  const fd = new FormData(); for (const f of fs) fd.append('files[]', f);
  fd.append('projeto', E.projeto); fd.append('base', $('fBase').value);
  $('btImportar').disabled = true;
  try { const j = await api('importar', {}, fd); renderArquivos(j.arquivos); msg(`${j.importados.length} arquivo(s) importado(s).`); }
  finally { $('btImportar').disabled = false; }
});
window.desativar = seguro(async id => { const j = await api('remover_arquivo', {projeto: E.projeto, id}); renderArquivos(j.arquivos); });
$('btDiag').onclick = seguro(async () => {
  $('diagOut').innerHTML = '<p class="small">lendo…</p>';
  const j = await api('diagnosticar', {projeto: E.projeto, params: {modo: $('dModo').value}});
  let h = '<h3>Fontes</h3>' + tabela(j.fontes.map(f => ({arquivo: f.arquivo, base: f.rotulo, tipo: f.tipo, deteccao: f.deteccao,
    registros: f.registros, formato: f.formato, leitura: f.leitura, avisos: f.avisos.join('; ')})));
  h += '<h3>Campos usados pela triagem e % ausente</h3>' + tabela(j.campos);
  h += '<h3>Limitações conhecidas das exportações</h3>' + Object.entries(j.limitacoes).map(([b, l]) => `<p><b>${esc(b)}</b>: ${l.map(esc).join(' ') || '—'}</p>`).join('');
  $('diagOut').innerHTML = h;
});

// ---- triagem ----
// Preenche pesos, cortes e listas de termos com a receita do modo (lida do pacote Python; nada é calculado aqui).
async function carregarReceita() {
  const r = (await api('receita', {modo: $('tModo').value})).params, t = r.terms;
  $('wC').value = r.weights.c; $('wR').value = r.weights.r; $('wT').value = r.weights.t; $('wA').value = r.weights.a;
  $('cA').value = r.thresholds.nucleo_a; $('cB').value = r.thresholds.nucleo_b; $('cP').value = r.thresholds.periferico;
  $('tmTema').value = t.topic1.concat(t.topic2).join(', '); $('tmMetodo').value = t.method.join(', ');
  $('tmDadosA').value = t.input_a.join(', '); $('tmDadosB').value = t.input_b.join(', '); $('tmExcl').value = t.exclude.join(', ');
}
$('btReceita').onclick = seguro(carregarReceita);
$('tModo').addEventListener('change', seguro(carregarReceita));
$('btExec').onclick = seguro(async () => {
  const params = {modo: $('tModo').value, n_sensibilidade: Number($('nSens').value || 0),
                  normalizar_palavras_chave: $('tNormKw').checked};
  if ($('tPers').checked) {
    params.weights = {c: +$('wC').value, r: +$('wR').value, t: +$('wT').value, a: +$('wA').value};
    params.thresholds = {nucleo_a: +$('cA').value, nucleo_b: +$('cB').value, periferico: +$('cP').value};
  }
  if ($('tTermos').checked) {
    const lista = id => $(id).value.split(',').map(x => x.trim()).filter(Boolean);
    params.terms = {topic1: lista('tmTema'), method: lista('tmMetodo'), input_a: lista('tmDadosA'),
                    input_b: lista('tmDadosB'), exclude: lista('tmExcl')};
    if (!params.terms.topic1.length) throw new Error('Informe ao menos um termo de tema (ou desmarque "aplicar estes termos").');
  }
  $('btExec').disabled = true; $('tStatus').textContent = 'executando (pode levar minutos)…';
  try {
    const j = await api('executar', {projeto: E.projeto, params, rotulo: $('tRotulo').value, observacoes: $('tObs').value});
    $('tStatus').textContent = 'concluído: ' + j.manifesto.id;
    mostrarExecucao(j); await abrirProjeto(E.projeto);
  } finally { $('btExec').disabled = false; }
});
function mostrarExecucao(j) {
  E.execucao = j.pasta; E.dados = j;
  const m = j.manifesto, c = m.contagens;
  let h = `<div class="card"><h2>Execução ${esc(m.id)} <span class="tag">${esc(m.modo)}</span><span class="tag">${esc(m.versao_metodo)}</span>${
    m.configuracao_personalizada ? '<span class="tag" style="color:var(--warn)">personalizada</span>' : ''}</h2>`;
  h += kpis({registros: c.registros, 'sem DOI': c.sem_doi, 'duplicatas DOI': c.duplicatas_doi, 'após DOI': c.apos_doi,
    únicos: c.unicos, 'núcleo obrigatório': c.nucleo_obrigatorio, candidatos: c.candidatos_antes_da_exclusao,
    'excluídos (candidatos)': c.excluidos_entre_candidatos, corpus: c.corpus, ...m.estratos});
  if (!m.configuracao_personalizada && m.modo === 'original')
    h += `<p class="small">Para conferir com as referências históricas do artigo (16.845 → 11.547 → 2.068 → 13/494/1.508/53) é preciso usar as
      8 exportações originais; ver <code>python -m cientometria referencia</code> e docs/AUDITORIA.md. Divergência é achado a investigar, não meta.</p>`;
  if (Object.keys(m.alteracoes_em_relacao_a_receita || {}).length)
    h += '<h3>Alterações em relação à receita</h3>' + tabela(Object.entries(m.alteracoes_em_relacao_a_receita).map(([k, v]) => ({parametro: k, receita: v.receita, usado: v.usado})));
  h += '<h3>Fontes (ordem de processamento)</h3>' + tabela(m.fontes.map(f => ({arquivo: f.arquivo, base: f.rotulo, registros: f.registros, sha256: f.sha256.slice(0, 16) + '…', avisos: f.avisos.join('; ')})));
  h += '<h3>Corpus ordenado pelo escore</h3>' + '<p class="small">Colunas ocultas aqui continuam em todas as exportações (planilha, CSV, PDF, ZIP).</p>'
    + '<div class="row" id="filtroEstrato" role="group" aria-label="Filtrar por estrato"></div><div id="corpusTab"></div></div>';
  $('triagemOut').innerHTML = h;
  renderCorpus(j.corpus || [], '');
  // robustez
  const d = j.diagnosticos || {};
  let r = '<h3>Perdas no fluxo</h3>' + kpis(d.perdas_no_fluxo || {}) + '<h3>Exclusão por trecho de texto (dam ⊂ damage)</h3>' + kpis(d.exclusao_por_trecho || {});
  if (d.sensibilidade_pesos) {
    const s = d.sensibilidade_pesos;
    r += `<h3>Sensibilidade aos pesos (k = ${s.k_referencia}, ${s.n} sorteios, seed ${s.seed})</h3>` + tabela(['uniforme_15', 'dirichlet_5'].map(k => ({cenario: k, ...s[k]})))
      + `<p class="small">Pesos iguais: ${esc(JSON.stringify(s.pesos_iguais))}</p>`;
  }
  if (j.duplicatas_para_revisao) r += `<h3>Pares duvidosos para revisão humana (${j.duplicatas_para_revisao.total})</h3>` + tabela(j.duplicatas_para_revisao.amostra);
  $('robOut').innerHTML = r;
  // bibliometria
  const b = j.bibliometria || {};
  $('bSel').innerHTML = Object.keys(b).map(k => `<option>${esc(k)}</option>`).join('');
  $('bSel').onchange = () => $('bibOut').innerHTML = tabela(b[$('bSel').value]);
  $('bibOut').innerHTML = b.cobertura ? tabela(b.cobertura) : '<p class="small">sem análises</p>';
  if (b.cobertura) $('bSel').value = 'cobertura';
  const url = p => `arquivo.php?projeto=${encodeURIComponent(E.projeto)}&execucao=${encodeURIComponent(j.pasta)}&caminho=${encodeURIComponent(p)}`;
  const L = j.leituras || {};
  const cap = (j.relatorios || []).filter(f => f.startsWith('relatorios/figuras_capitulo/') && f.endsWith('.png'));
  const todas = (j.graficos || []).map(g => [g, url('graficos/' + g), L[g]]).concat(cap.map(f => [f.split('/').pop(), url(f), L[f]]));
  $('imgs').innerHTML = todas.map(([n, u, l]) => figura(u, n, l)).join('') || '<p class="small">sem gráficos</p>';
  $('semCap').innerHTML = (j.graficos || []).length && !cap.length
    ? 'Esta execução não tem as figuras do capítulo. Em geral é porque ela foi gerada antes desse recurso existir; '
      + 'use <b>Reexecutar</b> em “6. Execuções e comparação” para criar uma nova execução (novo ID, mesmos arquivos e parâmetros) '
      + 'com as figuras. Também não há figura quando faltam dados para ela (ex.: sem palavras-chave).' : '';
  $('relOut').innerHTML = relatorios(j.relatorios || [], url, m);
}

// ---- corpus: filtro por estrato (só exibição; os estratos vêm prontos do pacote Python) ----
const ESTRATOS = ['Núcleo A', 'Núcleo B', 'Periférico', 'Descarte'];
function renderCorpus(linhas, filtro) {
  const n = e => linhas.filter(r => r.fascia === e).length;
  $('filtroEstrato').innerHTML = [['', `Todos (${fmt(linhas.length)})`]].concat(ESTRATOS.map(e => [e, `${e} (${fmt(n(e))})`]))
    .map(([v, t]) => `<button type="button" class="btn sec${v === filtro ? ' ativo' : ''}" aria-pressed="${v === filtro}" data-estrato="${esc(v)}">${esc(t)}</button>`).join(' ');
  $('filtroEstrato').onclick = ev => {
    const b = ev.target.closest('button[data-estrato]');
    if (b) renderCorpus(linhas, b.dataset.estrato);
  };
  $('corpusTab').innerHTML = tabela(filtro ? linhas.filter(r => r.fascia === filtro) : linhas, null, {title: tituloComFaixa}, ['fascia']);
}

// ---- gráficos: título legível + link para abrir em tamanho grande ----
const TITULOS_GRAFICOS = {
  'fluxo': 'Fluxo da triagem', 'estratos': 'Estratos do corpus', 'escore': 'Distribuição do escore',
  'producao-anual': 'Produção científica por ano', 'periodicos': 'Periódicos', 'paises': 'Países', 'autores': 'Autores',
  'instituicoes': 'Instituições', 'areas': 'Áreas', 'palavras-chave': 'Palavras-chave', 'tecnologias': 'Tecnologias',
  'rede-coautoria': 'Rede de coautoria', 'rede-palavras': 'Rede de coocorrência de palavras-chave',
  'mapa-tematico': 'Mapa temático', 'cocitacao': 'Co-citação', 'tecnologias-ano': 'Evolução das tecnologias por ano',
  'sobreposicao': 'Obras em comum entre bases (mapa de calor)',
  'sobreposicao-combinacoes': 'Sobreposição entre bases (UpSet: combinações exatas, cada obra conta uma vez)',
  'categorias_tecnologicas': 'Categorias tecnológicas', 'mapa_tematico': 'Mapa temático do capítulo',
};
function tituloGrafico(nome) {
  const base = nome.replace(/\.png$/, ''), chave = base.replace(/^\d+-/, '');
  const num = (base.match(/^(\d+)-/) || [])[1];
  return (num ? `${Number(num)}. ` : '') + (TITULOS_GRAFICOS[chave] || chave.replace(/[-_]/g, ' '));
}
function figura(u, nome, l) {
  const t = tituloGrafico(nome), cap = l && l.capitulo;
  const lista = xs => '<ul>' + xs.map(x => `<li>${esc(x)}</li>`).join('') + '</ul>';
  const leitura = !l ? '<p class="small">Sem leitura guiada para este gráfico.</p>'
    : `<p>${esc(l.o_que_mostra)}</p>`
      + (l.nesta_execucao && l.nesta_execucao.length ? `<p><b>Nesta execução</b></p>${lista(l.nesta_execucao)}` : '')
      + (l.perguntas && l.perguntas.length ? `<details><summary>Para pensar (${l.perguntas.length} perguntas)</summary>${lista(l.perguntas)}</details>` : '');
  return `<figure class="gal"><button type="button" class="mini" data-acao="ampliar" data-arg="${esc(u)}" data-titulo="${esc(t)}" title="Ampliar">`
    + `<img loading="lazy" src="${u}" alt="${esc(t)}"></button>`
    + `<div><figcaption>${esc(t)}${cap ? ' <span class="tag">formato do capítulo</span>' : ''}<br>`
    + `<a href="${u}" target="_blank" rel="noopener">abrir em tamanho grande ↗</a></figcaption>`
    + `<div class="leitura">${leitura}</div></div></figure>`;
}
function ampliar(u, t) {
  const d = $('ampliar'), img = d.querySelector('img');
  img.src = u; img.alt = t;
  d.querySelector('.amp-titulo').textContent = t;
  d.querySelector('.amp-abrir').href = u;
  d.showModal();
}

// ---- relatórios: downloads agrupados (os arquivos são gerados pelo pacote Python na execução) ----
const PRINCIPAIS = [
  ['relatorios/resultados.xlsx', 'Planilha completa (XLSX)', 'procedência (ferramenta, versão, modo, hashes, fontes com SHA-256), corpus com todas as colunas, Núcleo A, contagens, estratos e todas as análises bibliométricas, uma aba cada'],
  ['relatorios/relatorio.pdf', 'Relatório em PDF', 'relatório metodológico com os gráficos'],
  ['relatorios/relatorio_metodologico.md', 'Relatório metodológico (Markdown)', 'texto editável do relatório'],
  ['relatorios/parametros.json', 'Parâmetros (JSON)', 'configuração completa usada na execução'],
];
function relatorios(arqs, url, m) {
  if (!arqs.length) return '<p class="small">sem relatórios</p>';
  const tem = new Set(arqs);
  let h = '<div class="downloads">' + PRINCIPAIS.filter(([f]) => tem.has(f)).map(([f, t, d]) =>
    `<a class="download" href="${url(f)}"><b>${esc(t)}</b><span class="small">${esc(d)}</span></a>`).join('')
    + `<button class="download" data-acao="exportar" data-arg="${esc(m.id)}"><b>Pacote ZIP completo</b><span class="small">tudo acima + gráficos, CSVs, manifesto com SHA-256 de cada arquivo (permite verificar e reexecutar)</span></button></div>`;
  const grupo = (titulo, lista) => lista.length ? `<details><summary>${esc(titulo)} (${lista.length})</summary><ul>`
    + lista.map(f => `<li><a href="${url(f)}">${esc(f.split('/').pop())}</a></li>`).join('') + '</ul></details>' : '';
  h += grupo('Tabelas CSV, uma por análise', arqs.filter(f => f.startsWith('relatorios/csv/')));
  h += grupo('Figuras do capítulo e tabelas', arqs.filter(f => f.startsWith('relatorios/figuras_capitulo/')));
  h += grupo('Outros arquivos', arqs.filter(f => !tem.has(f) || (!PRINCIPAIS.some(([x]) => x === f)
    && !f.startsWith('relatorios/csv/') && !f.startsWith('relatorios/figuras_capitulo/'))));
  return h + `<details><summary>Manifesto de reprodução (JSON)</summary><pre>${esc(JSON.stringify(m, null, 1))}</pre></details>`;
}

// ---- robustez: modos ----
$('btModos').onclick = seguro(async () => {
  $('modosOut').innerHTML = '<p class="small">executando os três modos…</p>';
  const j = await api('comparar_modos', {projeto: E.projeto});
  $('modosOut').innerHTML = tabela(Object.entries(j.modos).map(([m, v]) => ({modo: m, versao: v.versao_metodo, registros: v.contagens.registros,
    unicos: v.contagens.unicos, corpus: v.contagens.corpus, ...v.estratos})));
});

// ---- execuções ----
const ACOES_EXECUCAO = [
  ['exportar', 'Exportar ZIP', 'baixa a execução completa'],
  ['inventario', 'Prévia do ZIP', 'lista o que o ZIP incluiria, sem gerar nada'],
  ['verificar', 'Verificar', 'reconfere os SHA-256 e o hash do corpus'],
  ['reexecutar', 'Reexecutar', 'cria uma execução nova com os mesmos arquivos e parâmetros'],
];
// Só exibição: "2026-12-11T17:08:42+00:00" -> "2026-12-11 17:08" (a coluna já diz UTC; o manifesto guarda o valor completo).
const dataCurta = d => String(d || '').replace('T', ' ').replace(/:\d\d(\.\d+)?([+-]\d\d:\d\d|Z)?$/, '');
function renderExecucoes(ex) {
  $('tbExec').innerHTML = ex.length ? `<table><thead><tr><th>id</th><th>data (UTC)</th><th>rótulo</th><th>modo / versão</th><th>únicos</th><th>corpus</th><th>A/B/P/D</th><th></th></tr></thead><tbody>${
    ex.slice().reverse().map(e => `<tr><td><code>${esc(e.id)}</code></td><td>${dataCurta(e.data_hora_utc).split(' ').map(x => `<span class="nw">${esc(x)}</span>`).join(' ')}</td><td>${esc(e.rotulo)}${e.importada ? `<br><span class="tag">importada de ${esc(e.projeto_origem || '?')}</span>` : ''}${e.origem_execucao ? `<br><span class="tag">reexecução de ${esc(e.origem_execucao)}</span>` : ''}</td><td>${esc(e.modo)}${e.personalizada ? ' *' : ''}<br><span class="small">${esc(e.versao_metodo)}</span></td>
      <td>${fmt(e.contagens.unicos)}</td><td>${fmt(e.contagens.corpus)}</td><td>${Object.values(e.estratos).join(' / ')}</td>
      <td class="acoes-exec"><button class="btn sec" data-acao="abrirExecucao" data-arg="${esc(e.id)}">abrir</button>
        <details class="mais"><summary class="btn sec" title="Mais ações">mais ▾</summary><div class="colmenu">${ACOES_EXECUCAO
          .map(([a, t, d]) => `<button data-acao="${a}" data-arg="${esc(e.id)}"><b>${t}</b><span>${d}</span></button>`).join('')}</div></details></td></tr>`).join('')}</tbody></table><p class="small">* configuração personalizada</p>`
    : '<p class="small">Nenhuma execução.</p>';
  const ops = ex.map(e => `<option value="${esc(e.id)}">${esc(e.id)} · ${esc(e.modo)} · ${esc(e.data_hora_utc)}</option>`).join('');
  $('cmpA').innerHTML = ops; $('cmpB').innerHTML = ops;
}
window.abrirExecucao = seguro(async id => { mostrarExecucao(await api('execucao', {projeto: E.projeto, id})); msg('Execução ' + esc(id) + ' aberta (ver seções 3 a 7).'); });
window.reproduzir = seguro(async id => {
  const c = await api('reproduzir', {projeto: E.projeto, id});
  $('cmpOut').innerHTML = `<h3>Reprodução de ${esc(id)}</h3>` + kpis({'mesma entrada e parâmetros': c.mesma_entrada_e_parametros ? 'sim' : 'não', 'mesmo corpus (hash)': c.mesmo_corpus ? 'sim' : 'NÃO'})
    + '<pre>' + esc(JSON.stringify(c, null, 1)) + '</pre>';
  await abrirProjeto(E.projeto);
});
// ---- pacote ZIP: exportar, inventário, verificar, reexecutar, importar ----
const simnao = v => v ? 'sim' : 'NÃO';
window.reexecutar = seguro(async id => {
  $('cmpOut').innerHTML = '<p class="small">reexecutando (nova execução)…</p>';
  const r = await api('reexecutar', {projeto: E.projeto, id}), c = r.comparacao;
  $('cmpOut').innerHTML = `<h3>Reexecução de ${esc(id)} → nova execução ${esc(r.id)}</h3>`
    + kpis({'mesma entrada e parâmetros': simnao(c.mesma_entrada_e_parametros), 'mesmo corpus (hash)': simnao(c.mesmo_corpus),
            'Núcleo A em ambos': c.nucleo_a.em_ambos})
    + (r.avisos.length ? '<div class="aviso">' + r.avisos.map(esc).join('<br>') + '</div>' : '')
    + '<h3>Contagens diferentes</h3>' + tabela(Object.entries(c.contagens).map(([k, v]) => ({item: k, origem: v.a, nova: v.b})));
  await abrirProjeto(E.projeto);
});
window.verificar = seguro(async id => {
  const v = await api('verificar_execucao', {projeto: E.projeto, id});
  $('cmpOut').innerHTML = `<h3>Verificação de ${esc(id)}</h3>` + kpis({'resultados íntegros': simnao(v.ok), 'reexecução possível': simnao(v.reexecucao_possivel),
      importada: v.importada ? 'sim' : 'não'})
    + (v.problemas.length ? '<div class="erro">' + v.problemas.map(esc).join('<br>') + '</div>' : '<p class="small">SHA-256 das saídas e hash do corpus conferem com o manifesto.</p>')
    + (v.avisos.length ? '<div class="aviso">' + v.avisos.map(esc).join('<br>') + '</div>' : '');
});
window.inventario = seguro(async id => {
  const v = await api('inventario_execucao', {projeto: E.projeto, id, incluir_entradas: $('exEntradas').checked});
  $('cmpOut').innerHTML = `<h3>Inventário do ZIP de ${esc(id)}</h3>` + kpis({arquivos: v.arquivos.length, 'MB': v.bytes_total / 1048576,
      'exportável': simnao(v.exportavel), 'reexecutável só com o pacote': simnao(v.reexecucao_possivel_so_com_o_pacote)})
    + (v.problemas.length ? '<div class="erro">' + v.problemas.map(esc).join('<br>') + '</div>' : '')
    + '<h3>Exportações de origem</h3>' + tabela(v.fontes.map(f => ({arquivo: f.arquivo, sha256: f.sha256.slice(0, 16) + '…', registros: f.registros,
      incluida: f.incluido ? 'sim' : 'não', motivo: f.motivo_omissao || ''})))
    + '<h3>Arquivos</h3>' + tabela(v.arquivos);
});
window.exportar = seguro(async id => {
  const r = await fetch('api.php?acao=exportar_execucao', {method: 'POST', credentials: 'same-origin',
    headers: {'X-CSRF-Token': CSRF, 'Content-Type': 'application/json'},
    body: JSON.stringify({projeto: E.projeto, id, incluir_entradas: $('exEntradas').checked})});
  if (!(r.headers.get('content-type') || '').startsWith('application/zip')) {
    const t = await r.text(); let j = {};
    try { j = JSON.parse(t); } catch (_) { throw new Error('Falha na exportação: ' + t.slice(0, 300)); }
    throw new Error(j.erro || 'Falha na exportação.');
  }
  const nome = ((r.headers.get('content-disposition') || '').match(/filename="([A-Za-z0-9_.-]+)"/) || [])[1] || 'execucao.zip';
  const url = URL.createObjectURL(await r.blob());
  const a = document.createElement('a'); a.href = url; a.download = nome; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
  msg(`Pacote ${esc(nome)} gerado (SHA-256 ${esc((r.headers.get('x-pacote-sha256') || '').slice(0, 16))}…).`);
  await abrirProjeto(E.projeto);
});
function mostrarPacote(v) {
  const s = v.situacao_no_projeto || {}, ex = v.execucao;
  let h = `<h3>Inventário do pacote: execução ${esc(ex.id)} <span class="tag">${esc(ex.modo)}</span><span class="tag">${esc(ex.versao_metodo)}</span></h3>`
    + kpis({'pacote íntegro': simnao(v.ok), arquivos: v.n_arquivos, 'projeto de origem': (v.projeto_origem || {}).nome || '—',
            'exportado em': v.exportado_em, 'já existe aqui': s.execucao_existente ? (s.identica ? 'sim (idêntica)' : 'SIM, DIFERENTE') : 'não',
            'reexecução possível após restaurar': simnao(s.reexecucao_possivel_apos_restaurar)});
  if (v.problemas.length) h += '<div class="erro"><b>Problemas (restauração bloqueada):</b><br>' + v.problemas.map(esc).join('<br>') + '</div>';
  if (v.avisos.length) h += '<div class="aviso">' + v.avisos.map(esc).join('<br>') + '</div>';
  h += `<p class="small">${esc((v.reprodutibilidade || {}).declaracao || '')}</p>`;
  h += '<h3>Contagens por etapa</h3>' + kpis({...v.contagens_por_etapa, ...v.estratos});
  h += '<h3>Exportações de origem</h3>' + tabela(v.fontes.map(f => ({arquivo: f.arquivo, sha256: f.sha256.slice(0, 16) + '…', registros: f.registros,
    'no pacote': f.incluido ? 'sim' : 'não', motivo: f.motivo_omissao || ''})));
  h += '<h3>Arquivos</h3>' + tabela(v.arquivos.map(a => ({caminho: a.caminho, bytes: a.bytes, estado: a.estado})));
  h += `<div class="row"><label class="small"><input type="checkbox" id="pkEntradas" checked> importar também as exportações originais incluídas</label>
    <button class="btn" id="btRestaurar" ${v.ok && !(s.execucao_existente && !s.identica) ? '' : 'disabled'}>Restaurar execução</button>
    <button class="btn sec" id="btDescartar">Descartar</button></div>`;
  $('pacoteOut').innerHTML = h;
  $('btRestaurar').onclick = seguro(async () => {
    $('btRestaurar').disabled = true;
    const r = await api('restaurar_pacote', {projeto: E.projeto, token: v.token, importar_entradas: $('pkEntradas').checked});
    $('pacoteOut').innerHTML = `<h3>Execução ${esc(r.id)} ${r.estado === 'restaurada' ? 'restaurada' : 'já existia (idêntica)'}</h3>`
      + kpis({'resultados íntegros': simnao(r.verificacao.ok), 'entradas importadas': r.entradas_importadas.length,
              'reexecução possível': simnao(r.verificacao.reexecucao_possivel)})
      + (r.verificacao.avisos.length ? '<div class="aviso">' + r.verificacao.avisos.map(esc).join('<br>') + '</div>' : '');
    await abrirProjeto(E.projeto);
  });
  $('btDescartar').onclick = seguro(async () => { await api('descartar_pacote', {projeto: E.projeto, token: v.token}); $('pacoteOut').innerHTML = '<p class="small">Pacote descartado.</p>'; });
}
$('btPacote').onclick = seguro(async () => {
  const f = $('fPacote').files[0]; if (!f) throw new Error('Selecione um arquivo .zip.');
  const fd = new FormData(); fd.append('pacote', f); fd.append('projeto', E.projeto);
  $('btPacote').disabled = true; $('pacoteOut').innerHTML = '<p class="small">validando o pacote…</p>';
  try { mostrarPacote(await api('receber_pacote', {}, fd)); } finally { $('btPacote').disabled = false; }
});
$('btCmp').onclick = seguro(async () => {
  const c = await api('comparar', {projeto: E.projeto, a: $('cmpA').value, b: $('cmpB').value});
  $('cmpOut').innerHTML = kpis({'mesma entrada e parâmetros': c.mesma_entrada_e_parametros ? 'sim' : 'não', 'mesmo corpus': c.mesmo_corpus ? 'sim' : 'não',
    'Núcleo A em ambos': c.nucleo_a.em_ambos, 'só em A': c.nucleo_a.so_em_a.length, 'só em B': c.nucleo_a.so_em_b.length})
    + '<h3>Contagens</h3>' + tabela(Object.entries(c.contagens).map(([k, v]) => ({item: k, a: v.a, b: v.b})))
    + '<h3>Estratos</h3>' + tabela(Object.entries(c.estratos).map(([k, v]) => ({item: k, a: v.a, b: v.b})))
    + '<h3>Parâmetros diferentes</h3>' + tabela(Object.entries(c.parametros).map(([k, v]) => ({parametro: k, a: v.a, b: v.b})))
    + '<h3>Arquivos diferentes</h3>' + tabela(Object.entries(c.arquivos).map(([k, v]) => ({arquivo: k, a: v.a, b: v.b})));
});

// ações dos botões gerados dinamicamente (sem handlers inline: CSP com nonce)
const ACOES_BOTAO = {abrirProjeto: x => abrirProjeto(x), desativar: x => desativar(x),
                     abrirExecucao: x => abrirExecucao(x), reproduzir: x => reproduzir(x), reexecutar: x => reexecutar(x),
                     verificar: x => verificar(x), inventario: x => inventario(x), exportar: x => exportar(x),
                     ampliar: (x, b) => ampliar(x, b.dataset.titulo || '')};
document.addEventListener('click', ev => {
  document.querySelectorAll('.colsel[open], .mais[open]').forEach(d => {
    if (!d.contains(ev.target) || (d.classList.contains('mais') && ev.target.closest('.colmenu button'))) d.open = false;
  });
  const b = ev.target.closest('button[data-acao]');
  if (b && ACOES_BOTAO[b.dataset.acao]) ACOES_BOTAO[b.dataset.acao](b.dataset.arg, b);
  if (ev.target.id === 'ampliar' || ev.target.classList.contains('amp-fechar')) $('ampliar').close();
  const pg = ev.target.closest('button[data-pag]');
  if (pg) paginar(pg);
  const tc = ev.target.closest('button[data-cols]');
  if (tc) { const w = tc.closest('.tabbox'); w.querySelectorAll('[data-col]').forEach(c => { c.checked = true; }); aplicarColunas(w); }
});
habilitar(); carregarProjetos(); seguro(carregarReceita)();
</script>
</body>
</html>

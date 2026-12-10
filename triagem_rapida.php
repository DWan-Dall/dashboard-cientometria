<?php require __DIR__ . '/seguranca.php'; $csrf = seg_pagina(); ?>
<!doctype html>
<html lang="pt-BR">

<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="csrf-token" content="<?= htmlspecialchars($csrf, ENT_QUOTES) ?>" />
  <title>Triagem rápida — <?= htmlspecialchars(seg_app_nome(), ENT_QUOTES) ?></title>
  <?php seg_tema_cabecalho(); ?>
  <style>
    body {
      margin: 0;
      font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: linear-gradient(180deg, var(--bg2), var(--bg));
      color: var(--text);
    }

    .container {
      max-width: 1200px;
      margin: 24px auto;
      padding: 0 16px 64px;
    }

    .card {
      background: var(--card-a);
      border: 1px solid var(--borda2);
      border-radius: 16px;
      padding: 16px;
      margin-bottom: 16px;
      box-shadow: var(--sombra);
      margin: 2%;
    }

    h1,
    h2 {
      margin: 8px 0 14px;
    }

    p {
      color: var(--muted);
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
    }

    .kpi {
      padding: 12px;
      border-radius: 12px;
      background: var(--campo);
      border: 1px solid var(--borda);
    }

    .kpi .label {
      color: var(--muted);
      font-size: 13px;
    }

    .kpi .value {
      font-size: 30px;
      font-weight: 700;
      margin-top: 4px;
    }

    .dropzone {
      border: 2px dashed var(--borda);
      border-radius: 14px;
      padding: 20px;
      text-align: center;
      color: var(--muted);
      transition: border-color .2s;
    }

    .dropzone.drag {
      border-color: var(--accent);
    }

    .btn {
      background: var(--btn);
      color: var(--btn-texto);
      border: none;
      border-radius: 10px;
      font-weight: 700;
      padding: 10px 14px;
      cursor: pointer;
    }

    .btn:disabled {
      opacity: .5;
      cursor: not-allowed;
    }

    .row {
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }

    th,
    td {
      border-bottom: 1px solid var(--borda2);
      padding: 8px;
      text-align: left;
      vertical-align: top;
    }

    th {
      color: var(--text2);
    }

    .tag {
      padding: 3px 8px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
    }

    .nA {
      background: rgba(34, 197, 94, .15);
      color: var(--nA);
    }

    .nB {
      background: rgba(56, 189, 248, .15);
      color: var(--nB);
    }

    .nP {
      background: rgba(245, 158, 11, .15);
      color: var(--nP);
    }

    .nD {
      background: rgba(239, 68, 68, .15);
      color: var(--nD);
    }

    .small {
      font-size: 12px;
      color: var(--muted);
    }

    canvas {
      max-height: 320px;
    }

    @media (max-width: 900px) {
      .grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
    }
    .voltar {
      display: inline-block;
      margin-bottom: 6px;
      color: var(--accent);
      font-size: 14px;
    }
    .versao-antiga {
      background: var(--aviso-bg);
      border: 1px solid var(--borda);
      border-left: 4px solid var(--warn);
      border-radius: 10px;
      padding: 8px 14px;
      margin: 8px 0 14px;
      font-size: 14px;
    }
    .versao-antiga p { margin: 6px 0; }
    .versao-antiga ul { margin: 4px 0 6px 18px; padding: 0; }
    .graficos-tr { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }
    .graficos-tr figure { margin: 0; background: #fff; border: 1px solid var(--borda); border-radius: 10px; padding: 8px; }
    .graficos-tr img { width: 100%; height: 220px; object-fit: contain; display: block; }
    .graficos-tr figcaption { font-size: 13px; color: #333; margin-top: 4px; }
    .graficos-tr figcaption a { color: #1d5fae; }
    .graficos-tr .mini { all: unset; cursor: zoom-in; display: block; width: 100%; }
    .graficos-tr .mini:focus-visible { outline: 2px solid var(--accent); }
    .ampliar { max-width: 96vw; max-height: 94vh; padding: 10px; border: 0; border-radius: 10px; background: #fff; color: #111; }
    .ampliar::backdrop { background: rgba(0,0,0,.7); }
    .ampliar img { max-width: 92vw; max-height: 82vh; display: block; margin: 8px auto 0; }
    .amp-topo { display: flex; gap: 12px; align-items: center; }
    .amp-topo .amp-titulo { flex: 1; }
    .amp-topo a { color: #1d5fae; }
    .amp-fechar { cursor: pointer; }
  </style>
</head>

<body>
  <div class="container">
    <div class="card">
      <div style="float:right"><?= seg_tema_botao() ?></div>
      <a class="voltar" href="./">← Voltar ao painel de projetos</a>
      <h1>Triagem rápida <span class="small">(1ª versão do sistema)</span></h1>
      <div class="versao-antiga">
        <p><b>Esta é a primeira versão, mantida só para consultas avulsas.</b> Ela usa o mesmo método (pacote Python
          <code>cientometria</code>), mas é simplificada: nada fica salvo e não há como citar ou refazer o resultado depois.</p>
        <p>Para trabalho que vai para artigo, TCC ou dissertação, use o <a href="./">painel de projetos</a>, que também oferece:</p>
        <ul>
          <li>execuções salvas com ID, versão e hash dos arquivos (reprodutíveis e citáveis);</li>
          <li>termos de busca editáveis por projeto e comparação entre os modos;</li>
          <li>análises bibliométricas completas: produção anual, periódicos, países, autores, redes, mapa temático, sobreposição entre bases;</li>
          <li>gráficos em padrão de publicação (300 dpi, com fonte) e leitura guiada de cada gráfico;</li>
          <li>exportação da planilha completa, PDF e pacote ZIP com a procedência da execução.</li>
        </ul>
      </div>
      <p>Importe planilhas de Scopus, Lens e outras bases (<strong>.csv/.xlsx/.bib</strong>). O sistema normaliza campos, deduplica por DOI + título e aplica filtro temático + escore de relevância automaticamente.</p>
      <div id="dropzone" class="dropzone">
        <input id="fileInput" type="file" multiple accept=".csv,.xlsx,.bib,.tsv,.txt" />
        <div>Arraste arquivos aqui ou selecione no campo acima.</div>
      </div>

      <details style="margin-top:10px;">
        <summary style="cursor:pointer; color:var(--text2);">Parâmetros de cálculo (editáveis)</summary>
        <div class="row" style="margin-top:10px;">
          <label class="small">Peso C* <input id="wC" type="number" step="0.01" value="0.35" style="width:80px"></label>
          <label class="small">Peso R* <input id="wR" type="number" step="0.01" value="0.20" style="width:80px"></label>
          <label class="small">Peso T* <input id="wT" type="number" step="0.01" value="0.30" style="width:80px"></label>
          <label class="small">Peso A* <input id="wA" type="number" step="0.01" value="0.15" style="width:80px"></label>
          <label class="small" title="O método não filtra por ano; R* usa o intervalo observado no corpus.">Ano min (informativo, não filtra) <input id="yearMin" type="number" value="1992" style="width:90px" disabled></label>
          <label class="small" title="O método não filtra por ano; R* usa o intervalo observado no corpus.">Ano max (informativo, não filtra) <input id="yearMax" type="number" value="2026" style="width:90px" disabled></label>
          <label class="small">Núcleo A >= <input id="thA" type="number" value="70" style="width:80px"></label>
          <label class="small">Núcleo B >= <input id="thB" type="number" value="50" style="width:80px"></label>
          <label class="small">Periférico >= <input id="thP" type="number" value="30" style="width:80px"></label>
        </div>

        <div class="row" style="margin-top:10px; border-top:1px solid var(--borda); padding-top:10px;">
          <span class="small" style="font-weight:700; color:var(--text2);">Termos configuráveis (separe por vírgula)</span>
          <label class="small" style="display:block; width:100%;"><input id="useValidatedTerms" type="checkbox" checked> Usar as listas de termos do método validado (18 / 20 / 40 / 15 termos). Desmarque para usar os campos abaixo.</label>
          <label class="small" style="display:block; width:100%;">Tema 1 <input id="termsFlood" type="text" value="flood,inundação,inundacao,enchente,flooding,inundation" style="width:100%"></label>
          <label class="small" style="display:block; width:100%;">Tema 2 <input id="termsForecast" type="text" value="forecast,forecasting,prediction,previsão,previsao,early warning" style="width:100%"></label>
          <label class="small" style="display:block; width:100%;">Métodos/abordagem <input id="termsAI" type="text" value="machine learning,deep learning,artificial intelligence,neural network,xgboost,svm,random forest,cnn,rnn,lstm" style="width:100%"></label>
          <label class="small" style="display:block; width:100%;">Exclusão <input id="termsExclude" type="text" value="flood insurance,flood mythology,flood psychology" style="width:100%"></label>
          <label class="small" style="display:block; width:100%;">Dados tipo A <input id="termsInputA" type="text" value="rain,rainfall,chuva,streamflow,vazao,vazão,water level,hydrolog" style="width:100%"></label>
          <label class="small" style="display:block; width:100%;">Dados tipo B <input id="termsInputB" type="text" value="satellite,dem,digital elevation,remote sensing,geospatial,gis" style="width:100%"></label>
        </div>

        <div class="row" style="margin-top:10px; border-top:1px solid var(--borda); padding-top:10px;">
          <span class="small" style="font-weight:700; color:var(--text2);">Referências históricas do artigo (somente leitura — NÃO são metas; servem para auditar o modo original com as exportações originais). "Após DOI" 12.612 é o valor declarado no relatório e não corresponde à execução original (ver docs/AUDITORIA.md).</span>
          <label class="small">Bruto <input id="targetRaw" type="number" value="16845" readonly style="width:90px"></label>
          <label class="small">Após DOI <input id="targetDoi" type="number" value="12612" readonly style="width:90px"></label>
          <label class="small">Após título <input id="targetTitle" type="number" value="11547" readonly style="width:90px"></label>
          <label class="small">Temático <input id="targetThematic" type="number" value="2068" readonly style="width:90px"></label>
          <label class="small">A <input id="targetA" type="number" value="13" readonly style="width:70px"></label>
          <label class="small">B <input id="targetB" type="number" value="494" readonly style="width:70px"></label>
          <label class="small">P <input id="targetP" type="number" value="1508" readonly style="width:70px"></label>
          <label class="small">D <input id="targetD" type="number" value="53" readonly style="width:70px"></label>
        </div>

      </details>
      <div class="row" style="margin-top:26px;">
        <label class="small">Motor:
          <select id="engineSelect" disabled title="A triagem só é executada pelo pacote Python cientometria (fonte única do método).">
            <option value="python">Python (pacote cientometria)</option>
          </select>
        </label>
        <label class="small">Modo do método:
          <select id="modeSelect" title="original = reproduz a execução de jan/2026; variante = muda só a exclusão dam/dike/levee; corrigida = corrige também IEEE/SciELO e registros sem DOI">
            <option value="original">Original (reproduz jan/2026)</option>
            <option value="variante_exclusao">Variante (exclusão por palavra inteira)</option>
            <option value="corrigida">Corrigida (muda os números)</option>
          </select>
        </label>
        <button id="runBtn" class="btn" disabled>Processar planilhas</button>
        <span id="status" class="small">Nenhum arquivo selecionado.</span>
      </div>
    </div>
  </div>
  <div class="card">
    <h2>Resumo do pipeline</h2>
    <div class="grid" id="kpis"></div>
    <pre id="paramsView" class="small" style="white-space:pre-wrap; margin-top:10px;"></pre>
  </div>

  <div class="card">
    <h2>Distribuição por núcleo</h2>
    <canvas id="nucleoChart"></canvas>
  </div>

  <div class="card">
    <h2>Gráficos gerados pelo pipeline</h2>
    <p class="small">Gerados pelo pacote Python no mesmo padrão das execuções de projeto (antes eram feitos em R).
      Clique para abrir em tamanho grande ou salvar.</p>
    <div class="graficos-tr" id="plotsTR"><p class="small">Rode a triagem para ver os gráficos.</p></div>
  </div>

  <div class="card">
    <h2>Registros removidos na deduplicação</h2>
    <p class="small">Mostrando até 1000 registros removidos por etapa. “Mantido de” indica a base e o arquivo do registro que ficou.
      No modo original, a etapa DOI também descarta os registros <b>sem DOI</b> (não são duplicatas; ver o motivo).</p>
    <p class="small" id="motivosRemocao"></p>
    <div class="row">
      <div style="flex:1; min-width:280px;">
        <h3 style="margin:6px 0;">Removidos por DOI (<span id="doiRemovedCount">0</span>)</h3>
        <div style="max-height:220px; overflow:auto;">
          <table id="doiRemovedTable">
            <thead>
              <tr>
                <th>Título</th>
                <th>DOI</th>
                <th>Ano</th>
                <th>Arquivo</th>
                <th>Motivo</th>
                <th>Mantido de</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
      <div style="flex:1; min-width:280px;">
        <h3 style="margin:6px 0;">Removidos por título (<span id="titleRemovedCount">0</span>)</h3>
        <div style="max-height:220px; overflow:auto;">
          <table id="titleRemovedTable">
            <thead>
              <tr>
                <th>Título</th>
                <th>DOI</th>
                <th>Ano</th>
                <th>Arquivo</th>
                <th>Motivo</th>
                <th>Mantido de</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
    </div>
  </div>

  <div class="card">
    <h2>Top artigos por Score100</h2>
    <div class="row">
      <label class="small">Filtrar núcleo <select id="nucleoFilter">
          <option value="">Todos</option>
          <option>Núcleo A</option>
          <option>Núcleo B</option>
          <option>Periférico</option>
          <option>Descarte</option>
        </select></label>
      <label class="small">Itens por página <input id="pageSize" type="number" value="50" min="10" max="500" style="width:90px"></label>
      <button id="prevPage" class="btn" type="button">Anterior</button>
      <button id="nextPage" class="btn" type="button">Próxima</button>
      <span id="pageInfo" class="small"></span>
    </div>
    <div style="overflow:auto; margin-top:8px;">
      <table id="topTable">
        <thead>
          <tr>
            <th>Título</th>
            <th>Ano</th>
            <th>Citações</th>
            <th>DOI</th>
            <th>Núcleo</th>
            <th>C*</th>
            <th>R*</th>
            <th>T*</th>
            <th>A*</th>
            <th>Score100</th>
          </tr>
        </thead>
        <tbody></tbody>
      </table>
    </div>
  </div>
  </div>

  <dialog id="ampliar" class="ampliar"><div class="amp-topo"><b class="amp-titulo"></b>
    <a class="amp-baixar" href="#">baixar PNG</a><button type="button" class="amp-fechar">Fechar ✕</button></div><img alt=""></dialog>
  <script src="vendor/chart-4.4.1.umd.js" integrity="sha384-dug+JxfBvklEQdJ4AYuBBAIScUz0bVN73xpy273gcAwHjb3qI0fXmuYNaNfdyYJG" nonce="<?= htmlspecialchars(seg_nonce(), ENT_QUOTES) ?>"></script>
  <script nonce="<?= htmlspecialchars(seg_nonce(), ENT_QUOTES) ?>">
    // Cores de texto/grade do gráfico acompanham o tema (só apresentação).
    function corGrafico() {
      const css = getComputedStyle(document.documentElement);
      Chart.defaults.color = css.getPropertyValue('--muted').trim();
      Chart.defaults.borderColor = css.getPropertyValue('--borda2').trim();
    }
    document.addEventListener('temamudou', () => { if (typeof chart !== 'undefined' && chart) { corGrafico(); chart.update(); } });
    function ampliar(u, t, nome) {
      const d = document.getElementById('ampliar');
      d.querySelector('img').src = u;
      d.querySelector('img').alt = t;
      d.querySelector('.amp-titulo').textContent = t;
      const dl = d.querySelector('.amp-baixar');
      dl.href = u; dl.download = nome;
      d.showModal();
    }
    document.getElementById('ampliar').addEventListener('click', e => {
      if (e.target.id === 'ampliar' || e.target.classList.contains('amp-fechar')) e.currentTarget.close();
    });
    const escapeHtml = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const fileInput = document.getElementById('fileInput');
    const runBtn = document.getElementById('runBtn');
    const statusEl = document.getElementById('status');
    const dropzone = document.getElementById('dropzone');
    const kpisEl = document.getElementById('kpis');
    const tbody = document.querySelector('#topTable tbody');
    const engineSelect = document.getElementById('engineSelect');
    const paramsView = document.getElementById('paramsView');
    const nucleoFilter = document.getElementById('nucleoFilter');
    const pageSizeInput = document.getElementById('pageSize');
    const prevPageBtn = document.getElementById('prevPage');
    const nextPageBtn = document.getElementById('nextPage');
    const pageInfo = document.getElementById('pageInfo');
    const doiRemovedCount = document.getElementById('doiRemovedCount');
    const titleRemovedCount = document.getElementById('titleRemovedCount');
    const doiRemovedBody = document.querySelector('#doiRemovedTable tbody');
    const titleRemovedBody = document.querySelector('#titleRemovedTable tbody');
    let chart;
    let currentRows = [];
    let currentPage = 1;

    function setStatus(msg) {
      statusEl.textContent = msg;
    }

    function parseList(v) {
      return String(v || "").split(",").map(x => x.trim()).filter(Boolean);
    }

    fileInput.addEventListener('change', () => {
      runBtn.disabled = fileInput.files.length === 0;
      setStatus(fileInput.files.length ? `${fileInput.files.length} arquivo(s) selecionado(s).` : 'Nenhum arquivo selecionado.');
    });

    ;
    ['dragenter', 'dragover'].forEach(evt => dropzone.addEventListener(evt, e => {
      e.preventDefault();
      e.stopPropagation();
      dropzone.classList.add('drag');
    }));;
    ['dragleave', 'drop'].forEach(evt => dropzone.addEventListener(evt, e => {
      e.preventDefault();
      e.stopPropagation();
      dropzone.classList.remove('drag');
    }));
    dropzone.addEventListener('drop', e => {
      const dt = e.dataTransfer;
      fileInput.files = dt.files;
      runBtn.disabled = fileInput.files.length === 0;
      setStatus(fileInput.files.length ? `${fileInput.files.length} arquivo(s) selecionado(s).` : 'Nenhum arquivo selecionado.');
    });

    runBtn.addEventListener('click', async () => {
      if (!fileInput.files.length) return;
      runBtn.disabled = true;
      setStatus('Processando...');
      const fd = new FormData();
      for (const file of fileInput.files) fd.append('files[]', file);
      fd.append('engine', 'python');
      const useValidated = document.getElementById('useValidatedTerms').checked;
      const params = {
        modo: document.getElementById('modeSelect').value,
        weights: {
          c: Number(document.getElementById('wC').value || 0.35),
          r: Number(document.getElementById('wR').value || 0.2),
          t: Number(document.getElementById('wT').value || 0.3),
          a: Number(document.getElementById('wA').value || 0.15)
        },
        year_min: Number(document.getElementById('yearMin').value || 1992),
        year_max: Number(document.getElementById('yearMax').value || 2026),
        thresholds: {
          nucleo_a: Number(document.getElementById('thA').value || 70),
          nucleo_b: Number(document.getElementById('thB').value || 50),
          periferico: Number(document.getElementById('thP').value || 30)
        },
        terms: useValidated ? {} : {
          topic1: parseList(document.getElementById('termsFlood').value),
          topic2: parseList(document.getElementById('termsForecast').value),
          method: parseList(document.getElementById('termsAI').value),
          exclude: parseList(document.getElementById('termsExclude').value),
          input_a: parseList(document.getElementById('termsInputA').value),
          input_b: parseList(document.getElementById('termsInputB').value)
        }
      };
      fd.append('params', JSON.stringify(params));
      try {
        const res = await fetch('run_pipeline.php', {
          method: 'POST',
          headers: {'X-CSRF-Token': document.querySelector('meta[name="csrf-token"]').content},
          credentials: 'same-origin',
          body: fd
        });
        const raw = await res.text();
        let data;
        try {
          data = JSON.parse(raw);
        } catch (_) {
          throw new Error(`Resposta inválida do servidor (não-JSON): ${raw.slice(0, 180)}`);
        }
        if (!res.ok || data.error) throw new Error(data.error || 'Falha ao processar arquivos.');
        render(data);
        setStatus('Concluído.');
      } catch (err) {
        setStatus(`Erro: ${err.message}`);
      } finally {
        runBtn.disabled = false;
      }
    });

    function kpi(label, value) {
      return `<div class="kpi"><div class="label">${escapeHtml(label)}</div><div class="value">${escapeHtml(value)}</div></div>`;
    }

    function render(data) {
      const s = data.summary;
      const cc = Object.assign({
        'Núcleo A': 0,
        'Núcleo B': 0,
        'Periférico': 0,
        'Descarte': 0
      }, s.core_counts || {});
      kpisEl.innerHTML = [
        kpi('Registros brutos', s.raw_records),
        kpi('Após dedup DOI', s.after_doi),
        kpi('Após dedup título', s.after_title),
        kpi('Selecionados no filtro temático', s.thematic_selected),
        kpi('Núcleo A', cc['Núcleo A']),
        kpi('Núcleo B', cc['Núcleo B']),
        kpi('Periférico', cc['Periférico']),
        kpi('Descarte', cc['Descarte'])
      ].join('');

      const labels = Object.keys(cc);
      const values = labels.map(k => cc[k]);
      const targets = getTargets();
      const recon = {
        bruto_delta: (s.raw_records ?? 0) - targets.raw,
        apos_doi_delta: (s.after_doi ?? 0) - targets.doi,
        apos_titulo_delta: (s.after_title ?? 0) - targets.title,
        tematico_delta: (s.thematic_selected ?? 0) - targets.thematic,
        nucleo_a_delta: (cc['Núcleo A'] ?? 0) - targets.a,
        nucleo_b_delta: (cc['Núcleo B'] ?? 0) - targets.b,
        periferico_delta: (cc['Periférico'] ?? 0) - targets.p,
        descarte_delta: (cc['Descarte'] ?? 0) - targets.d
      };
      paramsView.textContent = [
        data.used_params ? ('Parâmetros usados: ' + JSON.stringify(data.used_params, null, 2)) : '',
        s.t_star_distribution ? ('Distribuição T*: ' + JSON.stringify(s.t_star_distribution)) : '',
        s.a_star_bins ? ('Faixas A*: ' + JSON.stringify(s.a_star_bins)) : '',
        s.score_stats ? ('Score100 stats: ' + JSON.stringify(s.score_stats)) : '',
        data.modo ? ('Modo do método: ' + data.modo) : '',
        data.extras && data.extras.exclusao_por_trecho ? ('Exclusão por trecho de texto (dam/dike/levee dentro de outra palavra): ' + JSON.stringify(data.extras.exclusao_por_trecho)) : '',
        data.extras && data.extras.perdas_no_fluxo ? ('Perdas no fluxo: ' + JSON.stringify(data.extras.perdas_no_fluxo)) : '',
        data.extras && data.extras.sensibilidade_pesos ? ('Sensibilidade aos pesos (Núcleo A original): ' + JSON.stringify(data.extras.sensibilidade_pesos)) : '',
        'Diferença em relação às referências históricas do artigo (obtido − declarado; NÃO são metas — divergência é achado a investigar. "Após DOI" 12.612 é o valor declarado, que não corresponde à execução original): ' + JSON.stringify(recon, null, 2)
      ].filter(Boolean).join('\n');
      if (chart) chart.destroy();
      corGrafico();
      chart = new Chart(document.getElementById('nucleoChart'), {
        type: 'bar',
        data: {
          labels,
          datasets: [{
            label: 'Artigos',
            data: values,
            backgroundColor: ['#22c55e', '#38bdf8', '#f59e0b', '#ef4444']
          }]
        },
        options: {
          responsive: true,
          plugins: {
            legend: {
              display: false
            }
          }
        }
      });

      const plots = data.plot_urls || {};
      const nomesPlots = [['flow', 'Fluxo da triagem'], ['core_distribution', 'Estratos do corpus'], ['score_histogram', 'Distribuição do escore e cortes']];
      const box = document.getElementById('plotsTR');
      box.replaceChildren();
      for (const [k, t] of nomesPlots) {
        const u = plots[k];
        if (typeof u !== 'string' || !u.startsWith('data:image/png;base64,')) continue;
        const fig = document.createElement('figure');
        const a = document.createElement('button');
        a.type = 'button'; a.className = 'mini'; a.title = 'Ampliar';
        const img = document.createElement('img');
        img.src = u; img.alt = t;
        a.appendChild(img);
        a.addEventListener('click', () => ampliar(u, t, k + '.png'));
        const cap = document.createElement('figcaption');
        cap.textContent = t + ' · ';
        const dl = document.createElement('a');
        dl.href = u; dl.download = k + '.png'; dl.textContent = 'baixar PNG';
        cap.appendChild(dl);
        fig.append(a, cap);
        box.appendChild(fig);
      }
      if (!box.children.length) box.innerHTML = '<p class="small">Sem gráficos nesta resposta.</p>';

      const ded = data.dedup_removed || {
        counts: {
          doi_removed: 0,
          title_removed: 0
        },
        doi_removed: [],
        title_removed: []
      };
      doiRemovedCount.textContent = ded.counts?.doi_removed ?? 0;
      titleRemovedCount.textContent = ded.counts?.title_removed ?? 0;
      const pm = ded.por_motivo || {};
      document.getElementById('motivosRemocao').textContent = Object.keys(pm).length
        ? 'Por motivo: ' + Object.entries(pm).map(([k, v]) => `${k}: ${v}`).join(' · ')
          + (ded.consistente === false ? ' — ATENÇÃO: a listagem não bate com as contagens; registre como achado.' : '')
        : '';
      doiRemovedBody.innerHTML = '';
      for (const r of (ded.doi_removed || [])) {
        const tr = document.createElement('tr');
        tr.innerHTML = `<td>${escapeHtml(r.title || '')}</td><td>${escapeHtml(r.doi || '')}</td><td>${escapeHtml(r.year ?? '')}</td><td>${escapeHtml(r.source_file || '')}</td><td>${escapeHtml(r.motivo || '')}</td><td>${escapeHtml(r.mantido_de || '')}</td>`;
        doiRemovedBody.appendChild(tr);
      }
      titleRemovedBody.innerHTML = '';
      for (const r of (ded.title_removed || [])) {
        const tr = document.createElement('tr');
        tr.innerHTML = `<td>${escapeHtml(r.title || '')}</td><td>${escapeHtml(r.doi || '')}</td><td>${escapeHtml(r.year ?? '')}</td><td>${escapeHtml(r.source_file || '')}</td><td>${escapeHtml(r.motivo || '')}</td><td>${escapeHtml(r.mantido_de || '')}</td>`;
        titleRemovedBody.appendChild(tr);
      }

      tbody.innerHTML = '';
      currentRows = Array.isArray(data.top_articles) ? data.top_articles : [];
      currentPage = 1;
      renderTable();
    }

    function getTargets() {
      return {
        raw: Number(document.getElementById('targetRaw').value || 0),
        doi: Number(document.getElementById('targetDoi').value || 0),
        title: Number(document.getElementById('targetTitle').value || 0),
        thematic: Number(document.getElementById('targetThematic').value || 0),
        a: Number(document.getElementById('targetA').value || 0),
        b: Number(document.getElementById('targetB').value || 0),
        p: Number(document.getElementById('targetP').value || 0),
        d: Number(document.getElementById('targetD').value || 0),
      };
    }

    function renderTable() {
      const filter = nucleoFilter.value;
      const filtered = currentRows.filter(r => !filter || r.nucleo === filter);
      const size = Math.max(10, Number(pageSizeInput.value || 50));
      const totalPages = Math.max(1, Math.ceil(filtered.length / size));
      currentPage = Math.min(currentPage, totalPages);
      const start = (currentPage - 1) * size;
      const pageRows = filtered.slice(start, start + size);

      tbody.innerHTML = '';
      for (const r of pageRows) {
        const tr = document.createElement('tr');
        const cls = r.nucleo === 'Núcleo A' ? 'nA' : r.nucleo === 'Núcleo B' ? 'nB' : r.nucleo === 'Periférico' ? 'nP' : 'nD';
        tr.innerHTML = `
          <td>${escapeHtml(r.title || '')}</td>
          <td>${escapeHtml(r.year ?? '')}</td>
          <td>${escapeHtml(r.citations ?? '')}</td>
          <td>${escapeHtml(r.doi || '')}</td>
          <td><span class="tag ${cls}">${escapeHtml(r.nucleo)}</span></td>
          <td>${Number(r.c_norm ?? 0).toFixed(3)}</td>
          <td>${Number(r.r_norm ?? 0).toFixed(3)}</td>
          <td>${Number(r.t_score ?? 0).toFixed(3)}</td>
          <td>${Number(r.a_score ?? 0).toFixed(3)}</td>
          <td>${Number(r.score100).toFixed(2)}</td>
        `;
        tbody.appendChild(tr);
      }
      pageInfo.textContent = `Página ${currentPage}/${totalPages} • ${filtered.length} artigo(s) filtrado(s)`;
    }

    nucleoFilter.addEventListener('change', () => {
      currentPage = 1;
      renderTable();
    });
    pageSizeInput.addEventListener('change', () => {
      currentPage = 1;
      renderTable();
    });
    prevPageBtn.addEventListener('click', () => {
      currentPage = Math.max(1, currentPage - 1);
      renderTable();
    });
    nextPageBtn.addEventListener('click', () => {
      currentPage += 1;
      renderTable();
    });
  </script>
</body>

</html>
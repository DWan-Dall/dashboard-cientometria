<?php
// Camada de segurança comum a todas as páginas e endpoints.
//
// - Cabeçalhos de segurança e CSP com nonce (sem scripts inline sem nonce).
// - Sessão com cookie HttpOnly/SameSite=Strict e token CSRF obrigatório em POST.
// - Origin/Referer, quando presentes, precisam ser do próprio host.
// - Acesso: sem credenciais configuradas, só clientes locais (loopback) são aceitos.
//   Para acesso de outra máquina/rede, configure CIENTOMETRIA_USUARIO e
//   CIENTOMETRIA_SENHA_HASH (gerado com password_hash) — autenticação HTTP Basic.
//   CIENTOMETRIA_PERMITIR_SEM_SENHA=1 desliga a exigência (use só atrás de porta
//   publicada em 127.0.0.1, como no docker-compose.yml).
// - Cabeçalho Host restrito (contra DNS rebinding): só localhost/127.0.0.1/[::1], salvo os
//   nomes listados em CIENTOMETRIA_HOSTS (separados por vírgula).
// - Requisição com X-Forwarded-For/Forwarded/X-Real-IP (passou por proxy reverso) nunca é
//   tratada como local: atrás de proxy, credenciais são obrigatórias.
//
// Não há regra científica aqui.

if (!defined('CIENTOMETRIA_SEGURANCA')) {
  define('CIENTOMETRIA_SEGURANCA', 1);

  $GLOBALS['CSP_NONCE'] = base64_encode(random_bytes(16));

  function seg_cabecalhos($html = true) {
    header('X-Content-Type-Options: nosniff');
    header('X-Frame-Options: DENY');
    header('Referrer-Policy: same-origin');
    header('Cross-Origin-Opener-Policy: same-origin');
    header('Cross-Origin-Resource-Policy: same-origin');
    if ($html) {
      header("Content-Security-Policy: default-src 'self'; script-src 'nonce-" . $GLOBALS['CSP_NONCE']
        . "'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; "
        . "base-uri 'none'; form-action 'self'; frame-ancestors 'none'");
    } else {
      header("Content-Security-Policy: default-src 'none'; frame-ancestors 'none'; sandbox");
    }
  }

  function seg_negar($codigo, $msg, $json = true) {
    http_response_code($codigo);
    if ($json) {
      header('Content-Type: application/json; charset=utf-8');
      echo json_encode(['erro' => $msg, 'error' => $msg], JSON_UNESCAPED_UNICODE);
    } else {
      header('Content-Type: text/plain; charset=utf-8');
      echo $msg;
    }
    exit;
  }

  function seg_via_proxy() {
    foreach (['HTTP_X_FORWARDED_FOR', 'HTTP_FORWARDED', 'HTTP_X_REAL_IP', 'HTTP_X_FORWARDED_HOST'] as $k) {
      if (!empty($_SERVER[$k])) return true;
    }
    return false;
  }

  // Nome de host sem porta, em minúsculas ('[::1]:8000' -> '::1').
  function seg_host_sem_porta($h) {
    $h = strtolower(trim((string)$h));
    if ($h === '') return '';
    if ($h[0] === '[') {
      $fim = strpos($h, ']');
      return $fim === false ? '' : substr($h, 1, $fim - 1);
    }
    $p = strrpos($h, ':');
    return $p === false ? $h : substr($h, 0, $p);
  }

  function seg_host_permitido() {
    $host = seg_host_sem_porta($_SERVER['HTTP_HOST'] ?? '');
    $ok = ['localhost', '127.0.0.1', '::1'];
    $extra = getenv('CIENTOMETRIA_HOSTS');
    if ($extra) {
      foreach (explode(',', $extra) as $h) {
        $h = strtolower(trim($h));
        if ($h !== '') $ok[] = $h;
      }
    }
    return $host !== '' && in_array($host, $ok, true);
  }

  function seg_ip_local() {
    if (seg_via_proxy()) return false;
    $ip = $_SERVER['REMOTE_ADDR'] ?? '';
    return $ip === '127.0.0.1' || $ip === '::1' || strpos($ip, '127.') === 0 || $ip === '::ffff:127.0.0.1';
  }

  function seg_autenticar($json = true) {
    if (!seg_host_permitido()) {
      seg_negar(421, 'Host não permitido. Acesse por localhost/127.0.0.1 ou configure CIENTOMETRIA_HOSTS.', $json);
    }
    $usuario = getenv('CIENTOMETRIA_USUARIO');
    $hash = getenv('CIENTOMETRIA_SENHA_HASH');
    if ($usuario && $hash) {
      $u = $_SERVER['PHP_AUTH_USER'] ?? null;
      $p = $_SERVER['PHP_AUTH_PW'] ?? null;
      if ($u === null && !empty($_SERVER['HTTP_AUTHORIZATION'])
          && stripos($_SERVER['HTTP_AUTHORIZATION'], 'basic ') === 0) {
        $par = explode(':', (string)base64_decode(substr($_SERVER['HTTP_AUTHORIZATION'], 6)), 2);
        if (count($par) === 2) { [$u, $p] = $par; }
      }
      if ($u === null || !hash_equals($usuario, (string)$u) || !password_verify((string)$p, $hash)) {
        header('WWW-Authenticate: Basic realm="Cientometria", charset="UTF-8"');
        seg_negar(401, 'Autenticação necessária.', $json);
      }
      return;
    }
    // Atrás de proxy reverso a senha é sempre exigida, mesmo com CIENTOMETRIA_PERMITIR_SEM_SENHA=1.
    if (!seg_ip_local() && (getenv('CIENTOMETRIA_PERMITIR_SEM_SENHA') !== '1' || seg_via_proxy())) {
      seg_negar(403, 'Acesso remoto sem credenciais bloqueado. Configure CIENTOMETRIA_USUARIO e '
        . 'CIENTOMETRIA_SENHA_HASH (ver README).', $json);
    }
  }

  function seg_sessao() {
    if (session_status() !== PHP_SESSION_ACTIVE) {
      session_name('cientometria_sessao');
      session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'httponly' => true, 'samesite' => 'Strict',
                                 'secure' => (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')]);
      session_start();
    }
    if (empty($_SESSION['csrf'])) {
      $_SESSION['csrf'] = bin2hex(random_bytes(32));
    }
    return $_SESSION['csrf'];
  }

  function seg_token_csrf() {
    return seg_sessao();
  }

  function seg_origem_valida() {
    $host = $_SERVER['HTTP_HOST'] ?? '';
    foreach (['HTTP_ORIGIN', 'HTTP_REFERER'] as $k) {
      if (!empty($_SERVER[$k])) {
        $h = parse_url($_SERVER[$k], PHP_URL_HOST);
        $p = parse_url($_SERVER[$k], PHP_URL_PORT);
        $origem = $h . ($p ? ':' . $p : '');
        return $host !== '' && strcasecmp($origem, $host) === 0;
      }
    }
    return true;  // clientes sem Origin/Referer (ex.: CLI) ainda precisam do token
  }

  // Para endpoints que alteram estado (POST): autenticação + origem + CSRF.
  function seg_exigir_post_protegido() {
    seg_cabecalhos(false);
    seg_autenticar(true);
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
      seg_negar(405, 'Use POST.');
    }
    if (!seg_origem_valida()) {
      seg_negar(403, 'Origem da requisição não permitida.');
    }
    $token = seg_sessao();
    $enviado = $_SERVER['HTTP_X_CSRF_TOKEN'] ?? '';
    session_write_close();  // não segura o lock da sessão durante execuções longas
    if (!is_string($enviado) || !hash_equals($token, $enviado)) {
      seg_negar(403, 'Token CSRF ausente ou inválido. Recarregue a página.');
    }
  }

  // Para páginas HTML.
  function seg_pagina() {
    seg_cabecalhos(true);
    seg_autenticar(false);
    $t = seg_sessao();
    session_write_close();
    return $t;
  }

  function seg_nonce() {
    return $GLOBALS['CSP_NONCE'];
  }

  // Limites de upload (bytes por arquivo e número de arquivos).
  function seg_limites() {
    $mb = (int)(getenv('CIENTOMETRIA_MAX_MB_ARQUIVO') ?: 200);
    $n = (int)(getenv('CIENTOMETRIA_MAX_ARQUIVOS') ?: 50);
    return [$mb * 1024 * 1024, $n];
  }

  function seg_diretorio_temporario($prefixo) {
    $base = getenv('CIENTOMETRIA_DIR_UPLOAD') ?: sys_get_temp_dir() . '/cientometria_upload';
    if (!is_dir($base)) { @mkdir($base, 0700, true); }
    $dir = $base . '/' . $prefixo . bin2hex(random_bytes(8));
    if (!mkdir($dir, 0700)) {
      seg_negar(500, 'Falha ao criar diretório temporário.');
    }
    // V12: seg_negar()/exit() não executam o `finally` de quem chamou; a remoção no
    // encerramento do script vale também nesses casos (e é inofensiva se já foi removido).
    register_shutdown_function('seg_remover_diretorio', $dir);
    return $dir;
  }

  function seg_remover_diretorio($dir) {
    if (!is_dir($dir)) return;
    foreach (scandir($dir) as $f) {
      if ($f === '.' || $f === '..') continue;
      $p = $dir . '/' . $f;
      is_dir($p) && !is_link($p) ? seg_remover_diretorio($p) : @unlink($p);
    }
    @rmdir($dir);
  }

  // Recebe $_FILES['files'] com validação de nome, extensão, tamanho e quantidade.
  function seg_receber_uploads($dir) {
    if (!isset($_FILES['files']) || !is_array($_FILES['files']['name'])) {
      seg_negar(400, 'Nenhum arquivo enviado.');
    }
    [$max, $maxN] = seg_limites();
    $ext_ok = ['csv', 'tsv', 'txt', 'xlsx', 'xls', 'ris', 'bib', 'bibtex', 'nbib'];
    $n = count($_FILES['files']['name']);
    if ($n > $maxN) seg_negar(413, "Máximo de $maxN arquivos por envio.");
    $saida = [];
    for ($i = 0; $i < $n; $i++) {
      $erro = $_FILES['files']['error'][$i];
      if ($erro !== UPLOAD_ERR_OK) {
        seg_negar(400, "Falha no upload do arquivo " . ($i + 1) . " (código $erro).");
      }
      $nome = preg_replace('/[^A-Za-z0-9._-]/', '_', basename((string)$_FILES['files']['name'][$i]));
      $nome = ltrim($nome, '.');
      if ($nome === '' || strlen($nome) > 150) seg_negar(400, 'Nome de arquivo inválido.');
      $ext = strtolower(pathinfo($nome, PATHINFO_EXTENSION));
      if (!in_array($ext, $ext_ok, true)) seg_negar(415, "Extensão não aceita: .$ext");
      $tam = (int)$_FILES['files']['size'][$i];
      if ($tam <= 0 || $tam > $max) seg_negar(413, "Arquivo vazio ou maior que o limite: $nome");
      $destino = $dir . '/' . sprintf('%03d', $i) . '_' . $nome;
      if (!is_uploaded_file($_FILES['files']['tmp_name'][$i])
          || !move_uploaded_file($_FILES['files']['tmp_name'][$i], $destino)) {
        seg_negar(400, "Falha ao receber $nome.");
      }
      @chmod($destino, 0600);
      $saida[] = ['caminho' => $destino, 'nome' => $nome];
    }
    return $saida;
  }

  // Um único pacote ZIP de execução (campo "pacote"). Só o recebe; toda a validação do conteúdo
  // (estrutura, caminhos, links, zip bomb, SHA-256) é do Python (cientometria/pacote.py).
  function seg_receber_pacote($dir) {
    if (!isset($_FILES['pacote']) || is_array($_FILES['pacote']['name'])) {
      seg_negar(400, 'Envie um único arquivo .zip no campo "pacote".');
    }
    $max = (int)(getenv('CIENTOMETRIA_MAX_MB_PACOTE') ?: 512) * 1024 * 1024;
    $erro = $_FILES['pacote']['error'];
    if ($erro !== UPLOAD_ERR_OK) seg_negar(400, "Falha no upload do pacote (código $erro).");
    $ext = strtolower(pathinfo((string)$_FILES['pacote']['name'], PATHINFO_EXTENSION));
    if ($ext !== 'zip') seg_negar(415, 'O pacote deve ser um arquivo .zip.');
    $tam = (int)$_FILES['pacote']['size'];
    if ($tam <= 0 || $tam > $max) seg_negar(413, 'Pacote vazio ou maior que o limite.');
    $destino = $dir . '/pacote.zip';
    if (!is_uploaded_file($_FILES['pacote']['tmp_name'])
        || !move_uploaded_file($_FILES['pacote']['tmp_name'], $destino)) {
      seg_negar(400, 'Falha ao receber o pacote.');
    }
    @chmod($destino, 0600);
    return $destino;
  }
  // Nome da ferramenta: lido de cientometria/versao.py (APP_NOME), o único lugar a mudar.
  // Só leitura de uma constante de texto; se o arquivo mudar de formato, usa o nome padrão.
  function seg_app_nome() {
    static $nome = null;
    if ($nome !== null) return $nome;
    $nome = 'Cientometria';
    $txt = @file_get_contents(__DIR__ . '/cientometria/versao.py');
    if ($txt !== false && preg_match('/^APP_NOME\s*=\s*"([^"\\\r\n]{1,80})"/m', $txt, $m)) $nome = $m[1];
    return $nome;
  }

  // Tema claro/escuro da interface (só apresentação; não toca em dados nem na triagem).
  // Padrão: preferência do sistema (prefers-color-scheme). A escolha manual fica no localStorage
  // do navegador ("tema": claro | escuro; ausente = automático). Script com nonce, sem handler inline.
  function seg_tema_cabecalho() {
    $escuro = '--bg:#0f172a; --bg2:#020617; --nav:#0b1220; --card:#111827; --card-a:rgba(17,24,39,.9);'
      . ' --borda:#243041; --borda2:#1f2937; --muted:#94a3b8; --text:#e5e7eb; --text2:#cbd5e1;'
      . ' --campo:#0b1220; --realce:#1e293b; --desab:#475569; --btn:#0ea5e9; --btn-texto:#06202d;'
      . ' --aviso-bg:#1f1a0b; --erro-bg:#200b0b; --ok:#22c55e; --warn:#f59e0b; --bad:#ef4444; --accent:#38bdf8;'
      . ' --nA:#86efac; --nB:#7dd3fc; --nP:#fcd34d; --nD:#fca5a5; --sombra:0 10px 30px rgba(0,0,0,.2); color-scheme:dark;';
    $claro = '--bg:#f8fafc; --bg2:#eef2f7; --nav:#ffffff; --card:#ffffff; --card-a:#ffffff;'
      . ' --borda:#cbd5e1; --borda2:#e2e8f0; --muted:#475569; --text:#0f172a; --text2:#334155;'
      . ' --campo:#ffffff; --realce:#e0f2fe; --desab:#94a3b8; --btn:#0284c7; --btn-texto:#ffffff;'
      . ' --aviso-bg:#fef3c7; --erro-bg:#fee2e2; --ok:#15803d; --warn:#b45309; --bad:#b91c1c; --accent:#0369a1;'
      . ' --nA:#166534; --nB:#075985; --nP:#92400e; --nD:#991b1b; --sombra:0 2px 8px rgba(15,23,42,.08); color-scheme:light;';
    echo "<style>\n:root { $escuro }\n"
      . "@media (prefers-color-scheme: light) { :root:not([data-tema=\"escuro\"]) { $claro } }\n"
      . ":root[data-tema=\"claro\"] { $claro }\n"
      . ".tema-btn { background:none; border:1px solid var(--borda); color:var(--muted); border-radius:8px;"
      . " padding:5px 9px; font-size:12px; cursor:pointer; }\n</style>\n";
    $n = htmlspecialchars(seg_nonce(), ENT_QUOTES);
    echo <<<JS
<script nonce="$n">
(function () {
  var ROT = {auto: 'Tema: automático', claro: 'Tema: claro', escuro: 'Tema: escuro'};
  var PROX = {auto: 'claro', claro: 'escuro', escuro: 'auto'};
  function ler() { try { var t = localStorage.getItem('tema'); return (t === 'claro' || t === 'escuro') ? t : 'auto'; } catch (e) { return 'auto'; } }
  function aplicar(t) {
    if (t === 'auto') document.documentElement.removeAttribute('data-tema');
    else document.documentElement.setAttribute('data-tema', t);
    document.querySelectorAll('.tema-btn').forEach(function (b) { b.textContent = ROT[t]; b.dataset.tema = t; });
    document.dispatchEvent(new CustomEvent('temamudou'));
  }
  aplicar(ler());
  document.addEventListener('DOMContentLoaded', function () {
    aplicar(ler());
    document.querySelectorAll('.tema-btn').forEach(function (b) {
      b.addEventListener('click', function () {
        var t = PROX[ler()];
        try { if (t === 'auto') localStorage.removeItem('tema'); else localStorage.setItem('tema', t); } catch (e) {}
        aplicar(t);
      });
    });
  });
})();
</script>

JS;
  }
  function seg_tema_botao() {
    return '<button type="button" class="tema-btn" title="Alternar tema: automático (preferência do sistema) → claro → escuro">Tema: automático</button>';
  }
}

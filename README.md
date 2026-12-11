# dashboard-cientometria — plataforma de cientometria reproduzível

Importe exportações de várias bases bibliográficas, aplique o método de triagem documentado no artigo
(escore composto C\*, R\*, T\*, A\*), meça a robustez do resultado, rode análises bibliométricas e gere
relatórios reproduzíveis — sem depender dos notebooks originais.

> **Aviso metodológico.** A triagem é automática (casamento de termos + escore ponderado). **Não há revisão
> manual registro a registro**, então não existe concordância entre revisores. Os escores 0–100 são *relativos
> ao corpus* (min–max): o "100" não é qualidade absoluta, e o rótulo "Núcleo A" (corte fixo em 70) depende da
> composição do corpus. A posição no ranking é mais estável que o rótulo. Os artigos do estrato mais alto
> devem ser conferidos manualmente.

## Para quem é

Para quem vai começar uma revisão bibliográfica ou um mapeamento cientométrico em várias bases e precisa
**saber por onde começar a ler** e **mostrar como chegou ao corpus**: iniciação científica, TCC, dissertação,
tese ou uma revisão exploratória antes de uma revisão sistemática. O estudo de caso do artigo é previsão de
inundações com IA, mas os termos da triagem são editáveis por projeto — o mesmo fluxo serve para outro tema.

Em poucos passos, sem programar:

1. **Crie um projeto** e importe as exportações (Lens, Scopus, IEEE Xplore, SciELO, Web of Science, OpenAlex,
   RIS, BibTeX). O diagnóstico mostra o que foi lido de cada arquivo e o que se perderia.
2. **Rode a triagem** com os termos do seu tema: o corpus sai ordenado por um escore com componentes visíveis,
   e cada registro removido tem o motivo.
3. **Confira a robustez**: comparação entre modos e sensibilidade aos pesos dizem o quanto o resultado depende
   das escolhas.
4. **Explore os gráficos** (produção anual, palavras-chave, rede de coocorrência, mapa temático, sobreposição
   entre bases), cada um com uma leitura guiada e perguntas para examinar os dados.
5. **Exporte** planilha, PDF, figuras no padrão de publicação e um pacote ZIP com a procedência — para o
   orientador, a banca ou o apêndice conferirem e refazerem a execução.

O sistema não substitui a leitura nem a decisão de quem pesquisa: ele organiza o ponto de partida e deixa
registrada cada decisão de processamento.

<table>
<tr>
<td width="50%"><img src="docs/imagens/02-importacao-diagnostico.png" alt="Importação e diagnóstico das exportações"><br><sub>Importação e diagnóstico de cada exportação</sub></td>
<td width="50%"><img src="docs/imagens/03-triagem-corpus.png" alt="Resultado da triagem com contagens e corpus ordenado"><br><sub>Triagem: contagens de cada etapa, estratos e corpus ordenado</sub></td>
</tr>
<tr>
<td><img src="docs/imagens/04-robustez-modos.png" alt="Comparação entre modos e sensibilidade"><br><sub>Robustez: comparação entre modos, perdas no fluxo e sensibilidade aos pesos</sub></td>
<td><img src="docs/imagens/05-analises-galeria.png" alt="Galeria de gráficos com leitura guiada"><br><sub>Gráficos com leitura guiada (números da execução e perguntas)</sub></td>
</tr>
<tr>
<td><img src="docs/imagens/07-execucoes-comparacao.png" alt="Execuções salvas e comparação"><br><sub>Execuções salvas com ID, comparação, verificação e reexecução</sub></td>
<td><img src="docs/imagens/08-relatorios.png" alt="Relatórios e exportações"><br><sub>Relatórios: planilha, PDF, figuras e pacote ZIP</sub></td>
</tr>
</table>

<sub>Capturas feitas com dados sintéticos (`python scripts/capturas_tela.py`); os números não são os do artigo.</sub>

## Documentação

| Documento | Conteúdo |
|---|---|
| [METHODOLOGY.md](METHODOLOGY.md) | o método, os modos e as versões |
| [ARCHITECTURE.md](ARCHITECTURE.md) | módulos e decisões arquiteturais |
| [MIGRATION.md](MIGRATION.md) | origem e destino de cada componente dos três repositórios |
| [docs/AUDITORIA.md](docs/AUDITORIA.md) | inventário, duplicidades e achados da auditoria |
| [docs/avaliacao/](docs/avaliacao/README.md) | avaliação experimental: deduplicação (P/R/F1), reprodutibilidade, sensibilidade, desempenho, SUS |
| [TODO.md](TODO.md) | pendências |

## Três modos (mesmo código, decisões explícitas)

| Modo | Versão | O que faz | Para que serve |
|---|---|---|---|
| `original` | `original-2026.01` | Reproduz o procedimento de jan/2026 (`referencia/`), inclusive suas falhas | Replicar e auditar o artigo |
| `variante_exclusao` | `variante-1` | Muda **só** a exclusão `dam/dike/levee` (trecho → palavra inteira) | Medir quanto o resultado depende dessa decisão |
| `corrigida` | `corrigida-2` | Corrige leitura de colunas, mantém registros sem DOI e normaliza DOI | Uso futuro; **muda os números** |

Não se escolhe o modo para "chegar" a um resultado esperado: o objetivo é mostrar a diferença entre eles.
Os números do artigo (16.845 → 11.547 → 2.068 → 13/494/1.508/53) são **referências históricas a verificar**,
não metas.

## Instalação

### Requisitos

| Item | Versão | Observação |
|---|---|---|
| Python | **3.11 ou 3.12** | as versões testadas no CI; ver "Problemas comuns" para 3.13+ |
| PHP | 8.x (CLI) | só para o dashboard; a linha de comando não precisa |
| R | opcional | só para a comparação com o bibliometrix |

As bibliotecas Python têm **versões fixadas** em `requirements.txt` para que os resultados sejam
reprodutíveis (o manifesto de cada execução registra as versões usadas). Instale-as num ambiente virtual
próprio, sem atualizar para versões mais novas.

### Passo a passo (Linux e macOS)

1. Instale o Python 3.12 e o PHP, se ainda não tiver:

   ```bash
   sudo dnf install python3.12 php-cli            # Fedora
   ```

   ```bash
   sudo apt install python3.12 python3.12-venv php-cli   # Debian/Ubuntu
   ```

   ```bash
   brew install python@3.12 php                   # macOS (Homebrew)
   ```

2. Crie o ambiente virtual **fora** da pasta do repositório e ative-o:

   ```bash
   python3.12 -m venv ~/.venvs/cientometria
   ```

   ```bash
   source ~/.venvs/cientometria/bin/activate
   ```

3. Instale as dependências (na pasta do repositório):

   ```bash
   pip install -r requirements.txt
   ```

4. Confira a instalação. Deve mostrar `3.12.x` e `ok`:

   ```bash
   python3 -c "import sys, pandas, numpy, rapidfuzz, networkx, matplotlib, openpyxl; print(sys.version); print('ok')"
   ```

5. Suba o dashboard **no mesmo terminal**, com o ambiente ativado (ver [Dashboard](#dashboard)). O PHP chama
   `python3`, que dentro do ambiente ativado é o Python correto. Em cada nova sessão, ative o ambiente
   (passo 2, segundo comando) antes de subir o servidor.

No Windows, use o [WSL](https://learn.microsoft.com/windows/wsl/) e siga os passos de Debian/Ubuntu, ou use
o Docker (abaixo), que já traz tudo instalado.

Para testes e verificações: `pip install -r requirements-dev.txt` (inclui pytest, ruff, bandit e Playwright).

### Problemas comuns

| Sintoma | Causa | Solução |
|---|---|---|
| `ModuleNotFoundError: No module named 'networkx'` (ou `rapidfuzz`, `matplotlib`) na triagem | dependências não instaladas, ou o servidor PHP foi iniciado num terminal sem o ambiente ativado | refaça os passos 2–5; após um `git pull`, rode de novo `pip install -r requirements.txt` |
| `Failed to build 'matplotlib'` / `Python dependency not found` durante o `pip install` | Python 3.13+ (por exemplo, o 3.14 do Fedora): não há pacote pronto (*wheel*) das versões fixadas e o pip tenta compilar | use Python 3.12 num ambiente virtual (passos 1–3) |
| `Defaulting to user installation because normal site-packages is not writeable` | `pip` rodando fora de um ambiente virtual | ative o ambiente virtual antes do `pip install` |
| `externally-managed-environment` | a distribuição protege o Python do sistema (PEP 668) | use o ambiente virtual; não use `--break-system-packages` |
| upload recusado ou arquivo grande cortado | limites padrão do PHP | suba o servidor com os parâmetros `-d upload_max_filesize=...` mostrados em [Dashboard](#dashboard) |

Atualizar para versões mais novas das bibliotecas pode funcionar, mas deixa de ser o ambiente testado: o
agrupamento de Louvain, por exemplo, pode variar entre versões do `networkx`/`numpy`
(ver `docs/AUDITORIA_RESULTADOS_BIBLIOMETRICOS.md`).

## Dashboard

```bash
php -d upload_max_filesize=512M -d post_max_size=512M -d max_file_uploads=50 -S 127.0.0.1:8000 router.php
```

Use sempre `router.php`: sem ele, o servidor embutido do PHP serve qualquer arquivo da pasta, inclusive
`projetos/` (exportações licenciadas) e `.git`.

Abra http://localhost:8000. Seções: **Projetos → Importação e diagnóstico → Triagem → Robustez e modos →
Análises bibliométricas → Execuções e comparação → Relatórios**. A página `triagem_rapida.php` faz uma triagem
avulsa, sem projeto. Os projetos ficam em `./projetos` (ou em `$CIENTOMETRIA_PROJETOS`), fora do Git.

Termos da triagem de projeto: em **Triagem → Parâmetros**, os campos de termos (tema, métodos, dados A/B, exclusão)
vêm preenchidos com as listas do modo escolhido. Para outro assunto, edite-os e marque "aplicar estes termos": a
execução fica *personalizada* e as listas usadas vão para o manifesto. Sem marcar, vale a receita do modo.

Exportação: em **Relatórios**, a planilha completa (`resultados.xlsx`) abre com as abas `procedencia`
(ferramenta, versão, modo, versão do método, hash do corpus, impressão digital das entradas, dependências) e
`procedencia_fontes` (arquivos com SHA-256), seguidas do corpus com todas as colunas e de uma aba por análise.
Também há PDF, Markdown, `parametros.json`, CSVs e o pacote ZIP completo. Ocultar colunas na tela não afeta
as exportações.

Tema claro/escuro: por padrão segue a preferência do sistema operacional/navegador; o botão **Tema** (no menu
lateral e no topo da triagem rápida) alterna automático → claro → escuro, e a escolha fica salva no navegador.
Para capturas de tela em artigos, o tema claro costuma imprimir melhor. É só apresentação: não altera dados nem
resultados.

Com Docker (R opcional: `--build-arg COM_R=1`; a porta fica só em 127.0.0.1 do host):

```bash
docker compose up --build
```

Se o Docker Hub limitar requisições, use um espelho da imagem base:

```bash
docker build --build-arg IMAGEM_BASE=mirror.gcr.io/library/php:8.3-cli-bookworm -t dashboard-cientometria:local .
```

### Acesso e segurança

Sem configuração, só o próprio computador (loopback) acessa a interface. Para acessar de outra máquina,
defina usuário e senha (HTTP Basic; use HTTPS num proxy reverso):

```bash
export CIENTOMETRIA_USUARIO=pesquisa
```

```bash
export CIENTOMETRIA_SENHA_HASH="$(php -r 'echo password_hash("troque-esta-senha", PASSWORD_DEFAULT);')"
```

Acesse por `localhost`/`127.0.0.1`: outros nomes no cabeçalho `Host` são recusados (proteção contra DNS
rebinding). Para usar um nome de servidor, liste-o em `CIENTOMETRIA_HOSTS` (separados por vírgula) e configure
credenciais. Atrás de proxy reverso a senha é sempre exigida.

Limites por processo (contra negação de serviço): `CIENTOMETRIA_MEMORIA_MAX_MB` (padrão 6144),
`CIENTOMETRIA_TEMPO_MAX_S` (3600), `CIENTOMETRIA_MAX_MB_DESCOMPACTADO` (512 por planilha .xlsx).

Outras variáveis: `CIENTOMETRIA_MAX_MB_ARQUIVO` (padrão 200), `CIENTOMETRIA_MAX_ARQUIVOS` (50),
`CIENTOMETRIA_PROJETOS` (pasta dos projetos), `CIENTOMETRIA_DIR_UPLOAD` (temporários).
`CIENTOMETRIA_PERMITIR_SEM_SENHA=1` só deve ser usado atrás de porta publicada em 127.0.0.1 (como no
docker-compose). Relatório completo de segurança e estabilidade, com evidências: `docs/SEGURANCA.md`.
Validação em caixa-preta de uma instância em execução:

```bash
python scripts/validacao_seguranca.py --base http://127.0.0.1:8000
```

## Linha de comando (sem dashboard)

```bash
python -m cientometria projeto-criar "Revisão enchentes"
```

```bash
python -m cientometria importar revisao-enchentes exportacoes/*.csv exportacoes/*.ris
```

```bash
python -m cientometria diagnosticar revisao-enchentes --modo original
```

```bash
python -m cientometria executar revisao-enchentes --modo original --rotulo "réplica do artigo"
```

```bash
python -m cientometria execucoes revisao-enchentes
```

```bash
python -m cientometria comparar revisao-enchentes <id_a> <id_b>
```

```bash
python -m cientometria reproduzir revisao-enchentes <id>
```

Cada execução cria `projetos/<projeto>/execucoes/<data>_<id>/` com `manifesto.json`, `corpus.csv`,
`consolidado.csv`, `diagnosticos/` (campos ausentes, limitações, duplicatas para revisão), `bibliometria/`,
`graficos/` (PNG 300 dpi) e `relatorios/` (CSV, XLSX, PDF, relatório metodológico em Markdown, parâmetros).

### Exportar e importar execuções (ZIP)

Cada execução pode ser baixada como um ZIP completo (resultados, diagnósticos, bibliometria, redes,
gráficos, relatórios PDF/MD/XLSX e manifesto com o SHA-256 de cada arquivo), com ou sem as exportações
originais das bases (licença!). Importar mostra o inventário antes de qualquer alteração; **restaurar**
recupera os resultados sem recalcular, preservando ID e procedência; **reexecutar** cria uma execução nova
a partir dos arquivos e parâmetros registrados, e só é possível com as exportações de origem.

```bash
python -m cientometria exportar <projeto> <id> [--sem-entradas] [--saida pasta]
python -m cientometria verificar-pacote pacote.zip
python -m cientometria importar-pacote <projeto> pacote.zip
python -m cientometria reexecutar <projeto> <id>
```

Detalhes, formato e garantias: `docs/EXPORTACAO_EXECUCOES.md`.

### Figuras e tabelas no formato do capítulo

Cada execução com gráficos gera também `relatorios/figuras_capitulo/` (PNG 300 dpi, rótulos em português, rodapé
"Fonte: Elaborado pelos autores com <nome> <versão>, execução <id>.", com o nome de `APP_NOME` em
`cientometria/versao.py`): evolução de Deep Learning, ML clássico e Ensemble desde 2018 (frequência e
participação, sem o ano parcial) e mapa temático dos agrupamentos de palavras-chave, com as tabelas em CSV e no
XLSX. Também saem a reconciliação das contagens de tecnologias por campo (`tecnologias_reconciliacao`) e a
comparação de agrupamentos sem/com normalização de palavras-chave. A **normalização de variantes** (hífen/espaço,
plural, siglas) é opcional e **desligada por padrão** (`--normalizar-palavras-chave`). Nada disso altera a triagem,
o corpus, os estratos nem a versão do método. Detalhes: `docs/FIGURAS_CAPITULO.md`.

Os demais gráficos (`graficos/01…18`) seguem o mesmo padrão de publicação: 300 dpi, rótulos em português, a
mesma tipografia e paleta e o mesmo rodapé "Fonte" com o ID da execução. Podem ir direto para artigo ou
dissertação. Execuções anteriores mantêm as imagens como foram geradas; para o novo padrão, use **Reexecutar**.

No painel (aba 5) todos os gráficos, inclusive os do capítulo (marcados "formato do capítulo"), ficam numa galeria
única com miniaturas do mesmo tamanho (clique para ampliar) e uma **leitura guiada** ao lado: o que o gráfico
mostra, números desta execução e perguntas para examinar os dados (`cientometria/leituras.py`). Os números são
calculados pelo pacote Python a partir dos arquivos salvos da execução, então valem também para execuções antigas;
são descritivos e não fazem julgamento automático nem alteram a triagem.

A **triagem rápida** (1ª versão, sem projeto) usa o mesmo pacote: lista os registros removidos em cada etapa da
deduplicação com o motivo (`diagnostico.removidos_na_deduplicacao`, que só classifica o que a consolidação já
decidiu e confere com as contagens) e mostra fluxo, estratos e escore como imagens embutidas
(`graficos.embutidos`), no lugar dos gráficos que eram feitos em R.

## Uso como biblioteca

```python
from cientometria import Config, executar, carregar_fontes
from cientometria import robustez, diagnostico

bases, fontes = carregar_fontes(["lens-export.csv", "scopus-sem-filtro.csv"], Config.original())
orig = executar(bases, Config.original())
print(orig.contagens, orig.estratos())
print(robustez.sensibilidade_pesos(orig, n=10000, seed=42))
print(diagnostico.exclusao_por_trecho(orig))
```

Formatos aceitos: CSV, TSV, TXT, XLSX, RIS, BibTeX e Web of Science (texto). Bases reconhecidas pelas colunas:
Scopus, Web of Science, Lens, IEEE Xplore, SciELO, OpenAlex; outras usam o mapeamento genérico.

## Reproduzir o artigo

1. Coloque as 8 exportações originais numa pasta, com os nomes `lens-export.csv`, `lens-export-port.csv`,
   `scopus-sem-filtro.csv`, `scopus-com-filtro.csv`, `scopus-port.csv`, `ieee-export.csv`, `SciELO.csv`,
   `SciELO-port.csv`.
2. Compare com as referências históricas nos três modos:

```bash
python -m cientometria referencia /caminho/da/pasta
```

3. Rode os testes com dados reais (equivalência pacote × scripts originais e números históricos):

```bash
CIENTOMETRIA_EXPORTACOES_ORIGINAIS=/caminho/da/pasta python -m pytest tests/test_dados_reais.py -v
```

Divergência é achado a investigar e documentar em `docs/AUDITORIA.md`, nunca motivo para mudar o método.
O corpus publicado (2.068 registros) pode ser conferido sem as exportações:

```bash
python -m cientometria verificar-corpus DB_Cientometria_Expandida_ver01.xlsx
```

## Testes e verificações

```bash
python -m pytest -q
```

```bash
ruff check cientometria scripts tests && bandit -q -r cientometria && python scripts/verificar_repositorio.py
```

Os testes que dependem de dados não versionados são pulados sem eles. Comparação com os resultados
originais do R (`analise-aprofundada-v3`):

```bash
CIENTOMETRIA_CORPUS_PUBLICADO=…/dados/DB_Cientometria_COMPLETA.csv CIENTOMETRIA_RESULTADOS_R=…/resultados_cientometria python -m pytest tests/test_comparacao_r.py -v
```

`tests/test_equivalencia_original.py` executa os scripts originais e o pacote sobre exportações **sintéticas**
e exige resultados idênticos. Isso prova a equivalência do código, **não** a reprodução do artigo, que exige
as exportações reais.

## Dados

As exportações da Lens, Scopus, IEEE Xplore, SciELO, Web of Science e OpenAlex têm licença das bases e
**não são redistribuídas** aqui. Cada pessoa usa as próprias exportações.

## Licença

O código está sob a licença MIT (`LICENSE`). A licença cobre o código e a documentação deste repositório;
as exportações das bases bibliográficas não são cobertas por ela (ver "Dados").

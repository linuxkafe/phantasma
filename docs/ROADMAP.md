# Roadmap

## [HIGH] Project Initialisation & AES Setup
- Impact: High
- Effort: Low
- Status: done

## [HIGH] Core Voice Pipeline Integration
- Impact: High
- Effort: High
- Status: done
- Description: Integrate openWakeWord → Whisper → Ollama → Piper pipeline in assistant.py with VAD gating
- Completed: 2026-09-17 (commit eb41968)

## [HIGH] Skills System Implementation
- Impact: High
- Effort: Medium
- Status: todo
- Description: Dynamic skill loader; base skill classes; example skills (calc, weather, music, memory)

## [HIGH] Long-term Memory (SQLite RAG)
- Impact: High
- Effort: Medium
- Status: todo
- Description: Skill for "memoriza isto..." / "o que memorizei?" with SQLite storage and retrieval

## [HIGH] SearxNG Web Search RAG
- Impact: High
- Effort: Medium
- Status: todo
- Description: Skill to enrich Ollama responses with real-time search via local SearxNG

## [HIGH] Tuya Local Control Skill
- Impact: High
- Effort: Medium
- Status: todo
- Description: skill_tuya.py with DPS mapping (1=switch, 20=light); DHCP reservation required

## [HIGH] Xiaomi Local Control Skill
- Impact: High
- Effort: Medium
- Status: todo
- Description: skill_xiaomi.py for Viomi vacuum and Yeelight via python-miio

## [MEDIUM] REST API & CLI
- Impact: Medium
- Effort: Low
- Status: done
- Description: Flask /api/command endpoint; phantasma-cli.sh wrapper
- Completed: 2026-09-17 (src/api/ implemented)

## [MEDIUM] Audio Feedback System
- Impact: Medium
- Effort: Low
- Status: todo
- Description: Random music snippet + greeting on hotword using mpg123

## [MEDIUM] Systemd Service & Deployment
- Impact: Medium
- Effort: Low
- Status: todo
- Description: phantasma.service with venv PATH, Nice=19, auto-restart

## [LOW] Config Management & Validation
- Impact: Low
- Effort: Low
- Status: todo
- Description: config.py schema validation; device discovery helpers

## [LOW] Custom Hotword Training
- Impact: Low
- Effort: High
- Status: in-progress (T071)
- Description: Wizard de **inscricao** por utilizador — cada pessoa treina a
  palavra de acordar na sua propria voz. Decisao do dono em 2026-10-13: o
  treino corre no **Google Colab** do openWakeWord, nao localmente. Isto e uma
  **excepcao deliberada** ao non-goal "Cloud-dependent voice processing", e a
  unica vez em que dados biometricos do dono cruzam um terceiro. A excepcao
  esta escrita no `CLAUDE.md` com o custo registado; nao a estender.

  O que continua local: inferencia. O `.onnx` resultante e importado e carregado
  pelo `HotwordDetector` como hoje.

  **Inscricao, nao identificacao.** O modelo responde "alguem disse a palavra",
  nao "quem disse". A microphone ouve quem estiver na sala. Per-user significa um
  modelo por pessoa, nao controlo de acesso.

  **O ponto fraco e conhecido:** o openWakeWord controla falsos positivos com um
  corpus de fala/ ruido que so existe descarregado. Por isso o wizard inclui um
  passo de medicao de falsos positivos que o dono corre e le, em vez de eu
  prometer um numero que nao consigo medir.

## [LOW] Tuya UDP Daemon
- Impact: Low
- Effort: Medium
- Status: backlog
- Description: Background daemon to collect Tuya device state via UDP for sensors

## [LOW] Test Coverage & CI
- Impact: Low
- Effort: Medium
- Status: backlog
- Description: pytest suite; GitHub Actions CI; make check quality gates

## `--force-host` em config.py — 2026-10-13 (T070 + T071)

`deploy.sh` trata uma divergencia entre `config.py` de dev e de prod como
falha dura. Aqui dev esta certo e prod estava atrasado, que e o caso que a
regra "--force-host" existe para cobrir.

O que mudou em `config.py`: T070 acrescentou `schedules_path` e
`scheduler_poll_seconds`; T071 acrescentou `wakeword_registry_path`,
`wakeword_models_dir` e `wakeword_staging_dir`, e o arranque passa a juntar ao
`WAKEWORD_MODELS` os modelos por utilizador que existem em disco.

**Nenhum valor de host.** Todos os campos sao env-overridable pela mesma regra
que o resto do ficheiro ja usava (`os.getenv` com um default relativo ao
`BASE_DIR`). Se um destes aparecesse com `/opt/phantasma/...` escrito no
dataclass, era uma bifurcação e não uma evolução — e seria a coisa errada a
fazer.

`audio_utils.py` não divergia. `assistant.py` diverge e é sincronizado à
partida pelo próprio deploy como ponto de entrada do serviço.

---

## [HIGH] [DISCOVERED 2026-09-30] `/api/command` responde que ejecutou e não executou
- Impact: High
- Effort: Medium
- Status: backlog
- Description: `_handle_device_command` e `_handle_memory_command` (src/api/routes.py) são stubs: devolvem `CommandResponse(success=True, text="Comando de dispositivo executado.")` sem tocar num único dispositivo. A rota de voz `/api/voz` chamava-os e por isso confirmava falsamente que a luz se apagou — corrigido em T054, que passou `/api/voz` a `pipeline.respond_to_text`. **A mentira continua viva em `/api/command`**. Não foi corrigida em T054 porque o cliente Android (o único caller no repo) tinha um contrato próprio; esse cliente foi removido a 2026-09-30, portanto a razão já não existe e a decisão tem de ser revista. Ou `/api/command` passa pelo pipeline, ou passa a dizer que não faz nada. Enquanto lá estiver, um `success=True` vindo de `/api/command` não significa nada. Note-se que a rota continua na gate de comandos (`/comando`, `/device_action`, `/api/command`) e por isso aceita um token de máquina que qualquer programa na rede possa ter.

## [MEDIUM] [DISCOVERED 2026-09-30] `/api/voz` não abre a janela de feedback
- Impact: Medium
- Effort: Low
- Status: backlog
- Description: `_process_speech` (assistant.py) abre uma janela de feedback depois de uma resposta do LLM, para o "obrigado"/"não faz sentido" em linguagem natural (SD-DOMAIN-001). `/api/voz` responde e não abre. A caixa está lá; a rota de voz é que não a usa. Fora do âmbito de T054 por ser ortogonal ao defeito reportado.

## [MEDIUM] Migrate off webrtcvad (drop setuptools<81 pin)
- Impact: Medium
- Effort: Medium
- Status: backlog
- Description: [DISCOVERED mid-task T031] Replace webrtcvad 2.0.10 (imports pkg_resources; setuptools>=81 removed it) with a pkg_resources-free VAD binding, then lift the `setuptools>=61,<81` pin in pyproject.toml and Dockerfile. setuptools<81 is EOL — this is a stopgap.

## [MEDIUM] Compose healthcheck mismatch in assistant mode
- Impact: Medium
- Effort: Low
- Status: backlog
- Description: [DISCOVERED mid-task T031] docker-compose.yml healthcheck curls :5000/health, which is only served in `api` mode; assistant mode container shows `unhealthy` while the pipeline runs fine. Fix: make assistant mode expose health, or change healthcheck.
## [MEDIUM] [DISCOVERED 2026-09-27] GMIF não classifica nós do grafo

- **Impact**: médio. O grafo tem 2 nós + 1 aresta para 61 memórias. Só a
  aresta tem claim GMIF (`logical_form`, `level=M3`, `validation_type`).
  Os 2 nós têm `extraction_confidence=0.0`, `validation_confidence=0.0`,
  `logical_form=''`, `level=NULL`, `validation_type=NULL`. O
  `node_gmif_confidence=0.8` que aparece nos nós é um default fixo, não uma
  classificação — contar colunas não-nulas dá uma leitura enganosa.
- **Effort**: médio. Requer classificar claims nos nós, não só nas arestas.
- **Status**: por fazer — bloqueado por dependência de Ollama.
- **Why blocked**: o único caminho de saída (`_research_gap` →
  `_safe_ollama_chat`) escreve em `http://10.0.0.128:11434`, inacessível.
  O journal mostra o ciclo a correr e a falhar sempre aí, pelo que o grafo
  nunca cresce. Decidir o destino do Ollama primário é pré-requisito.
- **Related**: `skills/skill_gmif_dream.py` também usa
  `datetime.now().strftime("%H:%M") == "03:00"` — igualdade de string num
  loop de 30s. Funciona por margem, mas perde o dia se a máquina suspender
  ou o loop atrasar >60s. Redesign, não bug.

## [RESOLVIDO] [2026-09-27] `config.py` / `audio_utils.py` — bifurcação eliminada

- **Causa**: valores de host viviam no código, não no ambiente. `block_size`
  (512) e `auto_detect` (False) estavam fixos no dataclass de prod sem override
  possível, e `TTS_CACHE_DIR` estava hardcoded em `audio_utils.py`. Como não
  havia env var, a única forma de afinar a prod era bifurcar o ficheiro.
- **Correcção**: `AUDIO_BLOCK_SIZE` e `AUDIO_DEVICE_AUTO_DETECT` passaram a ser
  lidos do `.env`; `TTS_CACHE_DIR` foi promovido a campo de config (o
  `getattr(config, "TTS_CACHE_DIR", ...)` de `audio_utils.py` existia mas o
  atributo não, logo a indirecção era **inerte** e caía sempre no default
  hardcoded). Os três ficheiros passaram a ser byte-idênticos.
- **Bug adicional encontrado**: o `.env` de prod declarava `AUDIO_AUTO_DETECT`
  mas o código lê `AUDIO_DEVICE_AUTO_DETECT`. A linha estava morta — editá-la
  não fazia nada, e o default ("true") ganhava. Neutralizada com comentário.
- **Verificação (reformulada após peer review)**: os valores efectivos em prod
  **depois** são `block_size=512`, `auto_detect=False`, `device_in=0`,
  `sample_rate=16000`, `volume_percent=85`, `threshold=0.7`, `persistence=2` —
  reproduzível por qualquer revisor com
  `cd /opt/phantasma && ./venv/bin/python3 -c "...;import config;print(...)"`.
  A alegação original de "idênticos antes e depois" foi **retirada**: `/opt/phantasma`
  não tem commits e o `config.py` pré-refactor não é recuperável, portanto a
  metade "antes" era NÃO-VERIFICÁVEL e dependia apenas da palavra do autor.
  Isto é uma lacuna real de proveniência, não um sinal de que houve regressão:
  o `block_size=512` de prod é um valor que já vinha do dataclass *antes* do
  refactor e que o `validate.sh` fixa agora como invariante verificada.
- **Achado do peer review (BLOCKER, corrigido)**: mover o valor para o `.env`
  criou um *fail-open*. Sem `.env`, ou com o nome escrito errado, `block_size`
  ia a 1600 e `auto_detect` a True em silêncio — pior que a bifurcação
  anterior, que pelo menos era visível num `cmp`. Corrigido com chaves em
  `.env.example` e um gate no `deploy.sh` que falha com exit≠0.
- **Prevenção**: `deploy.sh` imprime `WARN <ficheiro> diverges` se algum destes
  divergir — é um tripwire para detetar um valor de host a vazar para o código.


## [BACKLOG] [2026-09-27] TLS / reverse proxy à frente do phantasma

**Estado:** adiado pelo utilizador — "deixa o proxy em backlog, trato disso depois".

### O que é
O serviço escuta em `0.0.0.0:5000` **em claro**, e a máquina está em
`10.0.0.111` (RFC1918). Não há reverse proxy: o `node` que ocupa :80/:443 é o
`copilot-api` em `127.0.0.1:4141`, não um proxy. O acesso externo chega ao 5000
por **port-forward do router**, e é por isso que o bind `0.0.0.0` é necessário.

### Porquê o bind NÃO pode ser mudado para 127.0.0.1
Foi-me proposto, e está errado. Sem proxy, mudar para `127.0.0.1` **tira o
acesso ao admin**. O `0.0.0.0` não é descuido: é o que torna o port-forward
funcional.

### A correcção, quando for feita
1. Reverse proxy com TLS (caddy/nginx) em `127.0.0.1:443` e `127.0.0.1:80`.
2. `proxy_pass` para `127.0.0.1:5000`.
3. **Só depois** mudar o port-forward do router para o proxy (443), não para o 5000.
4. **Só depois** mudar o bind da app para `127.0.0.1`.
5. A linha de `client_key()` em `src/api/ratelimit.py` passa a poder confiar no
   proxy — mas apenas o **último salto**, nunca o header cru. Ver o aviso no
   docstring dessa função.

### Evidência de que é urgente (mas não activo)
30 dias de log: **296 sondagens** a `.env`, `.git/config`, `.aws/credentials`,
`.codex/auth.json`, `actuator/env`, `phpinfo.php` — e 2 a `/.git-credentials`.
**Todas devolveram 404**, sem fuga de segredos, e o `/admin` OTP não foi
followers. Mas o vector continua aberto enquanto o 5000 estiver em claro.

Ver `audit-uso-rotas.md` §5.

## `--force-host` em config.py — 2026-09-28

O gate de deploy exige `config.py` byte-idêntico entre dev e prod, para
impedir que um valor de host vaze do `.env` para o código. Disparou ao
publicar a correcção do grafo/RAG.

Verificado antes de forçar:
- ASTs idênticos (mesmo código, outra formatação).
- Diff por palavras: apenas parênteses e quebras de linha. Nenhum token,
  string ou endereço diferente.
- O ficheiro já continha `10.0.0.128:11434` e `127.0.0.1:8081` antes
  desta alteração; nada novo foi introduzido.

Causa: `ruff format` reformatou `config.py` no dev e o gate compara
bytes. O código não mudou. Reformatado com `--force-host`.

## `--force-host` em config.py — 2026-10-01

O gate byte-idêntico voltou a disparar, agora por uma mudança de código
deliberada: `memory_db_path` e `brain_db_path` passaram a resolver ambos
`data/brain.db` por omissão (antes `memory.db` e `flybrain.db`). Não é um
valor de host — é a correcção de que a memória e o flybrain são UM store.
O prod já apontava ambos para `data/brain.db` via `.env`, portanto o
comportamento em produção não muda: o `.env` continua a sobrepor. O que muda
é que um checkout sem `.env` deixa de se dividir em dois ficheiros e de
mostrar um grafo vazio no `/admin`.

Verificado antes de forçar:
- A mudança está nos defaults e no comentário; nenhuma credencial, IP ou
  chave foi introduzida.
- Prod resolve ambos os nomes pelo `.env`; o default de prod não é lido.
- O gate de áudio (`block_size=512`, `auto_detect=False`) passou antes e
  depois.

Forçado com `scripts/deploy.sh --force-host`. A partir daqui os dois
ficheiros voltam a ser byte-idênticos.

---

## Pendências em aberto depois da sessão de 2026-10-01

Registo do que ficou por decidir ou por fazer depois de
`2b81839`, `5a94b35`, `9651a0b`, `bcf3937`, `7a4fea4` e `573a523`.
Nada disto está a falhar em produção neste momento; são três decisões e um
pedido de âmbito. (Ticket AES: T057.)

### 1. Edição simplificada de `.env`, talvez no grafo 3D

**Pedido do dono:** "Variáveis devia permitir edição simplificada
diretamente, se possível até diretamente no gráfico 3D."

**Estado:** não iniciado. `/admin/env` continua a ser um único `<textarea>` com
o ficheiro `.env` inteiro, uma variável por linha.

**Porque é mais do que parece:**

- Um `POST` reescreve **todas** as variáveis de `.env`, não a que se editou.
  Portanto "edição simplificada" não é um textarea mais bonito: é escrita por
  chave, com validação por variável, e um caminho que não reescreve o ficheiro
  inteiro a cada guarda.
- `.env` é onde vivem as credenciais (`PHANTASMA_COMMAND_TOKEN`, chaves de API,
  Discord). `CLAUDE.md` diz que é "o único sítio onde vivem valores de host".
  Trazê-lo para o grafo 3D punha gestão de segredos a um clique de uma
  superfície de visualização.
- A armadilha já vista duas vezes nesta sessão: uma variável de ambiente que o
  código não lê. `DREAM_OLLAMA_TIMEOUT` estava no `.env` de produção e era
  morta. Qualquer variável exposta aqui precisa de um teste que prove que
  editar aquilo muda mesmo o comportamento.

**Decisões que faltam:**

1. Que variáveis são seguras de expor? (as de dispositivo e visualização
   talvez; segredos talvez não)
2. "No grafo 3D" significa um painel nessa página, ou editar um nó do grafo?
3. Escrita por chave com validação, ou aceitar o risco do ficheiro inteiro?

### 2. `/api/graph/resolve` devolve 401 sob o bypass de loopback

**Estado:** conhecido, por corrigir, **não foi mexido** por ser uma decisão de
segurança.

O botão "Aplicar" faz `POST /api/graph/resolve`. Esse path está em
`_TOKEN_PATHS` (`src/api/routes.py:428`), e o `before_request` chama
`_command_authorized()`, que aceita o token de comando ou uma sessão de browser
— **mas não** o bypass de loopback. O bypass só abre `/admin/*`.

Medido em produção: com o bypass activo (como entram a suite e o
`deploy.sh`), o "Aplicar" responde sempre `401 Authorization required`. Com
login real funciona.

O botão esteve partido duas vezes — primeiro pelo `data-ref-mode` errado
(`2b81839`), agora pela auth. Corrigi o primeiro e deixei o segundo de fora de
propósito: alargar o bypass a `/api/graph/*` é alargar o que qualquer processo
local pode escrever, e `CLAUDE.md` proíbe mexer nos testes de segurança por
conta própria.

**Opções:** (a) nada — com login real já funciona, e o bypass é para a suite;
(b) o bypass valida também `/api/graph/*`, mantendo o log de WARNING;
(c) o browser envia o token de comando, o que resolve sem mexer na auth.

### 3. O GMIF promovou fragmentos de conversa a relações

**Estado:** observado depois do ciclo de 2026-10-01, por corrigir.

`gmif_dream` passou a correr (já não morre em `KeyError: 'label'`) e aplicou 3
arestas novas, M1 → M2, como `dream_gmif_research`. Duas ligam lixo:

```
Olá! O nome "Bimby" parece ser associado a gatos que têm nomes próprios... -> Ah, a chuva...
Olá! O nome "Bimby" parece...                                            -> Bom, parece que há um mistério aqui...
```

São fragmentos de conversa do LLM promovidos a nós do grafo. O portão de
evidência aceitou-os, o que quer dizer que o teste não é forte o suficiente
para isto. E algumas queries de pesquisa são degeneradas — uma citação de
memória e até um `SELECT * FROM tabela WHERE` foram enviados ao SearXNG.

**Risco:** cada ciclo pode acrescentar mais destas — `MAX_RESEARCH_PER_CYCLE`
é 3.

**Por abrir:** a decisão é sobre o que conta como evidência. Um nó cujo label
é uma frase de conversa não deve ser promovível, e isso é um filtro no
`_apply_research_to_graph` ou um teste no que o classificador aceita.

### Registo de validação da sessão

| | |
|---|---|
| produção | 1281 passed, 14 skipped; `/api/health` 200; seis componentes saudáveis |
| dev | 1278 passed (os 17 erros de hotword são pré-existentes, falta o modelo .onnx) |
| lint | limpo |
| backups da `brain.db` | `/tmp/opencode/predeploy/`, um por deploy |
| `.env` | `/tmp/opencode/env.bak.20261001-150556` |

---

## [HIGH] [DISCOVERED 2026-10-02] O grafo 3D não renderiza num clone

O `/admin/brain` embute `/memory/3d`, que carrega
`public/vendor/three.module.js`, `public/vendor/OrbitControls.js`,
`public/vendor/mermaid.min.js` e `public/static/mermaid_graph.mjs`.

**Nenhum dos quatro está no git.** `git ls-files public` devolve só
`explorer.mjs`. Todos os quatro existem em `/opt/phantasma/public/`, e só lá.

**Efeito:** num clone limpo, `/memory/3d` fica em "a carregar o grafo..." para
sempre e o canvas nunca aparece. Não dá 404 no `/admin/brain`, não dá erro de
consola útil — o `importmap` resolve e o `mermaid_graph.mjs` é `type=module`,
portanto a falha aparece só como um módulo em falta. A mesma classe de
problema que o T057 registou com o `ADMIN_TEMPLATE`: **devolve 200 e não
funciona.**

**Decisão que falta:** `public/vendor/` é biblioteca de terceiros e deve ser
ignorada com um `make fetch-assets` (ou um `.gitignore` + nota de instalação);
`public/static/mermaid_graph.mjs` é código nosso e devia estar no git. Os dois
não podem ser tratados da mesma maneira.

**Nota:** esta descoberta foi feita porque T058 precisava de screenshots. Não
foi corrigida — é um ficheiro que não escrevi e não revi.

## [MEDIUM] [DISCOVERED 2026-10-02] `#corrigir` é markup morto em `/admin/brain`

`<section id="corrigir">` está **fora** do `</main>` do `BRAIN_TEMPLATE`
(`src/api/admin.py:1762`), e por isso é filho directo de `<body>`. Medido em
produção a 1440×900: `y=985`, altura **12821px**, inteiramente fora do
viewport, e `document.elementFromPoint` sobre os seus `<input>` devolve `null`.
Isto é, inalcançável, em todos os tamanhos.

Duplica o editor que existe de facto em `/admin/memory`. A barra de topo
fullscreen escondia-o por acidente (`body{overflow:hidden}`); com a página em
fluxo passaria a roubar ~549px de uma janela de 900px ao grafo, por isso o T058
o esconde **de propósito** (`body.brain-fullscreen > #corrigir{display:none}`)
em vez de o apagar.

**Decisão que falta:** apagar, ou mover para dentro do `main` com um sítio onde
seja alcançável. Apagar é a hipótese óbvia — mas há um link
`<a href="#corrigir">` no mesmo template que também morre com ele, e isso é
informação que o dono tem de ter antes de decidirmos.

## [MEDIUM] [DISCOVERED 2026-10-02] `test_brain_layout_rendered.py` aponta para produção

`BASE = os.environ.get("PHANTASMA_URL", "http://127.0.0.1:5000")` e `:5000` é
`/opt/phantasma/assistant.py` — a cópia de produção, separada da árvore de
desenvolvimento. Um teste de layout que corre contra o deploy de ontem passa
com o código de hoje quebrado, e é exactamente o modo de falha que o comentário
`OWNER_VIEWPORT` do `test_brain_hub_clickables.py` descreve ("passa em CI e falha
no ecrã do dono").

`tests/test_brain_top_line.py` resolve isto para o `/admin/brain`: levanta o seu
próprio servidor efémero, como o `test_brain_hub_clickables.py`. O ficheiro
antigo devia fazer o mesmo.

### Registo de validação (T058, 2026-10-02)

| | |
|---|---|
| suite completa (dev) | 1344 passed, 17 errors |
| os 17 errors | `test_hotword.py`, `melspectrogram.onnx` em falta no pacote instalado — pré-existentes, os mesmos do T057 |
| `tests/test_brain_top_line.py` | 25 passed; **23 falham contra o `HEAD` antigo** (falsificação verificada) |
| falsificação | corrida com `admin.py` em `HEAD`: 23 failed, 2 passed |
| lint | `ruff check` limpo |
| screenshots | de um servidor de **dev** com BD isolado, nunca de `:5000` |

## [MEDIUM] [DISCOVERED 2026-10-02] `/admin/flybrain` tem um erro de sintaxe no JS

`FLYBRAIN_TEMPLATE` carrega um script inline que o browser recusa com
`Invalid or unexpected token`. A página responde **200**, o HTML parece
completo, e nada no teste suite o apanha porque nenhum teste abre esta página
num browser.

Verificado como **pré-existente**, não introduzido pelo T058: a mesma mensagem
aparece em `:5000`, que corre o código de `HEAD` (`/admin/flybrain 200
nav=1200px err=['Invalid or unexpected token']`).

Mesma classe do que o T057 registou duas vezes: **devolve 200 e não funciona.**
A lição de T058 aplica-se — só um browser sabe; um `assert "gestaoSleep" in
body` passa e não prova nada.

Onde: `src/api/admin.py`, `FLYBRAIN_TEMPLATE` (a partir da linha 2186). O
selector `sleepStatusLine()` e `SLEEP_STEP_LABELS` vivem lá dentro, portanto
o script está inteiro a não correr, e não é um token solto.

---

## [HIGH] [DISCOVERED 2026-10-02] O pipeline AES não funciona em projectos

`generate-index.py:15`, `conflict-detection.py:13` e `narrative-analysis.py:18`
fazem os três `AES_ROOT = Path(__file__).resolve().parent.parent` — a pasta da
**skill**, não a do projecto. Sem override por env nem por argv. Correr estas
scripts num projecto analisa o repositório AES e reporta-o como se fosse o
projecto.

Os Makefile targets que as skills invocam (`make conflict-check`,
`make narrative-analysis`, `make index`) **não existem** em lado nenhum.

`aes/INDEX.md` diz *"Auto-generated by `make index`"* — gerado por um comando
inexistente, num formato (`## SD-… — Título`) que o gerador não lê: procura
`**SD-…**` em bold, e o ficheiro tem 5 headings e 0 bold.

**Workaround aplicado** em `docs/aes-infra-audit.md`: partir os scripts por
módulo e religar `AES_ROOT`/`SHADOW_DIR`/`INDEX_FILE`/`ACCESS_LOG`. A lógica
distribuída fica intacta; só os caminhos mudam.

**Correcção que falta, e é na distribuição AES:** `AES_ROOT` deveria aceitar
override (`AES_ROOT` env, ou `--root`). Enquanto não aceitar, qualquer skill
epistémica dá resultados sobre o AES, não sobre o projecto. Detalhe em
`docs/aes-infra-audit.md`.

## [HIGH] [DISCOVERED 2026-10-02] Um score sem dados é pior que ausência de score

`aes-narrative` reportou **3/8 MODERATE** neste projecto. **0 das 5 dimensões
têm dados válidos**:

* **Omission 100%** — falso positivo. O parser procura `\*\*SD-…\*\*`; o INDEX
  usa `## SD-… — Título`. Devolve 0 indexados, e 0 de 13 é 100%.
* **Pinning 0,0% "equilibrado"** — razão 0/0.
* **Access concentration Gini 0,000 "uniforme"** — `aes/shadow/access.log`
  **não existe**. Verde por vacuidade.
* **Synthesis coverage 100%** — 0 docs acedidos, 0/0.
* **Score clustering** — "No scores available", mas os 13 docs **têm** score.

**A regra que disto sai, e que devia ser invariante de todos os detectors:**
razão `0/0`, ficheiro ausente, ou parser que não reconhece o formato → o
resultado é `NÃO-VERIFICÁVEL`, **nunca** `0,000` nem `100%`. Uma tool que não
percebe o ficheiro está a mentir com precisão, e um relatório que ocupa o lugar
de uma decisão é pior do que um relatório inexistente.

O `tests/conftest.py` já descreve isto para os testes ("a green suite that
proved nothing because the thing under test was disabled"). Falta o mesmo
invariante do lado dos detectors.

## [MEDIUM] [DISCOVERED 2026-10-02] `aes/shadow/access.log` não existe

Não há registo de que shadow docs tenham sido consultadas. Consequência
directa: **nenhuma decisão futura pode ser reconstituída** a partir de memória
anterior. `aes-conflict` passou sem avisos na mesma — as verificações de órfãos,
causalidade e contradição não tinham entradas para scrutinizar.

Criar o ficheiro vazio seria pior: fingiria um histórico que não existe.

## [MEDIUM] [DISCOVERED 2026-10-02] `aes-debt` e `aes-epistemics` não correm

`aes-debt` precisa de `scripts/epistemic-debt.sh` e
`aes/metrics/epistemic-debt.log` — nenhum existe. `aes-epistemics` precisa de
`aes/graph/` e do solver Z3 (não instalado; `apt`, ou seja sudo).

**Não foram Metro.** Escrever o script de dívida seria inventar a definição da
métrica e depois reportar o número — a forma exacta de produzir uma
quantidade que parece evidência e não é. Criar `aes/graph/` com premissas
extraídas por um LLM do código é a circularidade que a própria epistemics
existe para evitar.

## [HIGH] [DISCOVERED 2026-10-02] O portão do grafo só cobre dois dos três escritores

Revisão T061 à mudança T060: **BLOCKER encontrado e corrigido**.
`materialize_memories` filtrava só por comprimento e nunca chamava o portão, e
é o escritor que produziu **179 dos 190 nós** de produção, chamado todas as
noites por `skill_dream.py:698`.

Reproduzido contra `641844d`: payload `["pt-BR", "Bom, parece que há um
mistério aqui...", "Leite"]` escrevia 3 nós e 3 arestas pelo
`materialize_memories`, com a fala e o marcador de idioma lá dentro. Corrigido.

**Pendentes que a revisão deixou, por ordem:**

1. **Nada regista o que o portão rejeitou.** Um conceito bom rejeitado é
   indistinguível de um que nunca foi extraído. `logger.info`? estatística no
   `/admin`? Decisão do dono.
2. **`upsert_node`/`upsert_edge` continuam sem portão.** `skill_dream.py:816`
   escreve por lá, e `_concept_from_reply` (`skill_dream.py:883`) é um segundo
   portão divergente. Mover o portão para `upsert_node` é o passo certo e é de
   maior âmbito do que o aprovado.
3. **`apply_reward` ressuscita o nó apagado.** Faz `ON CONFLICT DO NOTHING`, ou
   seja recria pela chave do tópico. Um 👍 sem texto traz `node:tag` de volta —
   e é `node:tag` que é o tópico corrente em produção. Depende do ticket de
   limpeza, e o AC desse ticket tem de incluir
   `UPDATE topic_state SET current_key=NULL`.
4. **A lista de idiomas é fechada e já tem um buraco.** `it`, `nl`, `portugues`
   passam. Ou deriva de uma fonte única, ou passa a ser por campo do payload.
   E `LANGUAGE_TAGS` não é do "tagger": não há tagger. O único prompt que dita
   uma tag (`skill_memory.py:43`) dita `Tag`, e `Tag` foi acrescentado à lista.
5. **Recall conhecido do portão, declarado num teste.** Uma fala sem reticências
   e sem opener+vírgula passa. Endurecer a regra volta a comer conceitos, e o
   custo de perder um conceito é maior. Decisão do dono se quiser o contrário.
6. **Sem kill switch.** Reverter hoje é editar código + `deploy.sh`.
   `settings_store.get_setting` é o mecanismo que já existe.
7. **`_LEADING_JUNK_RE` limpa para a decisão e guarda o lixo** — é o defeito
   B6 e a correcção é de lá.

**E uma correcção ao meu próprio processo:** a medição de raio de blast do T060
estava viciada. Medi falsos positivos sobre "os oito nós mais curtos que
sobrevivem" (`Tag`, `casa`, `gato`), e nenhum começa por um opener nem tem
reticências — a lista não continha nenhum membro da classe que a regra nova pode
rejeitar, portanto não podia falhar, portanto não certificava nada. Três personas
viram isso ao mesmo tempo. Uma verificação que não pode falhar não é uma
verificação.

## [HIGH] [DISCOVERED 2026-10-02] O motor wikipedia do SearXNG estava morto e parecia saudável

`searxng-settings.yml` tinha `wikipedia` como motor, `disabled: false`, desde
sempre. **Devolvia zero resultados a todas as consultas** e **não aparecia em
`unresponsive_engines`** — um motor morto que se apresenta como vivo.

Causa: `wikipedia.py:77` declara `display_type = ["infobox"]`. Um artigo
"standard" só é emitido como infobox, e o serializador JSON não coloca infboxes
em `results`. A aplicação pede `format=json` via `tools._searxng` e via um bloco
inteiro vazio — enquanto a interface web do SearXNG mostrava um painel e
fazia parecer que funcionava.

**Esta é a razão pela qual `tools.py` tinha uma segunda porta para a
Wikipédia.** O motor estava configurado e nunca funcionou, e a porta era a única
coisa que respondia. T063 removeu a porta; sem `display_type: [list, infobox]`
isso teria removido a Wikipédia da pesquisa de todo.

Corrigido e verificado em produção: `q=portugal` → `Portugal – Wikipédia`.

### A pista errada, registada porque errar é o método

O primeiro diagnóstico foi **User-Agent**. Do contentor, sem UA, a Wikipédia
devolve 403. Escrevi o bloco `outgoing:` por causa disso — e estava errado:
`searx/1.0.0` devolve 200 tal e qual. O 403 vinha do `Python-urllib` do meu
próprio script de sondagem, não do SearXNG. O bloco ficou, com o motivo
corrigido no comentário, mas a causa era o `display_type`.

### E o que estava a acontecer no log, ao abrir isto

Ao procurar a causa, o log do SearXNG mostrou o motor `wikipedia` a ser
consultado com **payloads de injecção de SQL** como se fossem títulos de
artigos:

```
https://pt.wikipedia.org/api/rest_v1/page/summary/SELECT%20%2A%20FROM%20(
  SELECT 'Mecanismo de Concentração de Capital' AS mecanismo ... 
  UNION SELECT ... FROM information_schema.tables ...)
```

Datas no log: **2026-09-28 e 2026-09-30**. Isto é o item 3 do T057, ainda por
corrigir: o ciclo de sonho manda consultas degeneradas para o SearXNG. Não é
um ataque externo — é o LLM local a gerar SQL a partir de conteúdo, e o
SearXNG a obedecer e a tentar ir buscar um artigo com esse nome.

**Risco real:** `information_schema.tables` é reconhecimento de base de dados.
Não funcionou porque a Wikipédia rejeitou com 400, e não porque houvesse uma
defesa. Se um dia um motor aceitasse a query, o pedido saía com Reconhecimento
de esquema. E o custo é o mesmo mesmo sem ataque: cada chamada é uma ida ao
SearXNG a perguntar por um artigo chamado `SELECT * FROM information_schema`.

**Correcção pendente (T057 §3):** o gate de promoteabilidade do T060 é a
ferramenta certa — `_research_gap` e `_concept_from_reply` devem rejeitar
labels que não são linguagem natural. E o gate **não** foi aplicado ao caminho
`reconcile.py:116`, que é por onde esta consulta saiu.

## [HIGH] [DISCOVERED 2026-10-02] A allowlist dos convidados nao existia; a quota era contornavel

**A regra parecia uma allowlist e nao restringia nada.** `ALLOWED_SKILL_KEYWORDS`
era uma lista de sub-cadeias do prompt que so decidia se o pedido gastava quota.
Verificado:

```
convidado, acesso isolado:
  PERMITE  'toca uma musica'
  PERMITE  'inicia o sonho'
  PERMITE  'acende aTv do quarto'
  PERMITE  'abre as persianas'
```

`music`, `dream` e os dispositivos: todosreachable. Nao havia allowlist nenhuma --
`skill_chacon`, `skill_tuya` e `skill_xiaomi` nunca foram postas numa lista.

**E a quota nao era uma quota.** `+`, `-`, `*` e `/` estavam na lista, e isso casa
com qualquer pedido que contenha o caractere:

```
'conta-me uma historia'   8 pedidos -> 8/8 passaram
'conta me uma historia'   8 pedidos -> 3/8 passaram
```

Um hifen tornava o limite inexistente. A lista original era, afinal, uma copia a
mao dos TRIGGERS do `skill_calculator` -- e por isso divergiu do que as skills
fazem.

**Corrido.** A decisao passa a ser tomada sobre **qual skill o pedido toca**,
resolvida antes de gastar seja o que for (`resolve_matching_skills`), e a regra e
"qualquer skill casada fora da allowlist recusa". Allowlist e nao blocklist, por
decisao do dono. A quota passou a contar **tudo** -- inclusive o que uma skill
autorizada responde -- porque e isso que fecha o buraco do hifen: `calculator`
casa com "conta-me uma historia" e devolve `None`, ou seja, quem responde e o LLM,
e uma isencao baseada em "casou" nao distingue "respondeu" de "recusou e o LLM
apanhou".

`tests/test_guest_skills.py`, 12 testes; 11 falham contra o codigo antigo.

**Duas arestas que ficam abertas, por decisao do dono:**

1. `matching=None` recusa. Um resolver nao ligado e uma falha de wiring, e
   falha de wiring nao pode ser o que abre a porta.
2. **"quanto e 2+2" e recusado.** Casa com TRES skills: `calculator`, `cloogy` e
   `tuya` -- as duas ultimas porque ambas declaram o gatilho `"quanto"`, que e
   substring de "quanto e". A regra e fail-closed, portanto recusa. O owner tem de
   escolher: estreitar os gatilhos, decidir pela skill que responderia (exige
   executar antes de autorizar), ou allowlistar e aceitar o que vem com ela.
   Nenhuma e uma decisao de leitura de codigo.

## [HIGH] [DISCOVERED 2026-10-02] `POST /api/devices/<name>/control` nao tinha gate — e eu reportei duas

**Corrigido, e o primeiro relatório estava errado.** Escrevi que `/comando`,
`/device_action` e `/api/devices/<name>/control` estavam todas sem gate. Verificado
depois, contra a app isolada e sem credencial nenhuma:

```
/comando                  -> 401   gated
/device_action            -> 401   gated
/api/command              -> 401   gated
/api/devices/luz/control  -> 404   {"error":"Device not found"}   <- NAO gated
```

**Uma rota, não três.** `/device_action` está em `_TOKEN_PATHS` e foi sempre
gated. Reportei-o como não-gated porque li os decoradores (`@app.route`) em vez
de a gate — que é um `before_request` a comparar `request.path` com um conjunto.

Causa real de a uma ter escapado: **`_TOKEN_PATHS` é comparação exacta, e um
path com um segmento variável (`<name>`) não se escreve num conjunto exacto.**
As outras três são paths fixos; esta não é, e por isso nunca entrou.

O 404 não era "não existe": é o handler a correr. "Device not found" é a resposta
dele para um nome que não conhece — com um nome real no config, teria mudado o
dispositivo.

Corrido com um conjunto de prefixos (`_TOKEN_PREFIXES`) e um teste novo,
`tests/test_house_gate.py`, parametrizado por **toda** a rota que toca a casa:
acrescentar uma rota de acção nova sem a gate tem de partir um teste.

**A lição, que é do registo e não do código:** reportei um achado de segurança a
partir de leitura de markup. Bastava correr quatro pedidos sem credencial, como
`tests/test_house_gate.py` faz, para saber exactamente qual era. Escrevi no
docstring da review T058 que um teste de markup não distingue "presente" de
"funciona", e reportei um bug de *presença* de gate por leitura de markup.

Nota: com D4 do T068 decidido pelo dono — o convidado **pode** ler RAG e memórias
— esta gate passa a ser a única separação entre um convidado e a casa. Deixou de
ser uma melhoria e passou a ser pré-requisito.


Nota relacionada: `routes.py:344` documenta que com `PHANTASMA_COMMAND_TOKEN`
por definir o gate devolvia `True` — "EITHER credential is enough, and NEITHER
is refused". Se essa frase ainda for verdade, o problema e maior e o teste
primeiro tem de ser esse.

---

## 2026-10-03 — gemma3:4b substitui llama3.1:8b, nos dois hosts

**Motivo.** O `llama3.1:8b` não escreve português europeu. Medido em produção,
três tentativas, nenhuma resultado:

| experiência | resultado |
|---|---|
| pergunta nua, só a persona | "Sua obra é um reflexo..." |
| com a pesquisa em checo/castelhano | "Seus contos, como 'O Corvo'..." |
| com tabela de substituições explícita | "Sua obra", "Seus poemas" (pior) |

A tabela de substituições piorou. Não é bug de prompt: é o modelo.

**O bake-off.** Seis perguntas pelo prompt real de produção
(`scripts/eval_models.py`), com e sem o ruído da pesquisa:

| modelo | score (web) | falhou | pt-BR | scaffolding | palavras |
|---|---|---|---|---|---|
| `gemma3:4b` | **100.0** | 0/6 | 1 | 0 | 36.5 |
| `qwen2.5:7b` | 36.0 | 3/6 | 1 | 0 | 56.7 |
| `llama3.1:8b` | 0.0 | 2/6 | 5 | 1 | 53.0 |
| `aya-expanse:8b` | 0.0 | 4/6 | 6 | 4 | 111.0 |

`aya-expanse:8b` foi o pior e era a hipótese antes de medir — multilingue com forte
cobertura europeia, escolhido por convicção. Um 4B ganhar a um 8B também não era
esperado.

**Visão verificada antes de apagar o `llava:7b`:** vermelho → "Vermelho", verde →
"Verde.". Nos dois hosts. Um modelo de visão que não funciona deixa o assistente a
ouvir e cego, e a remoção é que causaria isso.

**Só `gemma3:4b` nos dois hosts**, por decisão do dono. Os restantes foram
removidos depois de o serviço estar em cima e o gate novo passar.

**Onde o nome do modelo vivia — e porque `deploy.sh` ganhou uma verificação:**

| local | papel |
|---|---|
| `.env` | `OLLAMA_MODEL_PRIMARY`, `_FALLBACK`, `OLLAMA_VISION_MODEL` |
| `config.py` `LLMConfig` | `model`, `model_fallback` |
| `config.py` `Config` | `ollama_vision_model` |
| `assistant.py` | fallbacks literais |

O `.env` ganha em runtime. Os outros existem para o caso de o `.env` faltar ou o
nome estar errado — e nesse caso **não há erro**: o Ollama responde 404 por
pedido, o serviço arranca, e o `/api/health` diz healthy porque pergunta se o
host está de pé e não se o modelo que nomeou existe. É a mesma classe do
`AUDIO_AUTO_DETECT` morto, pelo mesmo motivo: um valor de host num sítio que
falha em aberto. `deploy.sh` passou a ler `/api/tags` nos três papéis.

**O `--force-host` foi usado de propósito.** `config.py` deixou de estar
congelado nesta tarefa: os defaults passaram a `gemma3:4b` porque o dono decided
que é o modelo medido, e um default que aponta para um modelo apagado é o modo de
falha acima. Registado aqui porque o gate exige.

**Verificado depois da remoção:** visão nos dois hosts, os dois hosts a responder,
`dependency_check.py` verde, `/api/health` 200, e as cinco perguntas de conversa
sem português brasileiro, sem scaffolding e sem citação.

---

## 2026-10-04 — `/admin/config` passou a ser a fonte dos modelos

Pergunta do dono: *"tens a certeza que está a usar a config em admin/config?"*
Não. A página mostrava, para as três chaves de modelo:

```
OLLAMA_MODEL_PRIMARY    llama3.1:8b
OLLAMA_MODEL_FALLBACK   qwen3:8b
OLLAMA_VISION_MODEL     llava:7b
```

Os três tinham sido removidos dos hosts. O `gemma3:4b` é que respondia.

Três fontes, uma verdadeira: `.env` lida, `config.db` **não lida**,
`app_settings` **não lida**. E não por falta de ligação — por nunca ter havido
ligação. Não existe boot overlay: nenhuma escrita em `os.environ`, nenhum
`putenv`, nenhum import do `admin` no runtime. O comentário no `CONFIG_CONTROLS`
afirmava que o overlay honra a tabela "para os tokens secrets ficarem no `.env`".
Esse overlay nunca foi construído.

Consequência real: guardar um valor, ver "guardado", e nada acontecer. Um valor
errado no `.env` falha alto assim que o host não o serve; **um valor numa página
que não faz nada é indistinguível de sucesso.**

**Precedência agora igual à dos guests**, onde a página é autoritativa e o código
diz:

```
store  >  .env  >  dataclass
```

A store porque é a escolha mais recente e explícita. O `.env` porque é a verdade
do host e sobrevive à base perdida. O dataclass como último recurso, com
`source == "default"` para a página poder dizer que não há valor guardado — um
default que ganha em silêncio é um valor de host a falhar em aberto.

**A câmara lia `config.OLLAMA_VISION_MODEL`**, congelado no import.
`skills/skill_tapo.py` descreveria um visitante com o modelo apagado, e a câmara
é o caminho que um convidado nunca toca — só que nada mais o revelaria.

**Antes de gravar, verifica-se se o modelo existe no host.** Com a página
autoritativa, gravar um nome inexistente passaria a ser uma queda total em vez de
um no-op: a diferença entre uma gralha e uma indisponibilidade.

**Gravação dupla**, e a página diz qual das duas funcionou — a store vale já na
próxima mensagem, o `.env` é o que o host exige. Um `.env` que deixe de acompanhar
a página é como as duas se separam outra vez, e isso só o dono resolve.

**Verificado em produção:** tabela `config` mostra `gemma3:4b`, o valor efectivo
resolve para `gemma3:4b`, gravar pela página muda o valor resolvido
(`env` → `settings`), e repor repõe. `MainPID 736861 → 1411965`.

---

## 2026-10-04 — Persona e temperatura na página de configuração

Duas coisas do dono:

1. *"o admin/config agora não tem a edição de persona e devia ter"*
2. *"deve ter também a gestão da temperatura do modelo com um slider"*

**Correcção ao que eu disse antes, e é minha.** Afirmei duas vezes que não
existia boot overlay. Existe: `config.py:269`, `_overlay_owner_settings`, chamado
em `config.py:528`. A página **não** era um espelho morto para os modelos —
escrevia na store, o overlay aplicava-a ao `os.environ` antes de o `Config` ser
construído, e o `config.py` lia-a. A minha busca por `putenv` e `os.environ[...]`
não encontrou nada porque procurei o **consumidor** (`assistant.py`) e não o
**produtor** (`_overlay_owner_settings`).

O que era verdade e continua a ser: a `config.db` mostrava `llava:7b`, um modelo
removido; e o `assistant.py` lia `config.OLLAMA_MODEL_*`, o que exigia reinício
para uma mudança pela página.

**A persona nunca faltou.** Havia uma secção "Persona e reacções" no fim do
`CONFIG_TEMPLATE`, com `save_persona`, `reset_persona` e o aviso de personalizada.
Procurei primeiro no template de `/admin/persona`, o que fez "vive noutro sítio"
parecer resposta, e a segunda busca por `name="persona"` encontrou o `textarea` da
outra página antes do que eu queria. Acabei por **duplicar** a secção, e o teste
que escrevi afirmava um bug que não existia — corrigido, e o teste passa a fixar
o que é útil (que há um editor completo e que as duas rotas gravam no mesmo sítio).

**A secção ficou mais honesta:** diz que aplica-se à próxima mensagem sem
reiniciar, ao contrário do resto da página, que precisa de arranque. A voz estava
entre valores pendentes de reinício sem nenhum sinal de que era a excepção — e é
o ajuste que mais se muda.

**Temperatura: um slider, não dois.** O de conversa (0 a 1, passo 0.05, default
0.6 medido) é do dono. O dos factos aparece mas é `readonly` e o loop de gravação
salta-o. A 0.6 um 8B enfeita factos em vez de os relatar: perguntado o que é o
Capuchinho Verde, com "a pastelaria vegan" no contexto, respondeu durante
páginas sobre um módulo de segurança residencial. Deixá-lo num slider seria
reintroduzir isso sem querer.

Verificado em produção: slider `0.6 → 0.25` pela página, conversa a `0.25`, factos
a `0.15`, e repor volta a `0.6`. `MainPID 1411965 → 1822882`.

---

## 2026-10-04 — O que `/opt/phantasma/.env` tem de ter

A `.env` **não está no git**, por desenho: é onde vivem os valores de host
(tokens, IPs, caminhos, calibragens) e versioná-la seria versionar segredos.
Consequência prática: **um clone novo não sabe que `gemma3:4b` é o modelo**, e
quem montar a máquina nova tem de saber o que preencher. Não deve depender de
memória. Registado aqui.

67 variáveis na `.env` actual. Não são todas igualmente obrigatórias.

### Bloqueia o arranque

| chave | porque |
|---|---|
| `OLLAMA_MODEL_PRIMARY` | modelo do primário. O `deploy.sh` falha se não estiver instalado no host |
| `OLLAMA_MODEL_FALLBACK` | idem para o secundário |
| `OLLAMA_VISION_MODEL` | câmara e interpretação de imagens. A sua ausência **não se nota logo**: o assistente continua a ouvir e a responder |
| `OLLAMA_HOST_PRIMARY` | `http://10.0.0.128:11434` |
| `OLLAMA_HOST_FALLBACK` | `http://localhost:11434` |
| `MEMORY_DB_PATH`, `BRAIN_DB_PATH` | ambos apontam para `/opt/phantasma/data/brain.db` — é uma base só, apesar dos dois nomes |
| `WHISPER_MODEL` | `medium`. Modelo diferente = transcrição pior, sem aviso |
| `WAKEWORD_MODELS` | `.onnx` da palavra de activação. Falta = o assistente nunca acorda |
| `TTS_MODEL_PATH` | voz. Falta = não fala |
| `ALSA_DEVICE_IN`, `ALSA_DEVICE_OUT` | dispositivos de áudio |
| `OLLAMA_TIMEOUT` | `600`. É um orçamento de **leitura**, não de ligação |

### Sintonia local — há default no código

`ALSA_VOLUME_PERCENT`, `MIC_SAMPLERATE`, `VAD_AGGRESSIVENESS`,
`VAD_FRAME_DURATION_MS`, `WAKEWORD_CONFIDENCE`, `WAKEWORD_PERSISTENCE`,
`WAKEWORD_COOLDOWN_SECONDS`, `DEBUG_MODE`, `QUIET_START`, `QUIET_END`,
`TTS_GHOST_EFFECTS`, `AUDIO_FEEDBACK_ENABLED`, `USE_SOX_EFFECTS`.

### Tokens de terceiros — vazios significam "feature desligada"

`GEMINI_API_KEY`, `CLOOGY_USERNAME`, `SHELLY_GAS_URL`, `TUYA_DEVICES_JSON`,
`MIIO_DEVICES_JSON`, `DISCORD_BOT_TOKEN`, `PHANTASMA_COMMAND_TOKEN`.

### A armadilha que já mordeu

`AUDIO_AUTO_DETECT` está na `.env` **comentada**, e é uma armadilha viva:

    # AUDIO_AUTO_DETECT was dead: config.py reads AUDIO_DEVICE_AUTO_DETECT.
    # AUDIO_AUTO_DETECT=false

O nome está errado, a linha nunca fez nada, e editá-la não mudou o
comportamento — parece funcionar e não muda. `AUDIO_DEVICE_AUTO_DETECT` é a que
o código lê. A linha morta fica comentada **de propósito**, como aviso para quem
achar que o problema é o valor e não é o nome.

Antes de mudar qualquer definição de áudio, confirmar que o nome na `.env`
**coincide** com o nome em `config.py`. Uma divergência falha para o default e
parece que a definição não funciona.

### O que verifica esta lista

`scripts/deploy.sh` pergunta a `/api/tags` de cada host e falha se o modelo que
a `.env` pede não estiver instalado, nos três papéis (primário, secundário e
visão). É a diferença entre o `.env` estar errado e isso ser descoberto numa
conversa. O que **não** verifica é se os caminhos de áudio e aos `.onnx`
existem — continuam a ser responsabilidade de quem monta a máquina.

---

## 2026-10-04 — `qwen3:8b` volta, e a casa passa a ver com um modelo e a falar com outro

Esta entrada **contradiz** a de 2026-10-03 e explica porquê. A de 3 de Outubro
ficou no arquivo como registo do que se pensava na altura; não a apagar.

### O bake-off de 3 de.Outubro mediu a pergunta errada

Classificou `gemma3:4b` como 100.0 e `qwen2.5:7b` como 36.0 em seis prompts
genéricos. Nenhum deles era uma **opinião sobre uma leitura viva**. A casa
pergunta "o que achas de como está o tempo?", e aí o que interessa não é
desembaraço — é se a pessoa consegue escrever como o dono escreve.

### A medição que mudou a decisão

Mesmo caminho real (`_respond_with_llm_body` com `skill_data`), mesma leitura
(`entre 7 e 15 graus`, ar boa, UV 2.85), contra a resposta de referência do dono
de 3 de Outubro, que tem ~90 palavras, é português europeu e **cita as
cifras**:

| | palavras | tempo | registo |
|---|---|---|---|
| `qwen3:8b` | **103** | 49.4s | o registo pedido |
| `gemma3:4b` | 57 | 13.3s | mais sóbrio |

O gemma chega lá com mais temperatura? **Não.** E o motivo é o que vale a pena
registar — a temperatura não compra o registo poético, compra-o **a custo dos
dados**:

| temp | 7 e 15 e UV | nota |
|---|---|---|
| 0.6 | preservados | melhor ponto da curva |
| 0.75 | preservados | mesma imagens, mais ruído |
| 0.9 | **"os setenta e quinze graus"** | a leitura dizia 7 a 15 |
| 1.0 | **"quinze castanhos"** | sem sentido |
| 1.15 | perdidos | |

Aos 0.9 a casa responde que está a trinta e cinco graus, com fluência e em
português europeu. É o pior defeito possível numa casa que fala com sensores: não
se nota.

**Decisão do dono:** `qwen3:8b` responde; `gemma3:4b` vê. `qwen3:8b` não tem
pesos de visão, portanto a divisão não é uma preferência, é uma capacidade.

### O que o qwen faz de pior, medido e não suposto

Está em `config.py` ao lado do default e nos testes, para não se perder:

1. **Português brasileiro.** Reproduzido duas vezes, em execução real: perguntado
   sobre Poe, escreveu *"Sua obra não desenha apenas histórias"* e *"Em suas
   páginas"*. A persona exige português europeu.
2. **Parafraseia a leitura.** Dada a leitura, respondeu *"o tempo hesita entre
   frio e calor, sem decidir"* — sem uma única cifra.
3. **Corrige factos.** "18 km/h" saiu "dezesseis quilômetros". Nenhuma regra de
   prompt impede isto.
4. **Degenera.** "obrigado" entrou uma vez num laço de repetição de 271 palavras
   (*"E... E... E..."*); outra respondeu que a gratidão não era necessária. Nenhum
   dos dois se reproduziu no caminho da leitura.

### A regra dos números, e o que ela não resolve

Acrescentada ao prompt: se a leitura trouxer uma temperatura, um índice, uma
potência ou uma contagem, **cita esse valor**, e não o substitui por "frio",
"baixo" ou "alto".

| leitura | sem regra | com regra |
|---|---|---|
| tempo, 7/15/2.85 | **0/3** | **3/3** |
| consumo, 8.7/3.42/9.1 | — | **3/3** |
| ar, 12 e 6.1 | — | **2/2** |
| total | — | **13/17** |

Dos 4 "perdidos": dois são **seleção** (perguntou-se a temperatura, ele cita a
temperatura e não a humidade), um é o detector que não reconhecia "três euros e
quarenta e dois cêntimos" como 3.42, e **um é o modelo a mentir** (18 → 16).
Lido à mão, **16/17**. A regra resolve a parafrase; não resolve a amostragem.

### O detector errou duas vezes antes de acertar

Dois detectores consecutivos deram **14%** e **57%** para o mesmo tipo de
resposta. Ambos estavam errados: o modelo escreve "vinte e um ponto quatro" e
"6,1" na mesma frase, e os detectores só procuravam algarismos. Um instrumento
que accuse o modelo de ser infiel quando o instrumento é infiel é pior do que
nenhum. O detector está agora em `tests/fidelity_probe.py` com 23 testes que
fixam os casos que o fazem falhar — incluindo os que **não** são perda.

### Latência

Mediana de 41.8s, máximo de 51.2s por resposta de opinião. É o preço do registo,
e é o dobro do `gemma3:4b`. Fica registado porque numa casa que se fala por
vídeo este número aparece como "a casa está a pensar".

### O que muda onde

| | antes | agora |
|---|---|---|
| `OLLAMA_MODEL_PRIMARY` / `_FALLBACK` | `gemma3:4b` | `qwen3:8b` |
| `OLLAMA_VISION_MODEL` | `gemma3:4b` | `gemma3:4b` (inalterado, e agora **por motivo**) |
| defaults em `config.py` | `gemma3:4b` nos três | `qwen3:8b` texto, `gemma3:4b` visão |

A `.env` de prod foi mudada à mão e o `.env` de dev deixou de estar desatualizado,
o que obrigou a testes que afirmavam `llama3.1:8b` a lerem o valor certo.

### Duas coisas que só apareceram em produção

**O SearxNG recebia a pergunta inteira.** Na primeira execução real do caminho,
`"o que achas de como está o tempo em Lisboa?"` foi pesquisado como um todo e
devolveu uma thread espanhola sobre a expressão *"tal y como está"* e a entrada
do dicionário Infopédia para a palavra *"achas"*. O motor procurou o
enquadramento porque o enquadramento estava na consulta. Agora pesquisa-se o
assunto: `"como está o tempo em Lisboa?"`, e o contexto devolvido passa a ser
sobre Lisboa.

Isto não era visível nos testes, e areasonão é instructive: **falsificar a
correcção deixou o ficheiro inteiro a verde.** Todos os testes chamavam
`_search_subject` directamente, portanto passavam com a correccção revertida no
local de uso. Um teste de helper não é um teste de wiring. O teste que apanha a
reversão chama o caminho real e verifica o que o motor recebeu.

**A leitura da meteorologia está errada, não a resposta.** O modelo respondeu
*"o índice ultravioleta está a 3,45"* e a skill devolve literalmente
*"o UV está moderado (3.45)"*. Conferi a leitura antes de culpar o modelo, como
se faz com um sensor: o número veio errado da fonte. Uma resposta que repete o
número que recebeu está correcta — mesmo quando o número é falso. **Isto é um
defeito a corrigir na skill da meteorologia, e não no LLM.**

---

## 2026-10-04 — A casa ficou surda ao seu próprio nome

### A medição

Serviço parado, microfone no ganho que o serviço configura, 15 s de ruído da sala
pelas mesmas janelas de 80 ms que o detector pontua:

```
rms dBFS    mediana -38.2    p90 -35.8    max -34.5
piso de ruído assenta em -40.5
```

Com `quiet_db=-60`, `loud_db=-35`, `max_bump=0.20` esse piso cobra **+0.156** e a
barra vai para **0.856**. Uma fala genuína de "olá fantasma" mede **0.7677**.

Não era um modelo fraco nem um limiar demasiado picky. A barra estava
*acima* de tudo o que o modelo produz com fala real: a casa não conseguia
ouvir-se.

### Duas causas, uma delas de diagnóstico

**A calibração nunca foi medida nesta casa.** `-60` pressupõe uma sala 20 dB mais
silenciosa que esta. E era inalcançável: `noise_quiet_db`, `noise_loud_db`,
`noise_max_bump` e `noise_adaptive` eram defaults de dataclass **sem override
por ambiente** — a mesma classe de bug do `AUDIO_AUTO_DETECT`, de batina de
áudio. Agora há `NOISE_QUIET_DB`, `NOISE_LOUD_DB`, `NOISE_MAX_BUMP` e
`NOISE_ADAPTIVE`, com os valores da casa no `.env` de prod. Um `quiet_db` acima
de `loud_db` é reportado em vez de aceite: a penalização deixa de ter sentido e
a falha é silêncio, sem nada no log que o explique.

**O log mentia sobre si próprio.** A linha de scores imprimia o limiar *base* e
o comentário afirmava que os dois não podiam divergir. Podem, até `max_bump`. O
journal dizia `ola_fantasma=0.7677` — registado por ser "interessante" por estar
perto de 0.70 — quando a barra que o recusava era 0.856. O log dizia que a
palavra estava perto; não estava perto de nada. Passa a ir por
`effective_threshold()` e a imprimir a barra em vigor e o piso.

**Calibração final:** `quiet=-42`, `loud=-22`. Sala normal → barra ≈ 0.715, que
0.7677 limpa. Sala realmente barulhenta (≥ -22 dBFS) → volta ao bump inteiro,
0.90, que é o que mantém fora a falsa positiva das 03:41 (0.80 numa casa vazia).

### Correcção ao registo anterior: o UV não vinha errado

Este Roadmap afirma, mais acima, que *"o número veio errado da fonte"*. Hoje
perguntei à fonte. Para Lisboa, 2026-10-04:

```
current=uv_index   15:00 -> 2.25
daily=uv_index_max  hoje  -> 4.35
hourly:  08:00 0.1  09:00 0.55  10:00 1.6  11:00 2.85  12:00 3.45
         13:00 2.6  14:00 4.35  15:00 3.45  16:00 2.25  17:00 0.95  19:00 0.0
```

**3.45 é um valor real da Open-Meteo.** Aparece às 12:00 e às 15:00. Não havia
bug de parsing e a resposta do modelo estava certa — a skill cacheia a cada 30
minutos (`POLL_INTERVAL = 1800`) enquanto a fonte serve `uv_index` com
`interval: 3600`, e o valor move-se quatro pontos no mesmo dia.

O defeito era a frase: *"o UV **está** moderado (3.45)"*, no presente, sem hora.
O número era verdadeiro e a afirmação sobre ele é que não. Passa a dizer
`medido às 15h`, e quando a hora é desconhecida admite a lacuna em vez de
afirmar o presente.

A lição é a mesma da acima, noutra escala: **conferir a leitura antes de culpar
o modelo é certo; dar por conferido o que não foi conferido não é.** Da primeira
vez a verificação ficou por fazer e a conclusão errada foi para o registo.

### Excepção ao `--force-host`

`deploy.sh` falhou com `config.py diverges`. É a barreira a funcionar: prod ainda
tinha o `config.py` antigo. Dev estava certo — é uma alteração de código, não um
valor de host a vazar — por isso `--force-host`, e a calibração ficou também no
`.env` de prod, que é onde pertence.

---

## 2026-10-04 — A cache que nunca encheu

O dono perguntou *"qual o teu limite para a estupidez humana?"* uma vez, voltou a
perguntar pelo Discord, e a casa gastou 42-65 s de `qwen3:8b` a gerar outra vez
uma resposta que já tinha.

Três defeitos independentes, e nenhum deles era o que a queixa sugeria:

**A escrita não existia.** `save_cached_response` estava definida e não era
chamada em lado nenhum — nem em dev, nem em prod. A tabela `cache` tinha 0
linhas. O docstring do `assistant.py` prometia `Cache -> RAG + SearXNG -> Ollama`
e a *leitura* estava lá; faltava a escrita. Uma cache que nunca enche nunca
acerta, e o sintoma — «devia ter pegado na cache» — parece um problema de chave
quando é um problema de escrita.

**A chave era o texto cru.** `WHERE prompt = ?` exacto não juntava a mesma
pergunta vinda por voz com a vinda pelo Discord se divergisse em whitespace ou
pontuação. Agora a chave é o texto normalizado (caixa, espaços, pontuação final)
— e nada mais agressivo, porque um acerto errado é pior que uma resposta lenta: a
casa repetiria com confiança uma resposta a uma pergunta que ninguém fez.

**A leitura fazia uma escrita.** A migração do `kind` corre no caminho de
leitura, e foi `cursor.connection.commit()` explícito que a tornou fiável. Sem
isso, uma transacção aberta e fechada sem commit deixa a migração ao rollback, e
a coluna falta em cada arranque com ar de ter funcionado.

Uma correcção minha que quase publico como verdade: cheguei a reportar que a base
de prod era *readonly* e que por isso a cache não podia escrever. Falso — o erro
era meu, do `seyon`, sobre um ficheiro do `phantasma`. Verificado como o serviço,
a migração aplica e a escrita funciona. Quase registei uma causa inventada porque
a mensagem de erro coincidia com a que eu esperava.

### Duas durações de vida, porque «sempre» não basta

O dono pediu cache sempre, nos dois ramos. Feito — com uma distinção que o
projecto exige e que ele não pediu, mas cujo custo de ignorar já se conhece.

| ramo | kind | TTL | porquê |
|---|---|---|---|
| conversa (o modelo respondeu sozinho) | `conversation` | 24 h | uma resposta sobre uma ideia não envelhece |
| opinião sobre uma leitura | `live` | 15 min | uma opinião em cache 24 h **cita** a leitura de 24 h atrás |
| lookup directo de skill de leitura | `live` | 15 min | idem |
| acção (relé, gás, música, câmara) | — | — | **nunca entra na cache** |

A acção é o caso onde «caching sempre» é um disparate. `skill_chacon` responde a
«acende a luz do balcão»; responder a isso de uma cache é afirmar que a luz está
acesa sem nunca tocar no relé. Não é uma resposta errada, é uma mentira sobre um
facto físico. Só `_READ_ONLY_SKILLS` (weather, calculator, system_stats) escreve,
e a leitura antecipada só aceita linhas `live`.

Isto é uma excepção deliberada ao pedido do dono, e por isso fica escrita aqui.

### Um teste que falhou sozinho

`test_respond_to_text_llm_fallback` passou a falhar com o `return` de cache
colocado acima do passo do FlyBrain. O brain via só a primeira vez que algo era
perguntado — e há um comentário em `_respond_with_llm_body` a dizer exactamente
isso. A leitura da cache do modelo desceu para dentro do body, depois do `step`.
Nenhum teste precisou ser afrouxado; o passo tinha de voltar a acontecer.

---

## 2026-10-04 — O exaustor que o dono tinha e a casa não ouvia

O dono disse «liga o exautor». A resposta foi «não sei como ligar o exaustório».
O log tem a história inteira em três linhas:

```
STT transcribed: 'Liga o exaustório....'
A pesquisar na web: 'Liga o exaustório.'
IA: Não sei como ligar um exaustório...
```

`Exaustor do WC` e `Exaustor da Sala` estavam configurados durante todo o tempo.

## Duas causas, e a segunda é a que interessa

**O prompt existia e não era lido.** `WHISPER_INITIAL_PROMPT` está no `.env` de
prod desde antes deste código existir, e continha já a frase certa —

```
Comandos frequentes: ... Liga o exaustor. Desliga o exaustor. ...
```

— três linhas acima da falha. `src/pipeline/stt.py` nunca passou o argumento ao
`transcribe`. Uma definição escrita e não lida é indistinguível de não a ter.
Passa a ser passado, e é isto que o dono pediu: o modelo deixa de adivinhar a
palavra quando lhe dizem a palavra.

**Um prompt é um viés, não uma promessa.** `initial_prompt` inclina o decoder;
não o restringe. Por isso há uma segunda passagem, determinística: cada palavra
que o dono pode ser mal ouvido dizer é reescrita para o substantivo canónico, e
só para substantivos de dispositivos que esta casa tem. Reescrever um nome que
não existe seria inventar vocabulário — e inventar vocabulário é como uma casa
acaba a concordar com convicção sobre um aparelho que não existe.

O acento sozinho chegava: dobrado, `exaustorio` **contém** `exaustor` como
prefixo. A palavra que o dono disse e a palavra que o código tem são a mesma
palavra, escritas de duas maneiras.

## Quatro normalizações, agora uma

`skill_chacon` e `skill_tasmota` dobravam acentos (NFD→ASCII). `skill_tuya` não
dobrava nada, e o `loader` dobrava os gatilhos mas não as frases dentro de
`handle`. Passou a existir `text_norm.py`, com o vocabulário de dispositivos e
`devices_in()` — o mapeamento vai de variante para dispositivo, porque
`ventoinha` não contém `exaustor` e nenhum dobramento de acentos a alcança.

`skill_tuya` dobra o prompt uma vez, à entrada de `handle`, e compara tudo
contra o texto dobrado. Sem isso: dois dispositivos com acentos nos apelidos
(`Armário`, `lâmpada`) eram inalcançáveis por quem os escreve bem.

## Duas coisas que eu fiz mal, e as duas mudaram o resultado

**Fui ao sítio errado.** O dono pediu o modelo de voz-para-texto e eu comecei por
consertar o `skill_tuya`. O que corrigi era um bug verdadeiro e continua a
valer como defesa, mas a correcção que pediu é a do STT, e foi a segunda.

**Escrevi o substituto errado.** A primeira versão da passagem determinística
reescrevia o substantivo para o apelido completo: «liga o exaustor do wc» saía
«liga o Exaustor do WC do wc», e um pedido a todos os exaustores tornava-se um
pedido a um só. Só se resolve o substantivo; qual aparelho responde é trabalho
da skill.

Também há um teste que testa uma coisa que não é a que interessa: afirmava que
cada variante *contém* o substantivo. Não contém — `ventoinha` não contém
`exaustor` — e nunca contém. Passou a afirmar a propriedade que importa, que é
que o dono chega ao dispositivo.

## A terceira linha do log não era um defeito

Escrevi aqui que a casa pesquisou «Liga o exaustório» na web e que isso ficava
por corrigir. **Estava errado, e o dono corrigiu-me**: quando nenhuma skill
apanha a frase, cair no modelo é o desenho. O modelo procura na web antes de
responder, como responde qualquer coisa. Não há nada a corrigir.

Vale a pena registar porque é o modo de este erro se produzir pela segunda vez:
o comportamento de reserva **funcionou**, e eu li-o como a falha. A falha estava
uma camada acima — a skill devia ter apanhado «liga o exaustório» e não apanhou,
por causa do acento. Um teste que passa porque o modelo compensou uma skill que
devia ter entrado é a forma mais cara de não ver o que está partido.

Observação, não recomendação: uma frase que é comando mas não é reconhecida paga
a pesquisa e os 42-65 s do modelo para uma resposta que não era a pretendida.
Se algum dia isso incomodar, o sítio é a reconnaissance — não o de reserva, que
está certo.

---

## 2026-10-04 — Risco aceite, não resolvido

O `qwen3:8b` responde a uma pergunta filosófica com um ensaio sobre capitalismo
tardio, mantém os deslizes para português do Brasil («sua», «está») e leva
42-65 s a responder. O dono já foi informado e **aceitou este estado**: a
qualidade da resposta não é um defeito a corrigir, é uma escolha do modelo que
fez com o que sabia.

Fica registado como aceito, e não como resolvido, para que ninguém daqui a seis
meses o leia como uma decisão tomada sem o proprietor saber. Medido na casa, via
`/comando`: 116,9 s na primeira resposta e 0,05 s na segunda, com a mesma cache.

---

## 2026-10-05 — Zigbee local: o plano tinha três erros, e eu recomendei o pior

O dono plugou um Sonoff Zigbee 3.0 USB Dongle Plus para aceder aos dispositivos
Zigbee que estavam pendentes no Cloogy. `docs/ZIGBEE_INTEGRATION.md` já existia
desde antes e descrevia como hacerlo.

**Recomendei "Z2M REST API, sem Mosquitto"** como a opção mais simples: menos um
container, zero dependências Python novas, `httpx` já declarado. Foi a minha
recomendação preferida das três que pus à escolha.

**Não existe.** Em Zigbee2MQTT 2.x, `/api` é um WebSocket e o resto é a SPA do
frontend — `GET /api`, `/api/bridge/info` e `/api/bridge/devices` devolvem a
página de erro do frontend com HTTP 404. E o Mosquitto não é opcional: o Z2M
sai com `MQTT failed to connect` **antes de abrir a porta série**. A opção que
chamei de mais simples era a única que não existia, e a opção que rejeitei como
pesada era a correcta.

O plano antigo também estava errado em `adapter: ezsp` (é `zstack`; `znp` é
recusado, e a auto-detecção falha com `No valid USB adapter found`) e em
`onboarding: false` no ficheiro, que não evita o servidor de onboarding — só o
`POST /submit` o faz, e é por isso que existe `scripts/setup_zigbee.sh`.

### O que fica feito

- Coordinator no ar: `ZStack3x0 revision 20210708`, sobrevive a reinício.
- `mosquitto` + `zigbee2mqtt` em `docker-compose.yml`, ambos ligadas só a
  `127.0.0.1`. O plano antigo publicava `1883` em `0.0.0.0` com
  `allow_anonymous` — broker sem autenticação em toda a rede, com poder de
  ligar o forno.
- `paho-mqtt` declarado em `pyproject.toml` (a cicatriz do `faster_whisper`:
  uma dependência importada e não declarada falha no gate do `deploy.sh`).
- `skills/skill_zigbee.py`, `PRIORITY=70`, class-based — porque
  `LegacySkillAdapter` **ignora** `PRIORITY` ao nível do módulo, medido.
- 21 testes, `make test` 1693 passed, `make lint` limpo.

### O que está por fazer, e é do dono

**Emparelhar.** Um dispositivo Zigbee pertence a um coordinator só, e os dois
continuam no hub do Cloogy. Desemparelhar é físico (botão ~10 s) e não é
reversível na prática. `scripts/setup_zigbee.sh --permit-join on`, emparelhar,
`--permit-join off`.

**Risco aceite, registado:** a skill pode **ligar o forno por voz**. A
`skill_cloogy` recusava deliberadamente actuar sobre o atuador; deixar de recusar
tira uma interlock que era da cloud, não nossa. Com STT imperfeito e um comando
não supervisado, é risco de incêndio. O dono foi avisado e escolheu
ON/OFF. Fica escrito para que ninguém daqui a seis meses leia isto como uma
decisão tomada sem o proprietor saber.

**O clamp é um caso aberto.** "Consumo Total"
(`00:12:4B:00:02:04:EB:88`) está `IsCommunicating: false` desde o re-pair de
Nov-2025 e devolve 0.0 W. Entra na configuração à mesma, porque o owner quer
emparelhá-lo — mas emparelhar um device que esteve 10 meses calado pode não dar
em nada, e só se descobre depois de o ter desligado do Cloogy.

### Regra que sai daqui

Um plano de integração escrito contra a documentação de **outra versão** do
software instalado não é evidência. O `enum` do schema e os logs de arranque do
próprio container diziam mais do que a página de docs, e as três Premissas do
plano estavam todas erradas. A recomendação que escrevi para o dono foi
refutada pela máquina no mesmo dia em que a fiz — e a máquina tinha razão.

---

## 2026-10-05 (2.ª parte) — A janela de emparelhamento media o que eu lhe pedia, não o que a doc dizia

Continuação do trabalho acima, na segunda sessão. O que havia para fazer era
simples: juntar o forno. Não foi.

**A unidade do `permit_join` é SEGUNDOS.** A documentação do Zigbee2MQTT diz
"minutes". Em `zigbee-herdsman/controller.js:283` está
`assert(time <= 254, "...more than 254 seconds.")` e logo a seguir
`const timeMs = time * 1000`. O script herdou "minutes" da doc e mandou `25` —
uma janela de **25 segundos**. O Z2M respondeu `{"status":"ok"}` e o script
imprimiu "JOIN WINDOW OPEN for 25 minutes". Sem sinal de erro em lado nenhum.

O diagnóstico visível era "o dispositivo não se junta", que aponta para
hardware, alcance e factory reset — e a causa era uma janela um sexto do
pedido. O `--permit-join on` era precisamente o comando que alguém usaria para
tentar de novo, e voltava a dar `ok`.

O teto é 254 s (4 min 14 s), porque é um uint8. O script converte de minutos e
**recusa** o que não cabe, com `exit 2` e explicação, em vez de deixar o
container morrer dentro de um assert.

### Três bugs meus, todos do mesmo tipo

O padrão desta sessão é que **a verificação respondia ao que eu perguntava** em
vez de ao que era verdade:

| Bug | Medido |
|---|---|
| `set -o pipefail` + `grep -q` | `exit 0` sem, **`exit 255`** com. Coordinator em pé há horas lido como "não arrancou" |
| `case *"|None")` nunca fazia `break` | `False\|None` é uma resposta legítima; o caminho de fechar nunca casava e loopava até ao timeout |
| `--check` lia `devices` | Em 2.x os devices vivem em `config.devices`. Disse `devices joined: 0` com um device emparelhado a reportar |

O terceiro é o que mais custou: **`bridge/health` tem `devices` e
`bridge/info` também, mas com sentidos diferentes** — e o que eu lia no `info`
não existia. Um relatório que diz "0 emparelhados" quando há um device a
reportar é pior do que não dizer nada, porque parece uma medição.

### O clamp juntou, e não mede

`0x00124b000204eb88` — `Clamp CLP310 HA` / `VirtualPowerSolutions` — juntou-se
à primeira, interviewado, 36 mensagens. E recusa `power` e `voltage` com
`UNSUPPORTED_ATTRIBUTE` no endpoint 8. Responde a `battery` (62%) e
`linkquality` (129).

**Emparelhar com sucesso e obter a leitura que motivou a acção são duas
propriedades diferentes, e só a primeira aparece no log.** O Z2M ainda promete
`power_8` na definição gerada automaticamente — uma propriedade que o device
recusa quando pedida.

  Isto expôs dois defeitos meus na skill, ambos do mesmo feitio — respondiam ao
que eu perguntava, não ao que era verdade:
- lia só `power`, e o Z2M publica medição **por endpoint** (`power_8`);
- mandava `/get` sem payload, que o Z2M tratava como falha total porque um
  atributo recusado invalida o pedido inteiro. `/get {"battery":"",
  "linkquality":""}` responde.

Resultado depois de corrigir: *"O consumo comunica (62% de bateria, sinal 126),
mas não devolveu potência nem estado."* Um clamp que mede nada tem de dizer que
não mede. **Não devolve 0 W.**

E o dashboard passou a dizer `state: sensor` para o clamp, em vez de `off`. Não
há relé: traduzir um sensor para `off` porque não mandou `state` é a mesma
mudança de grandeza que o `skill_cloogy` cometia ao ler um atuador como wattagem
— fabricar um valor a partir de uma ausência.

### Em aberto

**O forno continua por emparelhar** (`00:12:4B:00:02:37:71:D1`). E há aqui uma
confusão que vale registar: **power cycle não é factory reset**. Desligar e
voltar a ligar o plug faz o reboot no *mesmo* Zigbee network em que já está
emparelhado — o hub do Cloogy. Para o coordinator novo o ver, tem de esquecer a
rede antiga (press-and-hold ~10 s até o LED piscar) e só depois power-cycle.

**Consumo via Zigbee local não está disponível** com este clamp. Quem continua a
ler é o `skill_cloogy`, por cloud, com as leituras que já vinham a 0.0 W. Tarefa
aberta, e não se disfarça: a skill não anuncia potência que o device não mandou.

---

## 2026-10-05 (3.ª parte) — O forno não aparece, e seis janelas não explicam porquê

Continuação. O clamp juntou (e tem nome: `Consumo Energia`). O forno — plug
`PLG300`, IEEE `00:12:4B:00:02:37:71:D1` — **nunca** fez announce em nenhuma
janela, nem no canal 11 nem no 15.

### O que está provado

| | |
|---|---|
| Dongle, coordinator, porta série | **funcionam** — o clamp emparelhou três vezes com a mesma configuração |
| Só um container tem o device | verificado nos 9 containers; só o `/zigbee2mqtt` tem `/dev/serial/by-id/...` |
| Plug saiu da rede do Cloogy | `DataCollectionStatus` 2 → 0 no device 58521 |
| Plug procura rede nova | **desconhecido** — nunca houve um único `device_announce` |
| Canal | era 11, mudou para 15 (o que o Z2M desaconselha). **Não era o canal** |

### O que o `PLG300` é, e por que importa

Todos os resultados para "PLG300" são o **Appleton PLG-300**, um tampão de
condute de ferro fundido à prova de explosão — não é um smart plug. O `PLG300` é
o SKU da Cloogy para o plug que eles vendem: **marca branca, sem manual
público, sem documentação de LED, sem procedimento de reset publicado.**

Daí uma conclusão que só apareceu depois de seis tentativas: **este plug pode não
ter forma de procurar uma rede nova.** Todos os smart plugs documentados exigem
um botão — "5 toques", "10 s", "3 s" — e o reset por corte de alimentação que
fizemos é o fallback dos que não têm botão nenhum. Se o firmware deste só procura
rede num gatilho físico que não existe, nenhuma power cycle o vai trazer.

### O caminho que sobrou

A API do Cloogy tem o reset de origem:

```
DELETE /device/58521 → 400 "Only uninstalled devices can be deleted"
```

O endpoint existe e exige o device **desinstalado** primeiro. Desinstalar pela
app Cloogy (ou por esta API, se houver o passo anterior) é o reset de origem de
um plug sem botão, porque o comando vai pela cloud até ao hub — que tem de estar
ligado.

**Isto inverte o que assumi desde o início.** Tratei o Cloogy como o problema a
migrar *de*. Se o plug não tem outro gatilho, o Cloogy é o que **manda** no
reset, e desligar o hub tira justamente o caminho que falta. Foi por isso que
perguntei logo se o hub estava desligado.

### Estado final desta parte

- Coordinator: `ZStack3x0 rev 20210708`, canal 15, `pan_id 21256`.
- `Consumo Energia` (`0x00124b000204eb88`) emparelhado. Responde `battery` e
  `linkquality`; **`power` e `voltage` recusados** com `UNSUPPORTED_ATTRIBUTE`.
  Consumo via Zigbee local continua indisponível — quem lê é o `skill_cloogy`,
  por cloud, com leituras que já vinham a 0.0 W.
- Forno: **pendente**. Sem announce em 6 janelas, 2 canais, proximidade
  confirmada e reset por corte de alimentação tentado.

### Regra que sai daqui

Seis tentativas com o mesmo resultado não são seis tentativas — são uma, e a
sexta custou o mesmo que a primeira. O momento para parar a repetir não é o
esforço, é a **ausência de um mecanismo novo**: quando o que se varia não muda o
que se observa, a variation deixou de ser o instrumento. Passar a varyar a
hipótese (canal) foi correcto; voltar a variar o gesto (power cycle) não era.

---

## 2026-12-13 — A casa falou sozinha para uma frase que ninguém disse

Duas vezes no mesmo dia, o dono ouviu a casa a responder a nada: 08:05 e 17:39.
Em ambas, a palavra de acordar disparou com 0.84 e 0.81 numa sala vazia,
recolheu **1.0 s** de silêncio, e o Whisper inventou a mesma frase —

```
STT transcribed: 'Não confundir....' (no_speech_prob=0.79 / 0.78)
User said: Não confundir.
A pesquisar na web: 'Não confundir.'
IA: ...
```

O guarda de actuadores não a apanhou porque a frase não pede para ligar nada:
não é um comando, é uma alucinação. E o guarda só olha para comandos de
actuadores, por desenho. O resultado foi pior do que um rádio ligado: a casa
pesquisou na web, chamou o modelo e falou durante segundos. **Hoje não houve
nenhuma actuação Tuya** — o dano foi fala, não relé.

### O sinal que separa, e o que não separa

Os scores da palavra de acordar **não** separam estes casos dos verdadeiros:
nesta mesma journal, comandos reais dispararam a 0.76-0.83 e os falsos a
0.70-0.84. Subir o limiar tornaria a palavra de acordar pouco fiável — o
problema trocava de lado. O que separa é o `no_speech_prob` que o próprio
Whisper devolve: as frases inventadas deram 0.78-0.79 (e 0.85 num caso
anterior), os comandos reais deram **0.00**.

Por isso o guarda novo é geral, não de actuadores: se `no_speech_prob >= 0.70`
**e** o áudio tem `<= 4 s`, a utterance é ignorada — sem skills, sem LLM, sem
voz. O limite de duração existe para não deitar fora um pedido real longo que
tenha um troço silencioso, já que o valor é o máximo por segmento. Não se
responde «Não percebi»: a resposta certa ao silêncio é silêncio.

Os limiares vivem em `PipelineConfig` e são sobreponíveis por
`STT_SILENCE_GUARD_NO_SPEECH_PROB` / `STT_SILENCE_GUARD_MAX_S`; `0` desliga.
Isto **não** impede a palavra de acordar de disparar em falso — impede que o
disparo se transforme numa resposta. O «Sim.» do greeting continua a ouvir-se
no momento do disparo; é a única parte que fica.

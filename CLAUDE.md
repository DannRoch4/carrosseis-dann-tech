# Carrosséis @dann.tech: regras do projeto

Este arquivo é carregado automaticamente em toda sessão do Claude Code aberta nesta pasta. **Seguir à risca.** Em conflito, as regras de segurança vencem; depois, as de economia de tokens.

Pipeline (100% grátis): `fila.json` → `render.py` (JPEG 1080x1350 + PDF) → GitHub Actions posta via API oficial no Instagram (carrossel + story), Threads e Facebook → `dm-bot` (Vercel) entrega PDF ou link por DM a quem comenta a palavra-chave **e segue** @dann.tech.

## 1. Economia de tokens (obrigatório, sempre)
Tudo liga sozinho pelo `.claude/settings.json` do repo (vai no git): plugin caveman, hook do rtk, hooks do graphify, `graphify update .` ao abrir a sessão. PC novo: `powershell -ExecutionPolicy Bypass -File .\setup-pc.ps1` (instala Python, uv, rtk, graphify, node, ccusage, vercel, gh, Chromium e o caveman).
- **caveman**: ativo via hook do plugin. Respostas curtas, diretas, em português com acentos. Sem saudação, sem recapitular, sem oferecer ajuda no fim.
- **rtk**: o hook reescreve os comandos da ferramenta Bash (`git status` → `rtk git status`) e comprime a saída. Preferir a ferramenta Bash à PowerShell pra shell. `rtk bypass <cmd>` só se a saída vier vazia, truncada ou ilegível. JSON grande: `rtk json fila.json --keys-only`. Economia: `rtk gain`.
- **graphify** (mapa do código em `graphify-out/`): antes do 1º grep/Read de código, `graphify query "<pergunta>"`, `graphify explain "<símbolo>"`, `graphify path "<A>" "<B>"` ou `graphify section "<título>"` (texto de uma seção de .md sem abrir o arquivo). `GRAPH_REPORT.md` só pra visão geral. Abrir só as linhas que o grafo apontou (`Read` com offset/limit). Subagente que explora código recebe esta regra no prompt. Grafo atualiza sozinho ao abrir a sessão e a cada commit (git hook); depois de mudar código na sessão: `graphify update .` (sem LLM). Diff grande em `graph.json` é normal.
- **Statusline**: `npx -y claude-usage-line@2.1.0`, configurada só no `~/.claude/settings.json` do usuário (vale pra todo projeto; o repo não sobrescreve).
- **Criar carrossel = só editar `fila.json`.** Não ler `render.py`, `publish.py`, `dm-bot/`, workflows nem `SETUP.md` para isso.
- Não abrir imagens de `saida/` nem prints sem necessidade: cada imagem custa muitos tokens. Conferir visual só do slide que mudou de layout.
- Não reler arquivo recém-editado. Agrupar comandos relacionados numa chamada só.
- Logs da Vercel: filtrar (só POST / "Erro" / "PDF enviado"); nunca despejar o log inteiro.

## 2. Formato de um carrossel (`fila.json`, array)
```json
{"id":"003","status":"pendente","palavra_chave":"PALAVRA",
 "legenda":"...(ver seção 4)...",
 "rodape":"Comenta ==\"PALAVRA\"== pra receber o PDF completo.",
 "slides":[{"texto":"gancho..."},{"titulo":"1/ ...","texto":"..."}],
 "link_dm":{"url":"https://...","botao":"Assistir vídeo","texto":"Pronto, aqui está 👇\n\n🎟️ Cupom X"}}
```
- `id`: sequencial, 3 dígitos. `status`: `pendente` | `postado`. `media_id` e `postado_em` são preenchidos pelo workflow: **nunca editar à mão**.
- `palavra_chave`: uma palavra, sem acento, em maiúsculas (o bot ignora acento e caixa).
- **1 a 9 slides de conteúdo.** Slide 1 sem rodapé (automático); slides 2+ recebem o `rodape`.
- **Último slide é automático** (`config.json` → `slide_final` + `links_pdf[].texto_slide`): pede pra seguir e compartilhar + YouTube Dann Tech, vigiatech (promoções) e DT Boost (programa do Windows). Nunca escrever esse slide no `fila.json`.
- **REGRA DE OURO: entregar SEMPRE mais do que o post e EXATAMENTE o que foi prometido.** Se o post, a legenda ou o rodapé dizem "20 atalhos", "10 prompts", "lista completa", "guia completo", o PDF/link entrega isso na íntegra, sem exceção, seja qual for o tema. Número prometido → preencher `"promessa": 20` no post; `render.py` conta os itens numerados (`N/ ...`) dos slides + `pdf_extra` e recusa gerar se faltar. Nunca prometer o que não está pronto; na dúvida, prometer menos e entregar mais.
- **PDF prometido = PDF com bônus (obrigatório).** Todo post com `palavra_chave` sem `link_dm` precisa de `"pdf_extra":[{"titulo":"...","texto":"..."}]` com **mín. 3 (ideal 8–12) slides que NÃO estão no post** e entregam o que a legenda promete ("lista completa" = itens a mais de verdade). `render.py` recusa gerar sem isso. Bônus vão só pro PDF (`saida/<id>/extra/`), nunca pro Instagram.
- `"layout"` opcional por post (`x`, `grade-ciano`, `terminal-verde`, `gradiente-roxo`, `grade-laranja`, `gradiente-azul`); sem ele, rodízio automático por id (`config.json` → `rotacao`). Foto no slide: `"imagem":"assets/produtos/x.jpg"`.
- Todo post publicado também vira **story** automático (`saida/<id>/story/story.jpg`: capa + "Comenta PALAVRA"). A API não permite sticker de link.
- Entrega por DM: sem `link_dm` → PDF (todos os slides + página de links clicáveis com URL escondida). Com `link_dm` → botão com o link (ex.: vídeo do YouTube); `botao` ≤ 20 caracteres. Vários botões (máx. 3): `"botoes":[{"url":"...","botao":"Comprar com cupom"},{"url":"...","botao":"Assistir vídeo"}]`.
- Marcação: linha em branco = parágrafo; `**negrito**`; `==destaque laranja==`.
- Máximo ~280 caracteres por slide (a fonte encolhe sozinha, mas texto curto retém mais).

## 3. Texto dos slides
- Modelos: `x` (claro, "post do X") e tech escuros (`grade`, `terminal`, `gradiente` em várias cores). Cada post usa um modelo diferente (rodízio). Pendentes: modelos de @xerifetech e @aloisio.
- Slide 1: gancho curto, 2–4 frases, termina com `Aqui estão os N ...:` ou `Olha o que ele faz:`.
- Slides 2+: `titulo` = `N/ Ação curta`; `texto` = 1–3 frases práticas.
- Tom: 2ª pessoa, informal ("pra", "você"), sem emoji nos slides.
- Nicho: Windows, NVIDIA, Android, PC, IA, gadgets. **Fato técnico tem que estar certo.** Produto/review: só afirmar o que o usuário ou a fonte confirmou (preço, loja, specs); na dúvida, perguntar ou omitir.
- Cupom do canal: `DANNTECH300` (usar quando o post for de produto/oferta).
- **Assunto do momento** (notícia, bug, lançamento): conferir em 2+ fontes antes de escrever; o que é relato/boato aparece como relato no slide ("tem relato de..."). Nunca divulgar pirataria, build vazada, crack ou site que distribui isso (ex.: "GTA 6 rodando no PC" com versão vazada): no máximo, alertar que é golpe/pirataria.
- Produto próprio **DT Boost** (https://dtboost.pages.dev/): só afirmar o que está no site; nenhum número de FPS que não foi medido.

## 4. Legenda com SEO de Instagram (obrigatório)
O Instagram indexa a legenda na busca: escrever pra quem pesquisa, não só pra quem segue.
1. **1ª linha (≤125 caracteres, antes do "mais")**: palavra-chave de busca + benefício + curiosidade. Ex.: `Atalhos do Windows que economizam horas: 5 truques que quase ninguém conhece 👇`.
2. **CTA da palavra-chave**: `Comenta "PALAVRA" que eu te mando o PDF completo no direct.` (ou "o vídeo completo + cupom").
3. **Resumo em lista**, 1 linha por item, com termos que as pessoas buscam ("Windows 11", "PC lento", "NVIDIA", "Android", nome do produto).
4. **Salvar + compartilhar**: `Salva pra não esquecer e compartilha com aquele amigo que...`.
5. **Canal**: `Mais dicas de Windows, PC e Android no canal Dann Tech no YouTube.`
6. **3–5 hashtags** de nicho, em português. Proibido #viral, #fyp, #explore e mais de 5.
- Palavra-chave principal na 1ª linha, no resumo e em 1 hashtag. Gancho do slide 1 e 1ª linha da legenda prometem a mesma coisa.

## 5. Bot de DM (`dm-bot/api/webhook.py`)
Fluxo: comentário com a palavra-chave no post da fila → resposta pública "Te chamei no direct 📩" → DM com resposta rápida **Me envie** → checa `is_user_follow_business` → segue: botão com PDF/link + 2ª mensagem pedindo inscrição no YouTube (botão `sub_confirmation`) | não segue: pede pra tocar no nome no topo da conversa, seguir e tocar em **Seguindo** (checa de novo).
- Para quem não segue, o Instagram bloqueia botão/template ("só poderá enviar mídia se essa pessoa seguir você"): usar só texto + `quick_replies`. Link no texto abre o navegador, não o app.
- Resposta ao story ou DM com a palavra-chave de post `postado` (`tratar_dm`): mesmo fluxo, com a mesma checagem de seguidor; chave repetida vale o post mais novo. O story pede "Responde PALAVRA aqui no story" (a API não põe link pro post).
- Não existe API para fazer alguém seguir. Não tentar.
- **Nunca escrever nem falar "só chega/só pra quem segue"** em vídeo (áudio ou tela), legenda, story ou resposta pública (decisão do usuário, 01/12/2026): a pessoa descobre pelo bot, dentro da DM.
- Comentário sem palavra-chave: resposta pública automática por regra ("não recebi", marcou amigo, elogio); pergunta (com "?") fica pro dono. Botão do YouTube aponta pra `/api/yt` (abre o app no celular, web de reserva).
- **Reels animados** (`reels_motion.py`, formato em `roteiros/formato-viral-reels.md`): a cada horário do `reels.yml` (09h, 15h e 18h), `reels.py motion 1` transforma o carrossel postado mais recente em Reels narrado (gancho, prints animados, legenda palavra por palavra, CTA + selo fixo `Comenta "PALAVRA"` durante as dicas) → release `reels` (`motion-<id>.mp4`) → item `M<id>` no `reels.json`. Print real opcional: `assets/prints/<id>/<n>.png`. Modo `leve` (720p, sem GPU: notebook/Actions) ou `forte` (1080p, NVENC: PC com RTX), escolhido sozinho pelo hardware. Gerar sem postar: `gh workflow run reels.yml -f modo=gerar`. O calendário mostra os Reels.
- **Reels com roteiro próprio** (`fonte: "roteiro"`, decisão de 01/12/2026; é o formato principal de Reels): assunto novo, **nunca o mesmo de carrossel** (tema e `palavra_chave` únicos entre `fila.json` e `reels.json`; `validar.py` bloqueia). Motion graphics no estilo das referências (cartão do GitHub com contador de estrelas, chips, contador, passos, terminal, print real, tela cheia de impacto, caixa de comentário), narrado com a voz clonada, legenda palavra por palavra com destaque. Item no `reels.json`: `cenas` (`titulo` com `==destaque==`, `fala`, `visual`), `tema` (`neon`, `rosa`, `creme`, `verde`), `link_dm` próprio (o bot entrega com comentário + DM + checagem de seguidor), `legenda`, `video: "roteiro-<id>.mp4"`. Formato das cenas: docstring do `reels_roteiro.py`.
  - **Linha de produção (cada skill faz sua parte, nesta ordem):** 1) pauta: `estrategista-de-conteudo` + pesquisa do que está em alta (GitHub, IA/Claude/skills, Windows, NVIDIA, Android; fato conferido em 2+ fontes ou na fonte oficial, como a API do GitHub) → 2) gancho: `fabrica-de-ganchos` → 3) cenas: `roteirista-de-reels` (6–9 cenas, 25–40 s, 1 visual por cena) → 4) texto falado e escrito: `dna-dann-tech` → 5) legenda SEO (seção 4 + SEO de Reels abaixo) → 6) `python reels_roteiro.py <id> --quadros` (confere o visual sem voz) → `python reels_roteiro.py <id>` (VoiceStudio aberto) → copiar `saida/<id>/reels.mp4` pra `roteiro-<id>.mp4` + `gh release upload reels roteiro-<id>.mp4 --clobber` → status `pendente` só depois de o usuário aprovar. Cada render também salva `~\Videos\Reels Dann Tech\<id> - PALAVRA.mp4` + `.txt` com a legenda (o usuário sobe como Short no YouTube).
  - **SEO de Reels**: termo que o público pesquisa ("clonar voz", "PC lento", "Claude Code") dito na 1ª frase da fala e escrito no título da 1ª cena (o Instagram lê o texto na tela e o áudio); mesmo termo na 1ª linha da legenda e em 1 hashtag; capa = título da 1ª cena; 3–5 hashtags de nicho em português; CTA de palavra-chave falado e escrito na última cena.
  - **Windows, gamer, placa de vídeo, FPS, PC lento → sempre vender o DT Boost** (https://dtboost.pages.dev/): penúltima cena citando o programa + 2º botão no `link_dm` (`"botoes":[{...link do tema...},{"url":"https://dtboost.pages.dev/","botao":"Baixar DT Boost"}]`). Só o que o site diz: otimizador do canal Dann Tech pra Windows 10 e 11, acha o desempenho que o PC está perdendo, corrige só o que você marcar, mede antes e depois, desfaz tudo, grátis (Pro a partir de R$ 14,90/mês, R$ 59/ano ou R$ 99 vitalício), leve até em PC de 4 GB. Nunca prometer FPS (os números do site são exemplos).
  - Nunca dublar nem repostar vídeo de outro perfil (direito autoral + o Instagram derruba o alcance de conteúdo não original): das referências, só o formato e o tipo de tema.
- **Pausar Reels animado**: `config.json` → `reels_motion_pausado: true` faz `reels.py` não gerar nem postar item `fonte: motion` (os Shorts seguem). Hoje: `true` (desde 01/12/2026 Reels não sai de carrossel; sai do roteiro próprio). `reels_motion_desde` (ISO): só gera animado de carrossel postado depois dessa data; carrossel antigo nunca vira Reels (decisão de 01/12/2026: só coisa nova).
- **Voz dos Reels animados = clone do Dann no VoiceStudio** (aprovado em 30/11/2026): app local grátis (motor OmniVoice) em `E:\VoiceStudio`, API `http://127.0.0.1:3900`, MCP `voicestudio` no Claude Code; referência `media`, preset padrão (`broadcast`, 32 passos). Só no PC (modo `forte`) e com o app **aberto**; fechado, `gerar_voz.py` cai pro Qwen3-TTS 1.7B (`--qwen` força; script antigo em `gerar_voz.qwen-backup.py`). Pronúncia: NVIDIA = "Êne vídia" (`fala_ptbr.py`). Tudo fora do repo em `%LOCALAPPDATA%\voz-clone` (venv `qwen`, `gerar_voz.py`, `ref/refs.json`, dataset da voz). Nunca versionar áudio de referência, dataset ou modelo (repo público = qualquer um clonaria a voz). Texto falado passa por `fala_ptbr.py` (números, datas, siglas, unidades em pt-BR; a legenda mantém a grafia original); `gerar_voz.py` gera em blocos de 2 cenas, até 5 takes, recusa take em que o whisper não ouve GTA/PS5/Xbox etc. e desempata pela semelhança com a voz real. Sem o clone (Actions) ou com `--edge`: edge-tts. A tarefa "Socialpost Reels" do Agendador (`reels-tarefa.ps1`, log em `saida/reels-tarefa.log`) roda `reels.py motion 2` depois de cada post e faz push do `reels.json`; o Actions só gera animado de post com mais de 6 h, pra o PC chegar antes. Refazer um Reels com a voz: `python reels_motion.py <id>` + copiar `saida/<id>/reels.mp4` pra `motion-<id>.mp4` + `gh release upload reels motion-<id>.mp4 --clobber` (`arquivo#nome` só muda o rótulo, não o nome).
- **Reels** (`reels.json` + `reels.py` + `reels.yml`, 3/dia às 09h, 15h e 18h): Shorts novos do canal (desde 01/11/2026, com facecam) viram Reels. `reels.py novos` põe Short novo como `rascunho` (nunca posta); preencher `palavra_chave` + `entrega` (id do post do `fila.json` com a mesma palavra, cuja entrega vai na DM) + `legenda` e trocar pra `pendente`. Vídeo fica na release `reels` (`python reels.py baixar` no PC se o Actions for bloqueado pelo YouTube; `FFMPEG` = ffmpeg do ShareX em `%LOCALAPPDATA%\sharex-portable`). Entrega em PDF só depois do carrossel postado.
- O bot lê o `fila.json` do GitHub (`main`) a cada evento: post novo funciona sem redeploy. Mudou o código do bot → `cd dm-bot && vercel deploy --prod --yes`.
- A conta precisa estar inscrita: `subscribed_apps` com `comments,messages,messaging_postbacks` (já feito).

## 6. Comandos
- Preview local: `python render.py 003` → `saida/003/` (slides + PDF).
- **Antes de todo push do `fila.json`: `python validar.py`** (regras da seção 2–4 + simulação de 14 dias de horários, sem renderizar; sai com erro se algo quebrar).
- Horário: o cron do GitHub atrasa horas e pula disparos, então `postar.yml` tenta a cada 15 min e `horario.py` decide: horário (07h/12h/21h de Brasília) sem post é publicado mesmo atrasado, até o próximo assumir. `publish.py` não repete post com a mesma legenda. Gatilho externo (cron-job.org) sempre com `modo=agendado` (o padrão `agora` posta na hora). `python publish.py --conferir <id>` e `gh workflow run reels.yml -f modo=testar` checam sem publicar.
- Teste sem postar: `python publish.py 003 --dry-run` (precisa de `IMAGE_BASE_URL`).
- Postar agora: `gh workflow run postar.yml --repo DannRoch4/carrosseis-dann-tech` (posta o próximo `pendente`). Automático: 3 por dia, 07h, 12h e 21h (Brasília), 1 pendente por vez. Manter a fila com ≥ 3 pendentes por dia.
- Conferir post: `gh run view <id> --repo DannRoch4/carrosseis-dann-tech --log | findstr Publicado`.
- Logs do bot: `vercel logs dann-tech-dm-bot.vercel.app --since 10m` (filtrar).
- **GitHub CLI (`gh`)**: necessário pros comandos acima (postar agora, conferir post, insights, logs de execução, configurar o repo). Em PC novo: instalar (`winget install GitHub.cli` ou o zip de github.com/cli/cli/releases) e rodar `gh auth login --web` (o usuário confirma o código em github.com/login/device). Sem `gh`, usar o site do GitHub. As ferramentas ficam em versão portátil, instaladas pelo `setup-pc.ps1` e já no PATH do usuário: `%LOCALAPPDATA%\gh-portable\bin` (gh), `%LOCALAPPDATA%\node-portable\node-v22.11.0-win-x64` (node, npx, `vercel`, `ccusage`), `%LOCALAPPDATA%\tools-portable\bin` (uv, rtk) e `~\.local\bin` (python 3.12, graphify). O `dm-bot` já está ligado ao projeto da Vercel (`dm-bot/.vercel`, que não vai pro git); em outro PC: `vercel login` + `vercel link --yes --project dann-tech-dm-bot`.
- **Comunidade do YouTube** (sem API): o `postar.yml` roda `youtube.py --publicar <id>` depois de cada post (imagens 1:1 + .zip na release do mês, texto com o link do post no Instagram) e grava `youtube` no `fila.json` (nunca editar à mão). O usuário pega tudo em https://dannroch4.github.io/carrosseis-dann-tech/youtube.html. Refazer um post: `python youtube.py --publicar <id>` + commit do `fila.json`. No PC, a tarefa "Socialpost YouTube" do Agendador (`youtube-tarefa.ps1`) faz `git pull` e gera `saida/<id>/youtube/` depois de cada post (log em `saida/youtube-tarefa.log`).
- **Vídeos animados e narrados** (não publicam): `python reels_motion.py <id>` (dicas de um carrossel) e `python reels_dtboost.py` (anúncio do DT Boost; textos em `roteiros/anuncio-dtboost.md`). Precisam de ffmpeg e `edge-tts`.
- Calendário: `calendario.html` (GitHub Pages: https://dannroch4.github.io/carrosseis-dann-tech/calendario.html) lê o `fila.json` do `main` e marca ✅ sozinho quando o workflow muda o status pra `postado`. Não precisa editar o HTML.
- **Todo post criado ou reagendado tem que ir pro calendário**: depois de renderizar sem erro, commit + push do `fila.json` pro `main` na mesma sessão. `saida/` não vai pro git (o workflow renderiza sozinho): imagens do Instagram vão pro branch `midia` (sobrescrito a cada post) e PDF + capa pra release `midia-AAAA-MM`; o workflow grava `pdf_url` e `capa_url` no post. Nunca editar esses campos à mão. O calendário e o bot só enxergam o que está no `main`. Post com data (evento, lançamento, oferta) entra na posição certa da fila, não no fim. Plano de crescimento: `PLANO-CRESCIMENTO.md` (metas 5k → 100k).

## 7. Arquivos e contas
- `config.json`: nome, @, avatar (`assets/avatar.jpg`), cores, fonte, `slide_final`, `links_pdf` (YouTube, Insta, vigiatech, DT Boost; URL escondida no PDF).
- `render.py`: HTML + Playwright → JPEG + PDF. `publish.py`: Graph API (`graph.facebook.com`, login unificado, token de usuário do sistema que não expira).
- Workflows: `postar.yml` (3x/dia: render → branch `midia` → release → Instagram → Threads → Facebook → marca postado), `insights.yml` (relatório de segunda), `threads.yml` e `facebook.yml` (repostar ids na mão: `gh workflow run facebook.yml -f ids="107 108"`), `descobrir-id.yml` (diagnóstico do token), `renovar-token.yml` (só manual).
- Secrets do GitHub: `IG_ACCESS_TOKEN`, `IG_USER_ID`, `THREADS_TOKEN`, `FB_PAGE_ID`, `FB_PAGE_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`. Threads e Facebook têm `continue-on-error`: se falharem, o Instagram sai igual (conferir no log).
- **`FB_PAGE_TOKEN` tem que ser token de Página que não expira**: usuário do sistema (Configurações do negócio) com a Página atribuída → gerar token com expiração "Nunca" (`pages_manage_posts`, `pages_read_engagement`, `pages_show_list`) → `GET /<FB_PAGE_ID>?fields=access_token` → conferir "Expira: Nunca" no Depurador de Token → `! gh secret set FB_PAGE_TOKEN`. Token do Graph API Explorer expira em ~1h (aconteceu em 28/11/2026).
- Repo: https://github.com/DannRoch4/carrosseis-dann-tech (público). Bot: https://dann-tech-dm-bot.vercel.app/api/webhook. App Meta: 1161343639591926. IG_USER_ID: 17841448800615663.
- `SETUP.md`: configuração e histórico (ler só se o assunto for setup/credenciais).

## 8. Segurança (inegociável)
- Nunca escrever token, app secret ou PAT em arquivo do repo, commit, log ou resposta. Só em GitHub Secrets / env da Vercel. Se o usuário colar um token no chat, avisar para gerar outro.
- O repo é público (o Instagram baixa as imagens do raw do GitHub): nada privado aqui.
- **Publicar, apagar post ou mandar DM manual só com confirmação explícita do usuário** para aquele post.

## 9. Crescimento: metas 5k, 10k, 15k, 20k, 30k, 50k, 75k, 100k (SEO + engajamento)
- Marcos, datas e o que muda em cada fase: `PLANO-CRESCIMENTO.md`. O relatório semanal mostra a próxima meta e quanto falta.
- **Skills do projeto** (`.claude/skills/`, carregam sozinhas): `dna-dann-tech` (voz, em todo texto publicado), `cacador-de-virais` (análise do relatório), `fabrica-de-ganchos`, `roteirista-de-reels`, `estrategista-de-conteudo` (semana/fila).
Toda decisão de conteúdo segue estas regras. Ordem de prioridade: compartilhamentos > salvamentos > comentários > curtidas (é o que o algoritmo mais empurra para não seguidores).
- **Temas que crescem**: dor concreta + resultado rápido ("PC lento", "ganhar FPS", "internet caindo", "Windows 11 escondido", "IA pra resolver X", "gadget barato que faz Y"). Evitar notícia genérica. Repetir o formato do post que mais trouxe seguidores (ver insights).
- **Gancho do slide 1**: dor ou número + promessa (ex.: "Seu PC está lento à toa"). Máx. 12 palavras na manchete. O slide 2 entrega valor já (nada de introdução).
- **Carrossel**: 7–9 slides de conteúdo (mais tempo de tela = mais alcance). Palavra-chave de comentário em todo post (comentário = sinal forte + DM = conversa).
- **Compartilhamento**: legenda e slide final sempre pedem "compartilha com aquele amigo que...", com o perfil de amigo específico do tema.
- **SEO de busca**: palavra-chave na 1ª linha da legenda + nos slides + 1 hashtag. Termos que o público digita ("PC lento", "Windows 11", "FPS", "internet lenta"), não jargão.
- **Oferta genérica** (Black Friday, cashback, "promoções atualizadas") teve o pior alcance (30/11/2026): só post de oferta com produto específico ou dor concreta.
- **Mix semanal (3/dia)**: ~60% tutorial (lista com PDF), ~25% gadget/oferta com cupom DANNTECH300 (`link_dm`), ~15% IA/prompts. Nunca 2 posts seguidos do mesmo tema.
- **Reels**: carrossel sozinho não leva a 5k. Em 30/11/2026 o Reels animado teve alcance 10 a 20x maior que o carrossel (128 e 68 contra 4 a 12): **1 Reels animado por carrossel (3/dia)**, além do Reels gravado, do mesmo tema de um carrossel do dia. O usuário grava e posta (tela + voz rende mais que texto animado). Roteiros da semana em `roteiros/reels-semana-AAAA-MM-DD.md` (skill `roteirista-de-reels`), com data de cada um pela ordem da fila. CTA do Reels manda comentar no próprio Reels (o bot responde post do `fila.json` e Reels do `reels.json` com `media_id`). Short do YouTube que já existe vira Reels sem regravar (sem marca d'água de outra rede).
- **Comunidade do YouTube**: não tem API; o usuário posta à mão (capa do carrossel + enquete), 1 por dia.
- **Primeira hora**: avisar o usuário pra responder comentários na 1ª hora do post (o bot já responde a palavra-chave).
- **Concorrentes/referência**: @fabianocarvalhojr, @xerifetech, @aloisio. Ver o que viralizou lá e adaptar ao nicho Windows/PC/Android (nunca copiar texto).
- **Dados**: ler só o último `relatorios/*.md` (gerado toda segunda pelo workflow `insights.yml`; rodar na mão: `gh workflow run insights.yml --repo DannRoch4/carrosseis-dann-tech`). Nunca chamar a API pra isso.
- **Medir toda semana** (com `instagram_manage_insights`): alcance, salvamentos, compartilhamentos e seguidores por post; dobrar o que funciona, cortar o que não funciona; ajustar horários pelo pico dos seguidores.

# Graph Report - Socialpost  (2026-12-01)

## Corpus Check
- 49 files · ~83,991 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 4)

## Summary
- 503 nodes · 791 edges · 38 communities (28 shown, 10 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d79d1cad`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- webhook.py
- render.py
- 2026-12-01.md
- steps
- insights.yml
- Carrosséis @dann.tech: regras do projeto
- Falta (só você pode fazer: envolve login e tokens)
- 2026-11-28.md
- dann-tech-dm-bot
- steps
- steps
- steps
- reels_motion.py
- steps
- Plano de crescimento @dann.tech: 5k → 100k
- Caçador de Virais
- Referências aprovadas (posts do fila.json)
- DNA Dann Tech
- Estrategista de Conteúdo
- Fábrica de Ganchos
- Roteirista de Reels
- perfil.md
- Reels da semana (28/11 a 04/12/2026)
- 1. YouTube → Instagram
- steps
- json
- Anúncio DT Boost (Reels e Shorts)
- sys
- reels_ilustra.js
- Formato viral de Reels: o que os 7 de referência têm em comum
- 2026-11-30.md
- lote-reels-2026-12-01.py
- reels_roteiro.py

## God Nodes (most connected - your core abstractions)
1. `gerar()` - 17 edges
2. `env` - 13 edges
3. `renderizar()` - 11 edges
4. `motion()` - 11 edges
5. `Plano de crescimento @dann.tech: 5k → 100k` - 11 edges
6. `gerar()` - 10 edges
7. `Carrosséis @dann.tech: regras do projeto` - 10 edges
8. `tratar_comentario()` - 10 edges
9. `publicar()` - 10 edges
10. `chamar()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `5. Bot de DM (`dm-bot/api/webhook.py`)` --references--> `tratar_dm()`  [INFERRED]
  CLAUDE.md → dm-bot/api/webhook.py
- `normalizar()` --indirect_call--> `c()`  [INFERRED]
  fala_ptbr.py → roteiros/lote-reels-2026-12-01.py
- `main()` --calls--> `narrar()`  [EXTRACTED]
  reels_dtboost.py → reels_motion.py
- `enviar()` --calls--> `chamar()`  [EXTRACTED]
  reels.py → publish.py
- `postar()` --calls--> `chamar()`  [EXTRACTED]
  reels.py → publish.py

## Import Cycles
- None detected.

## Communities (38 total, 10 thin omitted)

### Community 0 - "webhook.py"
Cohesion: 0.11
Nodes (16): _botoes(), _enviar(), _fila(), handler, _limpar_token(), _meu_id(), _normalizar(), _pdf_url() (+8 more)

### Community 1 - "render.py"
Cohesion: 0.19
Nodes (11): avatar_html(), final_html(), formatar(), imagem_html(), main(), pdf_html(), renderizar(), slide_html() (+3 more)

### Community 3 - "steps"
Cohesion: 0.05
Nodes (38): concurrency, ALVO, BASE, EVENTO, FB_PAGE_ID, FB_PAGE_TOKEN, GH_TOKEN, ID (+30 more)

### Community 4 - "insights.yml"
Cohesion: 0.10
Nodes (19): concurrency, IG_ACCESS_TOKEN, IG_USER_ID, jobs, relatorio, name, on, schedule (+11 more)

### Community 5 - "Carrosséis @dann.tech: regras do projeto"
Cohesion: 0.18
Nodes (10): 1. Economia de tokens (obrigatório, sempre), 2. Formato de um carrossel (`fila.json`, array), 3. Texto dos slides, 4. Legenda com SEO de Instagram (obrigatório), 5. Bot de DM (`dm-bot/api/webhook.py`), 6. Comandos, 7. Arquivos e contas, 8. Segurança (inegociável) (+2 more)

### Community 6 - "Falta (só você pode fazer: envolve login e tokens)"
Cohesion: 0.18
Nodes (10): 1. Instagram, 2. App na Meta, 3. Colar os segredos, 4. Webhook (bot de DM), 5. Primeiro post, 6. Liberar o bot para todo mundo, Avisos, Falta (só você pode fazer: envolve login e tokens) (+2 more)

### Community 9 - "steps"
Cohesion: 0.13
Nodes (14): IG_ACCESS_TOKEN, IG_USER_ID, jobs, whoami, name, on, workflow_dispatch, env (+6 more)

### Community 10 - "steps"
Cohesion: 0.08
Nodes (25): FB_PAGE_ID, FB_PAGE_TOKEN, IDS, IMAGE_BASE_URL, TOKEN, runs-on, steps, description (+17 more)

### Community 11 - "steps"
Cohesion: 0.11
Nodes (18): IMAGE_BASE_URL, THREADS_TOKEN, description, required, ids, jobs, threads, name (+10 more)

### Community 12 - "reels_motion.py"
Cohesion: 0.11
Nodes (21): main(), cenas_do_post(), _clique(), _encoder(), eventos_som(), falavel(), frases(), gerar() (+13 more)

### Community 13 - "steps"
Cohesion: 0.10
Nodes (19): concurrency, IG_ACCESS_TOKEN, IG_USER_ID, jobs, links, runs-on, steps, name (+11 more)

### Community 14 - "Plano de crescimento @dann.tech: 5k → 100k"
Cohesion: 0.17
Nodes (11): 0 → 5k (dez/2026 a abr/2027), 10k → 20k, 20k → 50k, 50k → 100k, 5k → 10k, Marcos, Plano de crescimento @dann.tech: 5k → 100k, Próximos passos técnicos (+3 more)

### Community 15 - "Caçador de Virais"
Cohesion: 0.33
Nodes (5): Análise, Caçador de Virais, Entrada, Regras duras, Saída, nesta ordem

### Community 16 - "Referências aprovadas (posts do fila.json)"
Cohesion: 0.33
Nodes (5): 1. Gancho de slide 1 (post 003, TURBO), 2. Slide de conteúdo (post 003), 3. Gancho + passo (post 004, FPS), 4. Legenda completa (post 001, ATALHO), Referências aprovadas (posts do fila.json)

### Community 17 - "DNA Dann Tech"
Cohesion: 0.33
Nodes (5): Antes de entregar, DNA Dann Tech, Nunca, Referências aprovadas, Voz

### Community 18 - "Estrategista de Conteúdo"
Cohesion: 0.33
Nodes (5): Antes de montar, Distribuição (por semana, 3 carrosséis/dia + 1 Reels/dia), Estrategista de Conteúdo, Por postagem, Regras

### Community 19 - "Fábrica de Ganchos"
Cohesion: 0.40
Nodes (4): Cinco aberturas, uma por estratégia, Fábrica de Ganchos, Pra cada um entregar, Regras

### Community 20 - "Roteirista de Reels"
Cohesion: 0.40
Nodes (4): Entrega (bloco a bloco), Estrutura, Quando parar e perguntar, Roteirista de Reels

### Community 23 - "Reels da semana (28/11 a 04/12/2026)"
Cohesion: 0.22
Nodes (8): 1. DESCONTO (sáb 28/11, antes da Cyber Monday de 30/11), 2. NVIDIA (dom 29/11), 3. GTA6 (seg 30/11), 4. BOOST (ter 01/12), 5. INTERNET (qua 02/12), 6. CONTADOR (qui 03/12): repostar o Short, 7. PRINT (sex 04/12), Reels da semana (28/11 a 04/12/2026)

### Community 24 - "1. YouTube → Instagram"
Cohesion: 0.17
Nodes (11): 1. YouTube → Instagram, 1a. Comentário fixado (colar e fixar), 1b. Descrição (1ª linha de todo vídeo, inclusive os antigos), 1c. CTA falado (últimos 10s de todo vídeo longo e últimos 3s do Short), 1d. Comunidade do YouTube (1 por dia, à tarde), 2. Reels todo dia, 3. Primeira hora de cada post, Kit de crescimento: 29/11 a 05/12/2026 (+3 more)

### Community 25 - "steps"
Cohesion: 0.06
Nodes (31): concurrency, ALVO, EVENTO, GH_TOKEN, IG_ACCESS_TOKEN, IG_USER_ID, modo, jobs (+23 more)

### Community 26 - "json"
Cohesion: 0.13
Nodes (9): decidir(), main(), cartao(), limpo(), main(), pagina(), publicar(), quadrados() (+1 more)

### Community 27 - "Anúncio DT Boost (Reels e Shorts)"
Cohesion: 0.40
Nodes (4): Anúncio DT Boost (Reels e Shorts), Comentário fixado (YouTube), Instagram Reels, YouTube Shorts

### Community 28 - "sys"
Cohesion: 0.09
Nodes (29): cta(), legenda(), get(), main(), metricas_post(), chamar(), esperar_pronto(), esperar_url() (+21 more)

### Community 30 - "reels_ilustra.js"
Cohesion: 0.83
Nodes (3): ilustra(), num(), pente()

### Community 31 - "Formato viral de Reels: o que os 7 de referência têm em comum"
Cohesion: 0.40
Nodes (4): Como copiar no @dann.tech, Formato viral de Reels: o que os 7 de referência têm em comum, Ideias (fato técnico confirmado; conferir versão/site antes de postar), Padrões (FATO, pela legenda)

### Community 35 - "lote-reels-2026-12-01.py"
Cohesion: 0.16
Nodes (9): _data(), _decimal(), extenso(), normalizar(), c(), chips(), cta(), dt_cena() (+1 more)

### Community 36 - "reels_roteiro.py"
Cohesion: 0.23
Nodes (7): capturar(), gerar(), main(), preparar_cenas(), quadros(), renderizar(), tema()

## Knowledge Gaps
- **1 isolated node(s):** `dann-tech-dm-bot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 261 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `tratar_dm()` connect `webhook.py` to `Carrosséis @dann.tech: regras do projeto`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **What connects `dann-tech-dm-bot` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `webhook.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11229946524064172 - nodes in this community are weakly interconnected._
- **Why does `5. Bot de DM (`dm-bot/api/webhook.py`)` connect `Carrosséis @dann.tech: regras do projeto` to `webhook.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.05128205128205128 - nodes in this community are weakly interconnected._
- **Should `insights.yml` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
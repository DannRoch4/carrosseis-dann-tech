# Graph Report - carrosseis-dann-tech  (2026-11-28)

## Corpus Check
- 27 files · ~45,965 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 273 nodes · 354 edges · 22 communities (19 shown, 3 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `55f1dffd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- webhook.py
- render.py
- publish.py
- steps
- insights.yml
- Carrosséis @dann.tech: regras do projeto
- Falta (só você pode fazer: envolve login e tokens)
- 2026-11-28.md
- dann-tech-dm-bot
- steps
- steps
- steps
- statusline.js
- postar.yml
- Plano de crescimento @dann.tech: 5k → 100k
- Caçador de Virais
- Referências aprovadas (posts do fila.json)
- DNA Dann Tech
- Estrategista de Conteúdo
- Fábrica de Ganchos
- Roteirista de Reels
- perfil.md

## God Nodes (most connected - your core abstractions)
1. `renderizar()` - 11 edges
2. `Carrosséis @dann.tech: regras do projeto` - 11 edges
3. `Plano de crescimento @dann.tech: 5k → 100k` - 11 edges
4. `steps` - 9 edges
5. `tratar_comentario()` - 8 edges
6. `tratar_postback()` - 8 edges
7. `tech_html()` - 8 edges
8. `main()` - 8 edges
9. `env` - 7 edges
10. `formatar()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `renderizar()` --calls--> `sys`  [EXTRACTED]
  render.py →   _Bridges community 1 → community 2_

## Import Cycles
- None detected.

## Communities (22 total, 3 thin omitted)

### Community 0 - "webhook.py"
Cohesion: 0.13
Nodes (13): _botoes(), _enviar(), _fila(), handler, _limpar_token(), _meu_id(), _normalizar(), _pdf_url() (+5 more)

### Community 1 - "render.py"
Cohesion: 0.18
Nodes (11): avatar_html(), final_html(), formatar(), imagem_html(), main(), pdf_html(), renderizar(), slide_html() (+3 more)

### Community 2 - "publish.py"
Cohesion: 0.16
Nodes (10): get(), main(), metricas_post(), chamar(), esperar_pronto(), esperar_url(), _limpar_token(), main() (+2 more)

### Community 3 - "steps"
Cohesion: 0.12
Nodes (16): FB_PAGE_ID, FB_PAGE_TOKEN, IG_ACCESS_TOKEN, IG_USER_ID, IMAGE_BASE_URL, THREADS_TOKEN, steps, continue-on-error (+8 more)

### Community 4 - "insights.yml"
Cohesion: 0.10
Nodes (19): concurrency, IG_ACCESS_TOKEN, IG_USER_ID, jobs, relatorio, name, on, schedule (+11 more)

### Community 5 - "Carrosséis @dann.tech: regras do projeto"
Cohesion: 0.17
Nodes (11): 1. Economia de tokens (obrigatório, sempre), 2. Formato de um carrossel (`fila.json`, array), 3. Texto dos slides, 4. Legenda com SEO de Instagram (obrigatório), 5. Bot de DM (`dm-bot/api/webhook.py`), 6. Comandos, 7. Arquivos e contas, 8. Segurança (inegociável) (+3 more)

### Community 6 - "Falta (só você pode fazer: envolve login e tokens)"
Cohesion: 0.18
Nodes (10): 1. Instagram, 2. App na Meta, 3. Colar os segredos, 4. Webhook (bot de DM), 5. Primeiro post, 6. Liberar o bot para todo mundo, Avisos, Falta (só você pode fazer: envolve login e tokens) (+2 more)

### Community 9 - "steps"
Cohesion: 0.13
Nodes (14): IG_ACCESS_TOKEN, IG_USER_ID, jobs, whoami, name, on, workflow_dispatch, env (+6 more)

### Community 10 - "steps"
Cohesion: 0.10
Nodes (19): FB_PAGE_ID, FB_PAGE_TOKEN, IMAGE_BASE_URL, runs-on, steps, description, required, ids (+11 more)

### Community 11 - "steps"
Cohesion: 0.11
Nodes (18): IMAGE_BASE_URL, THREADS_TOKEN, description, required, ids, jobs, threads, name (+10 more)

### Community 12 - "statusline.js"
Cohesion: 0.15
Nodes (8): barra(), ccusage(), ccusageBin(), cor(), { execSync }, fs, os, path

### Community 13 - "postar.yml"
Cohesion: 0.17
Nodes (11): concurrency, jobs, postar, name, on, schedule, workflow_dispatch, permissions (+3 more)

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

## Knowledge Gaps
- **1 isolated node(s):** `dann-tech-dm-bot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 158 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `steps` connect `steps` to `postar.yml`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **What connects `dann-tech-dm-bot` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `webhook.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13105413105413105 - nodes in this community are weakly interconnected._
- **Why does `postar` connect `postar.yml` to `steps`?**
  _High betweenness centrality (0.005) - this node is a cross-community bridge._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Should `insights.yml` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
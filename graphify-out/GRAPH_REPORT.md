# Graph Report - botato rede social  (2026-11-28)

## Corpus Check
- 10 files · ~5,796 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 128 nodes · 194 edges · 9 communities (8 shown, 1 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4a4ced12`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- webhook.py
- render.py
- publish.py
- postar.yml
- steps
- Carrosséis @dann.tech: regras do projeto
- Falta (só você pode fazer: envolve login e tokens)
- dann-tech-dm-bot
- steps

## God Nodes (most connected - your core abstractions)
1. `renderizar()` - 10 edges
2. `Carrosséis @dann.tech: regras do projeto` - 9 edges
3. `tratar_comentario()` - 8 edges
4. `tratar_postback()` - 8 edges
5. `tech_html()` - 8 edges
6. `steps` - 8 edges
7. `formatar()` - 7 edges
8. `avatar_html()` - 7 edges
9. `pdf_html()` - 7 edges
10. `main()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `renderizar()` --calls--> `sys`  [EXTRACTED]
  render.py →   _Bridges community 1 → community 2_

## Import Cycles
- None detected.

## Communities (9 total, 1 thin omitted)

### Community 0 - "webhook.py"
Cohesion: 0.12
Nodes (13): _botoes(), _enviar(), _fila(), handler, _limpar_token(), _meu_id(), _normalizar(), _pdf_url() (+5 more)

### Community 1 - "render.py"
Cohesion: 0.18
Nodes (10): avatar_html(), final_html(), formatar(), imagem_html(), main(), pdf_html(), renderizar(), slide_html() (+2 more)

### Community 2 - "publish.py"
Cohesion: 0.32
Nodes (5): chamar(), esperar_pronto(), esperar_url(), _limpar_token(), main()

### Community 3 - "postar.yml"
Cohesion: 0.17
Nodes (11): concurrency, jobs, postar, name, on, schedule, workflow_dispatch, permissions (+3 more)

### Community 4 - "steps"
Cohesion: 0.17
Nodes (12): IG_ACCESS_TOKEN, IG_USER_ID, IMAGE_BASE_URL, steps, env, id, if, name (+4 more)

### Community 5 - "Carrosséis @dann.tech: regras do projeto"
Cohesion: 0.20
Nodes (9): 1. Economia de tokens (obrigatório, sempre), 2. Formato de um carrossel (`fila.json`, array), 3. Texto dos slides, 4. Legenda com SEO de Instagram (obrigatório), 5. Bot de DM (`dm-bot/api/webhook.py`), 6. Comandos, 7. Arquivos e contas, 8. Segurança (inegociável) (+1 more)

### Community 6 - "Falta (só você pode fazer: envolve login e tokens)"
Cohesion: 0.18
Nodes (10): 1. Instagram, 2. App na Meta, 3. Colar os segredos, 4. Webhook (bot de DM), 5. Primeiro post, 6. Liberar o bot para todo mundo, Avisos, Falta (só você pode fazer: envolve login e tokens) (+2 more)

### Community 9 - "steps"
Cohesion: 0.13
Nodes (14): IG_ACCESS_TOKEN, IG_USER_ID, jobs, whoami, name, on, workflow_dispatch, env (+6 more)

## Knowledge Gaps
- **1 isolated node(s):** `dann-tech-dm-bot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 64 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `steps` connect `steps` to `postar.yml`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **What connects `dann-tech-dm-bot` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `webhook.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12433862433862433 - nodes in this community are weakly interconnected._
- **Why does `postar` connect `postar.yml` to `steps`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
# Graph Report - botato rede social  (2026-11-28)

## Corpus Check
- 13 files · ~11,032 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 158 nodes · 236 edges · 10 communities (8 shown, 2 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8777847d`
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

## God Nodes (most connected - your core abstractions)
1. `renderizar()` - 11 edges
2. `Carrosséis @dann.tech: regras do projeto` - 10 edges
3. `main()` - 8 edges
4. `tech_html()` - 8 edges
5. `tratar_comentario()` - 8 edges
6. `tratar_postback()` - 8 edges
7. `steps` - 8 edges
8. `formatar()` - 7 edges
9. `avatar_html()` - 7 edges
10. `pdf_html()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `renderizar()` --calls--> `sys`  [EXTRACTED]
  render.py →   _Bridges community 1 → community 2_

## Import Cycles
- None detected.

## Communities (10 total, 2 thin omitted)

### Community 0 - "webhook.py"
Cohesion: 0.13
Nodes (13): _botoes(), _enviar(), _fila(), handler, _limpar_token(), _meu_id(), _normalizar(), _pdf_url() (+5 more)

### Community 1 - "render.py"
Cohesion: 0.18
Nodes (11): avatar_html(), final_html(), formatar(), imagem_html(), main(), pdf_html(), renderizar(), slide_html() (+3 more)

### Community 2 - "publish.py"
Cohesion: 0.21
Nodes (8): get(), main(), metricas_post(), chamar(), esperar_pronto(), esperar_url(), _limpar_token(), main()

### Community 3 - "steps"
Cohesion: 0.08
Nodes (23): concurrency, IG_ACCESS_TOKEN, IG_USER_ID, IMAGE_BASE_URL, jobs, postar, name, on (+15 more)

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

## Knowledge Gaps
- **1 isolated node(s):** `dann-tech-dm-bot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 79 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What connects `dann-tech-dm-bot` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `webhook.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13105413105413105 - nodes in this community are weakly interconnected._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.08333333333333333 - nodes in this community are weakly interconnected._
- **Should `insights.yml` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
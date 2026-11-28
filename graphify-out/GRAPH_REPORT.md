# Graph Report - botato rede social  (2026-11-28)

## Corpus Check
- 10 files · ~3,846 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 121 nodes · 175 edges · 10 communities (8 shown, 2 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `635ba575`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- webhook.py
- render.py
- publish.py
- postar.yml
- steps
- Carrosséis @dann.tech: CLAUDE.md
- Falta (só você pode fazer: envolve login e tokens)
- handler
- dann-tech-dm-bot
- steps

## God Nodes (most connected - your core abstractions)
1. `tratar_comentario()` - 8 edges
2. `tratar_postback()` - 8 edges
3. `Carrosséis @dann.tech: CLAUDE.md` - 8 edges
4. `steps` - 8 edges
5. `main()` - 7 edges
6. `pdf_html()` - 7 edges
7. `renderizar()` - 7 edges
8. `Falta (só você pode fazer: envolve login e tokens)` - 7 edges
9. `esperar_url()` - 6 edges
10. `formatar()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `renderizar()`  [EXTRACTED]
  render.py → render.py  _Bridges community 1 → community 2_

## Import Cycles
- None detected.

## Communities (10 total, 2 thin omitted)

### Community 0 - "webhook.py"
Cohesion: 0.15
Nodes (12): _botoes(), _enviar(), _fila(), _limpar_token(), _meu_id(), _normalizar(), _pdf_url(), _post_por_id() (+4 more)

### Community 1 - "render.py"
Cohesion: 0.27
Nodes (6): avatar_html(), final_html(), formatar(), pdf_html(), renderizar(), slide_html()

### Community 2 - "publish.py"
Cohesion: 0.23
Nodes (6): chamar(), esperar_pronto(), esperar_url(), _limpar_token(), main(), main()

### Community 3 - "postar.yml"
Cohesion: 0.17
Nodes (11): concurrency, jobs, postar, name, on, schedule, workflow_dispatch, permissions (+3 more)

### Community 4 - "steps"
Cohesion: 0.17
Nodes (12): IG_ACCESS_TOKEN, IG_USER_ID, IMAGE_BASE_URL, steps, env, id, if, name (+4 more)

### Community 5 - "Carrosséis @dann.tech: CLAUDE.md"
Cohesion: 0.22
Nodes (8): Arquivos, Carrosséis @dann.tech: CLAUDE.md, Comandos, Economia de tokens (obrigatório), Estilo do texto (referência: carrosséis "estilo post do X"), Formato de um carrossel (`fila.json`, array), Legenda com SEO de Instagram (obrigatório), Regras de segurança

### Community 6 - "Falta (só você pode fazer: envolve login e tokens)"
Cohesion: 0.18
Nodes (10): 1. Instagram, 2. App na Meta, 3. Colar os segredos, 4. Webhook (bot de DM), 5. Primeiro post, 6. Liberar o bot para todo mundo, Avisos, Falta (só você pode fazer: envolve login e tokens) (+2 more)

### Community 9 - "steps"
Cohesion: 0.13
Nodes (14): IG_ACCESS_TOKEN, IG_USER_ID, jobs, whoami, name, on, workflow_dispatch, env (+6 more)

## Knowledge Gaps
- **1 isolated node(s):** `dann-tech-dm-bot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 60 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `steps` connect `steps` to `postar.yml`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **What connects `dann-tech-dm-bot` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Why does `handler` connect `handler` to `webhook.py`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Why does `postar` connect `postar.yml` to `steps`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
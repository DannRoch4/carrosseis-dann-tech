# Graph Report - botato rede social  (2026-11-28)

## Corpus Check
- 9 files · ~3,081 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 98 nodes · 149 edges · 9 communities (7 shown, 2 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `71624e25`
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

## God Nodes (most connected - your core abstractions)
1. `tratar_comentario()` - 9 edges
2. `tratar_postback()` - 8 edges
3. `steps` - 8 edges
4. `Carrosséis @dann.tech: CLAUDE.md` - 7 edges
5. `Falta (só você pode fazer: envolve login e tokens)` - 7 edges
6. `pdf_html()` - 7 edges
7. `esperar_url()` - 6 edges
8. `main()` - 6 edges
9. `renderizar()` - 6 edges
10. `_req()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `json`  [EXTRACTED]
  publish.py →   _Bridges community 2 → community 1_

## Import Cycles
- None detected.

## Communities (9 total, 2 thin omitted)

### Community 0 - "webhook.py"
Cohesion: 0.20
Nodes (11): _botao_ja_sigo(), _botoes(), _enviar(), _fila(), _meu_id(), _normalizar(), _pdf_url(), _post_por_id() (+3 more)

### Community 1 - "render.py"
Cohesion: 0.24
Nodes (6): avatar_html(), formatar(), main(), pdf_html(), renderizar(), slide_html()

### Community 2 - "publish.py"
Cohesion: 0.31
Nodes (4): chamar(), esperar_pronto(), esperar_url(), main()

### Community 3 - "postar.yml"
Cohesion: 0.17
Nodes (11): concurrency, jobs, postar, name, on, schedule, workflow_dispatch, permissions (+3 more)

### Community 4 - "steps"
Cohesion: 0.17
Nodes (12): IG_ACCESS_TOKEN, IG_USER_ID, IMAGE_BASE_URL, steps, env, id, if, name (+4 more)

### Community 5 - "Carrosséis @dann.tech: CLAUDE.md"
Cohesion: 0.25
Nodes (7): Arquivos, Carrosséis @dann.tech: CLAUDE.md, Comandos, Economia de tokens (obrigatório), Estilo do texto (referência: carrosséis "estilo post do X"), Formato de um carrossel (`fila.json`, array), Regras de segurança

### Community 6 - "Falta (só você pode fazer: envolve login e tokens)"
Cohesion: 0.18
Nodes (10): 1. Instagram, 2. App na Meta, 3. Colar os segredos, 4. Webhook (bot de DM), 5. Primeiro post, 6. Liberar o bot para todo mundo, Avisos, Falta (só você pode fazer: envolve login e tokens) (+2 more)

## Knowledge Gaps
- **1 isolated node(s):** `dann-tech-dm-bot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 47 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `steps` connect `steps` to `postar.yml`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **What connects `dann-tech-dm-bot` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Why does `handler` connect `handler` to `webhook.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Why does `postar` connect `postar.yml` to `steps`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
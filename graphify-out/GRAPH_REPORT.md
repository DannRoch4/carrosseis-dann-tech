# Graph Report - botato rede social  (2026-11-28)

## Corpus Check
- 8 files · ~3,143 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 1 file(s) not represented in the graph (top: (none) 1)

## Summary
- 92 nodes · 144 edges · 8 communities (7 shown, 1 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- webhook.py
- render.py
- publish.py
- postar.yml
- steps
- Carrosséis @dann.tech: CLAUDE.md
- Setup (uma vez só)
- handler

## God Nodes (most connected - your core abstractions)
1. `tratar_comentario()` - 8 edges
2. `tratar_postback()` - 8 edges
3. `steps` - 8 edges
4. `pdf_html()` - 7 edges
5. `Carrosséis @dann.tech: CLAUDE.md` - 7 edges
6. `renderizar()` - 6 edges
7. `Setup (uma vez só)` - 6 edges
8. `esperar_url()` - 6 edges
9. `main()` - 6 edges
10. `formatar()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `renderizar()` --calls--> `sys`  [EXTRACTED]
  render.py →   _Bridges community 1 → community 2_
- `main()` --calls--> `json`  [EXTRACTED]
  render.py →   _Bridges community 1 → community 0_
- `main()` --calls--> `json`  [EXTRACTED]
  publish.py →   _Bridges community 2 → community 0_

## Import Cycles
- None detected.

## Communities (8 total, 1 thin omitted)

### Community 0 - "webhook.py"
Cohesion: 0.20
Nodes (10): _botao_ja_sigo(), _botoes(), _enviar(), _fila(), _normalizar(), _pdf_url(), _post_por_id(), _req() (+2 more)

### Community 1 - "render.py"
Cohesion: 0.25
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

### Community 6 - "Setup (uma vez só)"
Cohesion: 0.29
Nodes (6): 1. Instagram, 2. App na Meta (gera o token), 3. GitHub (postagem automática), 4. Bot de DM (PDF só para quem segue), 5. Liberar o bot para qualquer pessoa (App Review), Setup (uma vez só)

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `steps` connect `steps` to `postar.yml`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Why does `handler` connect `handler` to `webhook.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Why does `postar` connect `postar.yml` to `steps`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
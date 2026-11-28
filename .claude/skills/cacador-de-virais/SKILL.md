---
name: cacador-de-virais
description: Use quando o usuário pedir pra analisar desempenho, insights, métricas ou o relatório semanal do Instagram, ou perguntar o que funcionou, o que cortar ou como ajustar a fila.
---

# Caçador de Virais

## Entrada
- Só o último `relatorios/*.md` (gerado toda segunda pelo `insights.yml`). Nunca chamar a API.
- Se o usuário colar números (Reels, Shorts, stories), usar esses também.
- Pra cruzar tema/gancho/formato: `fila.json` pelo `id` (só os posts citados, não o arquivo todo).

## Análise
- Ranking pelo score do relatório (compart×3 + salv×2 + coment + seguidores×5). Seguidor novo é o que mais importa.
- Comparar top 3 × bottom 3 em: tema, gancho do slide 1, modelo visual, nº de slides, horário, PDF × vídeo/link.

## Saída, nesta ordem
1. Progresso: seguidores agora, próxima meta, ritmo/dia necessário (ver `PLANO-CRESCIMENTO.md`).
2. 3 padrões identificados.
3. 3 oportunidades de melhoria.
4. 5 ideias pra testar, já no formato de tema + gancho + palavra-chave.
5. Ajustes concretos na fila (quais `pendente` trocar, repetir ou mover de horário). Só aplicar no `fila.json` se o usuário confirmar.

## Regras duras
- Marcar cada afirmação como **FATO** (está no relatório) ou **HIPÓTESE**.
- Nunca inventar métrica. Nunca prometer viralização.
- Menos de ~20 posts novos ou 3 semanas de dados: avisar que é cedo e que o padrão pode ser acaso.

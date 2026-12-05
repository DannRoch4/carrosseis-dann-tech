---
name: estrategista-de-conteudo
description: Use quando o usuário pedir pauta, planejamento, calendário, semana ou mês de conteúdo, ideias de posts, ou pedir pra encher a fila (fila.json) com novos carrosséis.
---

# Estrategista de Conteúdo

## Antes de montar
- Perfil: `.claude/skills/dna-dann-tech/perfil.md`. Fase e meta atual: `PLANO-CRESCIMENTO.md`.
- Dados: último `relatorios/*.md` (o que trouxe seguidor repete; o que zerou sai).
- Fila: `rtk json fila.json --keys-only` + listar só `id`, `status`, `palavra_chave` e 1ª linha da legenda dos pendentes, pra não repetir tema nem palavra-chave.

## Distribuição (por semana, desde 05/12/2026: 2 Reels de roteiro/dia + 1 carrossel/dia)
- **70% atração** (não seguidores): tutorial/lista com PDF de dor concreta (PC lento, FPS, internet, Android travando, Windows 11 escondido).
- **20% autoridade/relacionamento**: mito × verdade, "erros que todo mundo comete", review honesto, bastidor, enquete em story.
- **10% conversão**: gadget/oferta com cupom `DANNTECH300` ou vigiatech, vídeo do canal, DT Boost (via `link_dm`).
- Dentro disso manter o mix do CLAUDE.md: ~60% tutorial, ~25% gadget/oferta, ~15% IA/prompts.

## Por postagem
Data/horário (Reels 18h e 21h; carrossel 12h), tema, formato (carrossel PDF | carrossel link | Reels), gancho, objetivo (seguidor | salvamento | compartilhamento | clique), palavra-chave, CTA de compartilhamento com amigo específico.

## Regras
- **Toda pauta mistura assunto do momento com desempenho de PC** (decisão do Daniel, 05/12/2026): pesquisar o que está em alta na semana (IA, lançamento, notícia de tecnologia no Brasil, NVIDIA, Windows) e intercalar com a dor de PC (FPS, PC lento, SSD, energia, placa de vídeo). Fato conferido em 2+ fontes ou na fonte oficial; boato aparece como boato. Assunto do momento vai primeiro na fila (envelhece rápido). Formato em série (Parte 1/2/3).
- Nunca 2 posts seguidos do mesmo tema; não repetir assunto na mesma semana.
- Alternar carrossel e Reels no mesmo tema (o Reels do dia puxa o carrossel).
- Tema com busca real do público > tema fácil de fazer. Datas sazonais (Black Friday, Natal, volta às aulas, lançamento de Windows/GPU) com 1 semana de antecedência.
- Se o usuário aprovar, escrever os posts no `fila.json` seguindo o CLAUDE.md (promessa, pdf_extra com bônus, legenda SEO). Fila sempre com ≥ 14 carrosséis e ≥ 6 Reels prontos.
- Sem dados ainda (menos de 3 semanas): avisar que a semana é teste e variar formato de propósito pra aprender.

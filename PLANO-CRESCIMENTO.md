# Plano de crescimento @dann.tech: 5k → 100k

Ponto de partida (relatório de 28/11/2026): **122 seguidores**, 13 posts, alcance perto de zero. O perfil ficou parado de 2022 até agora: pro algoritmo ele é praticamente novo. Quase todo seguidor novo vai vir de **não seguidores**, então a prioridade é compartilhamento e Reels, não curtida.

As datas são **metas de trabalho, não previsão**. A cada marco, o relatório semanal diz se estamos adiantados ou atrasados e o plano é ajustado (skill `cacador-de-virais`).

## Marcos
| Meta | Data alvo | Ritmo médio | Fase | O que destrava |
|---|---|---|---|---|
| **5k** | 30/04/2027 | ~32/dia | Base + Tração | Prova de formato: saber quais 3–5 temas trazem seguidor |
| **10k** | 31/07/2027 | ~55/dia | Escala | Reels virando motor principal; 1ª publi paga com kit de mídia |
| **15k** | 30/09/2027 | ~82/dia | Séries | Séries fixas reconhecíveis; collabs com perfis maiores |
| **20k** | 30/11/2027 | ~82/dia | Autoridade | Black Friday 2027 com vigiatech forte; parcerias recorrentes |
| **30k** | 29/02/2028 | ~110/dia | Multiplataforma | Mesmo conteúdo em TikTok, Threads e Facebook (já tem `threads.py` e `facebook.py`) |
| **50k** | 31/07/2028 | ~130/dia | Comunidade | Canal de transmissão, lives, produto próprio (DT Boost) com funil |
| **75k** | 31/12/2028 | ~165/dia | Marca | Quadros fixos, convidados, publis com marcas de PC/hardware |
| **100k** | 30/04/2029 | ~210/dia | Referência | Perfil de referência em Windows/PC no Brasil |

## 0 → 5k (dez/2026 a abr/2027)
- **Dez (122 → 700)**: ~~3 carrosséis/dia~~ → desde 05/12/2026 (127 seguidores, +5 em 7 dias, carrossel com 0 seguidor): **2 Reels de roteiro/dia (18h e 21h) com a voz clonada**, temas de desempenho de PC/Windows/NVIDIA em série; **1 carrossel/dia (12h)**; responder comentários na 1ª hora; medir seguidores por dia no relatório.
- **Jan–fev (700 → 2.000)**: dobrar os 5 formatos que mais trouxeram seguidor; 1–2 Reels/dia; 2 collabs/mês com perfis do mesmo tamanho.
- **Mar–abr (2.000 → 5.000)**: séries fixas ("Windows escondido", "FPS grátis", "Android que ninguém usa"), Reels em alta no nicho, sorteio com parceiro (vigiatech).
- Formatos que já provaram audiência no canal: ZIP/RAR no Android (44 mil views), FPS NVIDIA Alt+R (31 mil), voz do Waze (16 mil), 100% da internet (7,5 mil). Padrão: **truque rápido + resultado imediato**.

## 5k → 10k
- Reels > carrossel: 2 Reels/dia. Carrossel continua (3/dia) como gerador de salvamento e DM.
- **Reels automático pela API** com palavra-chave (o bot passa a responder no Reels também).
- Kit de mídia (seguidores, alcance médio, público) pra primeira publi paga com loja/marca do nicho.
- Collabs com perfis de 10–50k (post em collab aparece pros dois públicos).

## 10k → 20k
- 3–4 séries com nome e capa fixa, 1 episódio por semana cada. Série = gente volta pra ver a próxima.
- Responder comentário com Reels (vídeo-resposta) nas dúvidas mais repetidas.
- Pico sazonal: volta às aulas (notebook/PC barato), lançamento de GPU/Windows, Black Friday 2027.
- Medir conversão: quantos da DM viram inscrito no YouTube e clique no vigiatech/DT Boost.

## 20k → 50k
- Multiplataforma: cada Reels também no TikTok, YouTube Shorts e Facebook; carrossel no Threads e Facebook.
- Canal de transmissão no Instagram pros mais engajados (aviso de promoção e vídeo novo).
- Lives curtas mensais ("monto/otimizo seu PC ao vivo").
- Pensar em ajuda (editor de vídeo ou alguém pra responder comentários) quando o volume passar do que dá pra fazer sozinho.

## 50k → 100k
- Conteúdo com convidados (outros criadores de tech) e quadros maiores.
- Produto próprio no funil: DT Boost + PDFs premium; publis recorrentes com marcas de hardware.
- Manter o que funciona: o algoritmo empurra compartilhamento e tempo de tela, em qualquer tamanho de perfil.

## Regras que valem em todas as fases
- Ordem de prioridade: compartilhamento > salvamento > comentário > curtida.
- Palavra-chave de comentário em todo post; bot entrega PDF/link só pra quem segue.
- Regra de ouro: entregar sempre mais do que o post e exatamente o que foi prometido.
- Nunca comprar seguidor, nem usar "follow/unfollow" ou grupo de engajamento: derruba o alcance e suja os dados.

## Rotina do Dann (o que a automação não faz)
1. **Todo dia**: 1 Reels (Short do canal ou roteiro da skill `roteirista-de-reels`). Até o Reels entrar na automação, CTA = "comenta no carrossel de hoje" / "link na bio".
2. **1ª hora de cada post** (07h, 12h, 21h): responder comentários.
3. **Stories**: o story automático + 1 enquete ou caixinha ("qual o seu PC?").
4. **Segunda**: abrir o Claude aqui e pedir "analisa o relatório da semana" (skill `cacador-de-virais`) e "monta a próxima semana" (skill `estrategista-de-conteudo`).
5. **Collab**: 2 por mês com perfis do nicho.

## Skills do projeto (`.claude/skills/`)
Carregam sozinhas quando o pedido bate com a descrição. Base: material "5 skills de conteúdo" adaptado ao Dann Tech.
| Skill | Peça assim |
|---|---|
| `dna-dann-tech` | (automática em todo texto que vai ao ar) |
| `cacador-de-virais` | "analisa o relatório da semana" |
| `fabrica-de-ganchos` | "me dá ganchos pra post sobre X" |
| `roteirista-de-reels` | "roteiro de Reels sobre X" / "transforma o post 004 em Reels" |
| `estrategista-de-conteudo` | "monta a semana que vem" / "enche a fila de janeiro" |

## Próximos passos técnicos
- Reels automático pela API com palavra-chave.
- Calendário de janeiro gerado a partir do relatório de dezembro.
- Ajustar horários pelo pico dos seguidores quando houver dados.

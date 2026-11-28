# Plano 5k seguidores: @dann.tech

Ponto de partida (relatório de 28/11/2026): **122 seguidores**, 13 posts, alcance perto de zero. O perfil ficou parado de 2022 até agora: para o algoritmo ele é praticamente novo. Para chegar a 5k são uns 4.900 seguidores novos, quase todos vindos de **não seguidores**. Por isso a prioridade é compartilhamento e Reels, não curtida.

## Diagnóstico
- **Ponto forte escondido:** os Shorts do canal já mostraram o que dá audiência no nicho: *extrair ZIP/RAR no Android* (44 mil views), *contador de FPS NVIDIA Alt+R* (31 mil), *voz do Waze* (16 mil), *100% da internet* (7,5 mil). Padrão: **truque rápido + resultado imediato**.
- **Ponto fraco:** carrossel sozinho quase não chega a quem não segue a conta. Sem Reels a meta não sai.
- **Vantagem:** o bot de DM transforma cada comentário em conversa, o que é sinal forte pro algoritmo, e manda tráfego pro YouTube e pro vigiatech.

## Fases
| Fase | Período | Meta | Foco |
|---|---|---|---|
| 1. Base | dez/2026 | 122 → 700 | 3 carrosséis/dia (fila pronta), 1 Reels/dia, responder comentários na 1ª hora |
| 2. Tração | jan–fev/2027 | 700 → 2.000 | Dobrar os 5 formatos que mais trouxeram seguidores (relatório semanal), 1–2 Reels/dia, collabs |
| 3. Escala | mar–abr/2027 | 2.000 → 5.000 | Séries fixas, Reels em alta no nicho, lives curtas, sorteio com parceiro |

Ritmo necessário: uns **40 seguidores por dia** em média, começando baixo e acelerando.

## O que está programado (dezembro)
- **103 posts pendentes**: até 31/12, mais 1 post em 01/01 às 07h (a fila andou 1 horário porque entrou o post do vigiatech hoje).
- **Todo dia tem 1 vídeo do canal** entregue por botão na DM (31 vídeos) e **2 posts criados**, com estilos diferentes: lista, checklist, "erros que todo mundo comete", passo a passo, mito e verdade.
- Temas: Windows, NVIDIA/PC gamer, Android, IA, GitHub (apps open source), gadgets, vigiatech (Black Friday hoje e Natal dia 23) e assuntos em alta (bug do driver NVIDIA que grava no SSD, Windows 11 26H2, Cloud Rebuild, fim do suporte do Windows 10, Mega da Virada).
- Datas especiais: presentes de Natal (15/12), amigo secreto (20/12), celular e PC novos (24/12), transferir dados e vender o celular antigo (25 a 27/12), metas 2027 e manutenção (30 e 31/12).

## Regras que garantem a entrega
- Palavra-chave única por post, sem acento. O bot ignora acento e caixa e só responde no post certo (compara o `media_id`).
- Post com PDF: `promessa` = nº de itens. O `render.py` recusa gerar se o PDF tiver menos itens do que o prometido. Todo PDF tem 5 bônus que não estão no post.
- Post com vídeo/link: a legenda promete "o vídeo com o passo a passo" ou "o link das ofertas", e o bot agora diz exatamente isso no direct (antes dizia "PDF" pra tudo).
- Slides de vídeo só afirmam o que está no título ou na descrição do vídeo.

## Rotina do Dann (o que a automação não faz)
1. **Todo dia: postar 1 Reels** com o Short do canal (de preferência o mesmo tema do vídeo do dia). Legenda no padrão SEO: 1ª linha com o termo de busca, CTA, 3–5 hashtags. Atenção: o bot só responde palavra-chave em post da fila, então no Reels use o CTA "link na bio / comenta no carrossel de hoje" até o Reels entrar na automação.
2. **Na 1ª hora de cada post**: responder comentários (07h, 12h, 21h).
3. **Stories diários**: o story automático + 1 enquete ou caixinha ("qual o seu PC?"). Story gera resposta, e resposta aumenta o alcance.
4. **Segunda**: ler o `relatorios/*.md` novo e me pedir pra ajustar a fila: repetir o que trouxe seguidor e cortar o que não trouxe.
5. **Collab**: 2 por mês com perfis do nicho do mesmo tamanho (post em collab aparece pros dois públicos).

## Próximos passos técnicos sugeridos
- Reels automático pela API (os Shorts do canal viram Reels com palavra-chave e o bot responde).
- Calendário de janeiro gerado a partir do relatório de insights de dezembro.
- Ajustar os horários pelo pico de seguidores quando o relatório tiver dados suficientes.

# Carrosséis @dann.tech: CLAUDE.md

Pipeline grátis: `fila.json` → `render.py` (JPEG 1080x1350 + PDF) → GitHub Actions posta via API oficial do Instagram → `dm-bot` manda PDF por DM a quem comenta a palavra-chave e segue o perfil.

## Economia de tokens (obrigatório)
- **caveman**: plugin já ativo via hook. Respostas curtas, em português com acentos.
- **rtk**: já filtra a saída do shell via hook (`rtk hook claude`). Não prefixar comandos. Usar `rtk bypass <cmd>` só se a saída vier inútil. Para JSON grande: `rtk json fila.json --keys-only`.
- Mapa do código: **graphify**. Antes de abrir arquivo, consultar `graphify-out/GRAPH_REPORT.md` ou `graphify query "<pergunta>"` / `graphify explain "<símbolo>"`. Após mudar código, rodar `graphify update .`.
- **Criar carrossel = só editar `fila.json`.** Não ler `render.py`, `publish.py`, `dm-bot/` nem os workflows para isso.
- Não abrir imagens de `saida/` sem o usuário pedir (cada imagem custa muitos tokens).
- Não reler arquivo recém-editado.

## Formato de um carrossel (`fila.json`, array)
```json
{"id":"002","status":"pendente","palavra_chave":"PALAVRA",
 "legenda":"Comenta \"PALAVRA\" e eu te mando no direct.\n\n...\n\n#tag",
 "rodape":"Comenta ==\"PALAVRA\"== pra receber o PDF completo.",
 "slides":[{"texto":"gancho..."},{"titulo":"1/ ...","texto":"..."}]}
```
- `id` sequencial com 3 dígitos. `status`: `pendente` | `postado` (o workflow preenche `media_id` e `postado_em`; nunca editar à mão).
- 1 a 9 slides de conteúdo. Slide 1 sem `rodape` (automático). Slides 2+ recebem o `rodape`.
- **Último slide é automático** (`config.json` → `slide_final` + `links_pdf[].texto_slide`): pede pra seguir e compartilhar + YouTube Dann Tech, vigiatech (promoções) e DT Boost (programa Windows). Nunca escrever esse slide no `fila.json`.
- PDF (enviado pelo bot de DM) = todos os slides + página de links clicáveis com URL escondida.
- Para entregar um link (ex.: vídeo do YouTube) no lugar do PDF: `"link_dm":{"url":"...","botao":"Assistir vídeo","texto":"Pronto... cupom X"}` (botão ≤ 20 caracteres).
- Marcação: linha em branco = parágrafo; `**negrito**`; `==destaque laranja==`.
- Fonte encolhe sozinha se o texto não couber, mas manter ≤ 280 caracteres por slide.

## Estilo do texto (referência: carrosséis "estilo post do X")
- Slide 1: gancho curto e direto, 2–4 frases curtas, termina com `Aqui estão os N ...:`.
- Slides 2+: `titulo` = `N/ Ação curta`; `texto` = 1–3 frases práticas.
- Tom: 2ª pessoa, informal ("pra", "você"), sem emoji nos slides.
- Nicho: Windows, NVIDIA, Android, PC, IA. Fatos técnicos precisam estar corretos.

## Legenda com SEO de Instagram (obrigatório)
O Instagram indexa a legenda na busca: escrever pra quem pesquisa, não só pra quem segue.
1. **1ª linha (≤125 caracteres, aparece antes do "mais")**: palavra-chave de busca + benefício + curiosidade. Ex.: `Atalhos do Windows que economizam horas: 5 truques que quase ninguém conhece 👇`.
2. **2º parágrafo**: CTA da palavra-chave → `Comenta "PALAVRA" que eu te mando o PDF completo no direct.`
3. **Resumo em lista** (1 linha por item, com termos que as pessoas buscam: "Windows 11", "PC lento", "NVIDIA", "Android"…).
4. **CTA de salvar + compartilhar**: `Salva pra não esquecer e compartilha com aquele amigo que...`.
5. **Linha do canal**: `Mais dicas de Windows, PC e Android no canal Dann Tech no YouTube.`
6. **3–5 hashtags** no fim, de nicho e em português (ex.: `#windows #windows11 #dicasdewindows`). Nada de hashtag genérica (#viral, #fyp) nem mais de 5.
- Palavra-chave principal aparece na 1ª linha, no resumo e em 1 hashtag. Sem enrolação; frases curtas.
- Gancho do slide 1 e 1ª linha da legenda prometem a mesma coisa (coerência = retenção).

## Comandos
- Gerar preview local: `python render.py 002` → `saida/002/`.
- Testar publicação sem postar: `python publish.py 002 --dry-run` (precisa de `IMAGE_BASE_URL`).
- Postar agora: GitHub → Actions → "Postar carrossel" → Run workflow. Automático todo dia 19h (Brasília), 1 pendente por vez.

## Arquivos
- `config.json`: nome, @, avatar (`assets/avatar.jpg`), cores, fonte, `links_pdf` (botões da última página do PDF: YouTube, Insta, vigiatech, DT Boost).
- `render.py`: HTML + Playwright → JPEG + PDF.
- `publish.py`: Graph API via `graph.facebook.com` (login unificado, token de usuário do sistema, não expira; precisa `IG_USER_ID`), carrossel até 10 imagens.
- `.github/workflows/postar.yml`: cron diário. `descobrir-id.yml`: mostra o IG_USER_ID. `renovar-token.yml`: só manual (token atual não expira).
- `dm-bot/api/webhook.py` (+ `pyproject.toml` com entrypoint): webhook em https://dann-tech-dm-bot.vercel.app/api/webhook (comentário → DM com botão → checa `is_user_follow_business` → link do PDF).
- `SETUP.md`: passo a passo de configuração (só ler se o usuário pedir ajuda no setup).

## Regras de segurança
- Nunca escrever token, app secret ou PAT em arquivo do repo. Só em GitHub Secrets / env da Vercel.
- O repo é público (o Instagram baixa as imagens do raw do GitHub): nada privado aqui.
- Nunca publicar, apagar post ou mandar DM manualmente sem o usuário confirmar.

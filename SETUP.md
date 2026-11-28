# Setup

## Já feito
- Repo público: https://github.com/DannRoch4/carrosseis-dann-tech (Actions com permissão de escrita).
- Bot de DM na Vercel: https://dann-tech-dm-bot.vercel.app/api/webhook
  - Env já criadas: `VERIFY_TOKEN` (valor em `.env.local`, fora do git), `REPO_RAW_URL`, `PERFIL`.
- Secrets no GitHub: `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`.

## Falta (só você pode fazer: envolve login e tokens)

### 1. Instagram
App do Instagram → **Configurações → Mensagens e respostas a stories → Ferramentas conectadas → Permitir acesso às mensagens** = ligado.

### 2. App na Meta
1. https://developers.facebook.com/apps → **Criar app** → caso de uso **Gerenciar mensagens e conteúdo no Instagram**.
2. **Configuração da API com login do Instagram → Gerar tokens de acesso** → adicionar @dann.tech → copiar o token.
3. Permissões: `instagram_business_basic`, `instagram_business_content_publish`, `instagram_business_manage_comments`, `instagram_business_manage_messages`.
4. Copiar o **Instagram app secret** (mesma tela, "Configurações de negócios do Instagram").

### 3. Colar os segredos
GitHub → repo → **Settings → Secrets and variables → Actions → New repository secret**:
- `IG_ACCESS_TOKEN`: token do passo 2.
- `GH_PAT`: https://github.com/settings/personal-access-tokens/new → só este repo → permissão **Secrets: Read and write**.
- `VERCEL_TOKEN` (opcional, renova o token no bot): https://vercel.com/account/tokens.

Vercel → projeto `dann-tech-dm-bot` → **Settings → Environment Variables** (Production):
- `IG_ACCESS_TOKEN`: mesmo token.
- `APP_SECRET`: Instagram app secret.
Depois: **Deployments → ⋯ → Redeploy**.

### 4. Webhook (bot de DM)
App da Meta → **Configuração da API com login do Instagram → Configurar webhooks**:
- Callback URL: `https://dann-tech-dm-bot.vercel.app/api/webhook`
- Verify token: valor de `VERIFY_TOKEN` em `.env.local`
- Assinar: `comments`, `messages`, `messaging_postbacks`.

### 5. Primeiro post
GitHub → **Actions → Postar carrossel → Run workflow**. Depois disso, roda sozinho todo dia às 19h (Brasília).

### 6. Liberar o bot para todo mundo
Em modo Desenvolvimento, o bot só responde contas com função no app. Para qualquer seguidor: **Revisão do app → acesso avançado** para `instagram_business_manage_comments` e `instagram_business_manage_messages` (grátis; pede política de privacidade e vídeo do fluxo).

## Avisos
- O GitHub desliga workflows agendados após 60 dias sem commit em repo público. Se a fila esvaziar, reative em **Actions**.

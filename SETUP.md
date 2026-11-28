# Setup (uma vez só)

Tudo grátis. Ordem importa.

## 1. Instagram
- A conta @dann.tech já é Profissional (Criador). Ok.
- No app do Instagram: **Configurações → Mensagens e respostas a stories → Ferramentas conectadas → Permitir acesso às mensagens** = ligado. Sem isso o bot de DM não funciona.

## 2. App na Meta (gera o token)
1. Acesse https://developers.facebook.com → **Meus apps → Criar app**.
2. Caso de uso: **Gerenciar mensagens e conteúdo no Instagram** (Instagram API com login do Instagram).
3. Em **Configuração da API com login do Instagram**: adicione a conta @dann.tech e clique em **Gerar token**. Esse token dura 60 dias (o workflow renova sozinho).
4. Permissões que precisam estar marcadas:
   `instagram_business_basic`, `instagram_business_content_publish`,
   `instagram_business_manage_comments`, `instagram_business_manage_messages`.
5. Anote também o **Instagram app secret** (Configurações do app). Ele é usado no bot de DM.
6. Descubra o seu `IG_USER_ID` (PowerShell):
   ```powershell
   $env:IG_ACCESS_TOKEN="COLE_O_TOKEN"; python publish.py --whoami
   ```

## 3. GitHub (postagem automática)
1. Crie um repositório **público** (ex.: `carrosseis-dann-tech`) e faça push desta pasta.
2. **Settings → Actions → General → Workflow permissions → Read and write**.
3. **Settings → Secrets and variables → Actions → New secret**:
   - `IG_ACCESS_TOKEN`: o token do passo 2.
   - `IG_USER_ID`: o id do `--whoami`.
   - `GH_PAT`: token fine-grained do GitHub (só este repo, permissão **Secrets: Read and write**). Usado para renovar o token.
4. Coloque a sua foto em `assets/avatar.jpg` (quadrada).
5. Teste: **Actions → Postar carrossel → Run workflow**.
6. Atenção: o GitHub desliga workflows agendados de repo público após 60 dias sem commit. Se a fila ficar vazia por muito tempo, reative em **Actions**.

## 4. Bot de DM (PDF só para quem segue)
1. Deploy na Vercel (plano Hobby grátis, uso pessoal/não comercial):
   ```powershell
   cd dm-bot; vercel --prod
   ```
2. Na Vercel, em **Settings → Environment Variables**, crie:
   `VERIFY_TOKEN` (invente um texto), `APP_SECRET`, `IG_ACCESS_TOKEN`, `IG_USER_ID`,
   `REPO_RAW_URL` = `https://raw.githubusercontent.com/SEU_USUARIO/SEU_REPO/main`, `PERFIL` = `dann.tech`.
   Depois rode `vercel --prod` de novo para aplicar.
3. No app da Meta, em **Webhooks**: Callback URL = `https://SEU-PROJETO.vercel.app/api/webhook`, Verify token = o mesmo `VERIFY_TOKEN`. Assine os campos `comments`, `messages` e `messaging_postbacks`.
4. Para o workflow renovar o token na Vercel também, crie os secrets no GitHub: `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` (os dois ids ficam em `dm-bot/.vercel/project.json` depois do primeiro deploy).

## 5. Liberar o bot para qualquer pessoa (App Review)
- Enquanto o app está em modo **Desenvolvimento**, o bot só responde contas com função no app (você e testadores).
- Para responder qualquer seguidor: **Revisão do app → solicitar acesso avançado** para `instagram_business_manage_comments` e `instagram_business_manage_messages`. É grátis, mas pede URL de política de privacidade, vídeo mostrando o fluxo e pode levar alguns dias.
- A postagem automática (`content_publish`) na sua própria conta funciona sem revisão.

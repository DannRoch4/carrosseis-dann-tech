"""Bot de DM: comentou a palavra-chave -> recebe DM -> se seguir @, recebe o PDF.

Fluxo:
  1. Webhook "comments": comentário com a palavra-chave de um post da fila.json
     -> responde o comentário em público e manda DM (private reply) com botão "Já sigo".
  2. Webhook "messaging_postbacks": pessoa toca no botão
     -> checa is_user_follow_business
     -> segue: manda link do PDF | não segue: pede pra seguir e tocar de novo.

Variáveis de ambiente (Vercel):
  VERIFY_TOKEN      texto qualquer, igual ao configurado no painel da Meta
  APP_SECRET        "Instagram app secret" do app na Meta (valida a assinatura)
  IG_ACCESS_TOKEN   mesmo token usado no GitHub
  IG_USER_ID        opcional; se vazio, descobre pelo token
  REPO_RAW_URL      https://raw.githubusercontent.com/USUARIO/REPO/main
  PERFIL            dann.tech
"""
import difflib
import hashlib
import hmac
import json
import os
import random
import time
import unicodedata
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler

try:  # o Vercel importa como api.webhook; local, como webhook
    from api import yt
except ImportError:
    import yt

def _limpar_token(v: str) -> str:
    """Tolera valor colado como 'IG_ACCESS_TOKEN=...', com aspas ou espaços."""
    v = v.strip().strip('"').strip("'")
    if "=" in v[:20] and v.split("=", 1)[0].isupper():
        v = v.split("=", 1)[1]
    return v.strip().strip('"').strip("'")


os.environ["IG_ACCESS_TOKEN"] = _limpar_token(os.environ.get("IG_ACCESS_TOKEN", ""))
HOST = os.environ.get("GRAPH_HOST") or (  # token "IG..." = login do Instagram; senão login unificado/Facebook
    "graph.instagram.com" if os.environ.get("IG_ACCESS_TOKEN", "").startswith("IG") else "graph.facebook.com")
API = f"https://{HOST}/{os.environ.get('GRAPH_VERSION', 'v23.0')}"
PERFIL = os.environ.get("PERFIL", "dann.tech")
YOUTUBE_URL = os.environ.get("YOUTUBE_URL") or \
    "https://www.youtube.com/channel/UCDdaJ7XIoqfCI-aYctIG4Qw/?sub_confirmation=1"


def _req(metodo: str, caminho: str, corpo: dict | None = None, params: dict | None = None,
         token: str | None = None) -> dict:
    url = f"{API}/{caminho}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    dados = json.dumps(corpo).encode() if corpo is not None else None
    r = urllib.request.Request(url, data=dados, method=metodo, headers={
        "Authorization": f"Bearer {token or os.environ['IG_ACCESS_TOKEN']}",
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("Erro API", caminho, e.read().decode(errors="replace"))
        return {}


_MEU_ID: str | None = None


def _meu_id() -> str:
    global _MEU_ID
    if not _MEU_ID:
        _MEU_ID = os.environ.get("IG_USER_ID") or str(_req("GET", "me", params={"fields": "user_id"}).get("user_id", ""))
    return _MEU_ID


_TOKEN_PAGINA: str | None = None


def _token_pagina() -> str:
    """Token da Página ligada ao IG do bot (a API de perfil do usuário exige token de Página)."""
    global _TOKEN_PAGINA
    if not _TOKEN_PAGINA:  # falha não fica guardada: tenta de novo na próxima
        _TOKEN_PAGINA = ""
        contas = _req("GET", "me/accounts", params={"fields": "access_token,instagram_business_account"})
        for p in contas.get("data", []):
            if str((p.get("instagram_business_account") or {}).get("id", "")) == _meu_id():
                _TOKEN_PAGINA = p.get("access_token", "")
                break
    return _TOKEN_PAGINA


def _perfil(usuario: str) -> dict:
    campos = {"fields": "username,is_user_follow_business"}
    perfil = _req("GET", usuario, params=campos)
    if not perfil and HOST == "graph.facebook.com" and _token_pagina():
        perfil = _req("GET", usuario, params=campos, token=_token_pagina())
    return perfil


def _normalizar(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return "".join(c for c in s.upper() if c.isalnum() or c.isspace())


_LIGACAO = {"DE", "DO", "DA", "O", "A"}


def _tem_chave(chave: str, texto: str, tolerante: bool = False) -> bool:
    """Aceita a chave separada ("modo jogo", "modo de jogo") e, se tolerante, com erro de digitação."""
    chave = "".join(_normalizar(chave).split())
    if not chave:
        return False
    palavras = _normalizar(texto).split()
    for lista in (palavras, [p for p in palavras if p not in _LIGACAO]):
        for i in range(len(lista)):
            for n in range(1, 5):
                junto = "".join(lista[i:i + n])
                if junto == chave:
                    return True
                if tolerante and len(chave) >= 6 and difflib.SequenceMatcher(None, junto, chave).ratio() >= 0.85:
                    return True
    return False


def _baixar(url: str) -> list:
    for tentativa in range(2):
        try:
            with urllib.request.urlopen(url, timeout=8) as r:
                return json.loads(r.read())
        except Exception:
            if tentativa:
                raise
            time.sleep(0.5)
    return []


def _fila() -> list:
    base = os.environ["REPO_RAW_URL"].rstrip("/")
    posts = _baixar(base + "/fila.json")
    try:  # Reels (reels.json): entregam o mesmo que o post do fila.json em "entrega"
        posts += [x for x in _baixar(base + "/reels.json") if x.get("media_id")]
    except Exception as e:
        print("reels.json indisponível:", repr(e))
    return posts


def _post_por_id(post_id: str) -> dict | None:
    return next((p for p in _fila() if p["id"] == post_id), None)


def _pdf_url(post_id: str) -> str:
    # Posts novos: PDF na release do mês (pdf_url gravado pelo workflow). Antigos: saida/ no main.
    url = (_post_por_id(post_id) or {}).get("pdf_url")
    return url or f"{os.environ['REPO_RAW_URL'].rstrip('/')}/saida/{post_id}/{post_id}.pdf"


def _enviar(destino: dict, mensagem: dict) -> bool:
    """True só se a API aceitou a mensagem."""
    corpo = {"recipient": destino, "message": mensagem}
    r = _req("POST", f"{_meu_id()}/messages", corpo)
    if not r and HOST == "graph.facebook.com" and _token_pagina():
        r = _req("POST", f"{_meu_id()}/messages", corpo, token=_token_pagina())
    return bool(r)


def _segue(usuario: str) -> bool | None:
    """True/False = resposta da API; None = não deu pra conferir. Confere 2x: quem acabou de seguir demora a constar."""
    segue = None
    for tentativa in range(2):
        valor = _perfil(usuario).get("is_user_follow_business")
        if valor:
            return True
        if valor is not None:
            segue = False
        if not tentativa:
            time.sleep(2)
    return segue


def _ja_respondi(comentario_id: str) -> bool:
    """A Meta pode reenviar o mesmo evento: não responder duas vezes."""
    r = _req("GET", f"{comentario_id}/replies", params={"fields": "from,username"})
    return any((x.get("from") or {}).get("id") == _meu_id() or x.get("username") == PERFIL for x in r.get("data", []))


def _rapida(texto: str, titulo: str, payload: str) -> dict:
    """Texto + resposta rápida. Funciona pra quem ainda não segue (template com botão é bloqueado)."""
    return {"text": texto, "quick_replies": [{"content_type": "text", "title": titulo, "payload": payload}]}


def _botoes(texto: str, botoes: list) -> dict:
    return {"attachment": {"type": "template", "payload": {
        "template_type": "button", "text": texto, "buttons": botoes}}}


def tratar_comentario(v: dict):
    autor = v.get("from", {})
    if autor.get("id") == _meu_id():
        return  # comentário meu
    texto = _normalizar(v.get("text", ""))
    media_id = v.get("media", {}).get("id")
    for post in _fila():
        chave = post.get("palavra_chave")
        if not chave or post.get("media_id") != media_id:
            continue
        if _normalizar(chave) in texto or _tem_chave(chave, v.get("text", ""), tolerante=True):
            if _ja_respondi(v["id"]):
                print("Comentário já respondido", v["id"])
                return
            if post.get("entrega"):  # Reels: entrega o post do fila.json ligado a ele
                post = _post_por_id(post["entrega"]) or post
            link = post.get("link_dm") or {}
            urls = [b.get("url", "") for b in (link.get("botoes") or [link])]
            oque = ("o vídeo" if any("youtu" in u for u in urls) else "o link") if link else "o PDF completo"
            foi = _enviar({"comment_id": v["id"]}, _rapida(
                f"Opa, curtiu o conteúdo? 🙌 Toca no botão aqui embaixo que eu já te mando {oque}!",
                "Me envie", f"PDF:{post['id']}"))
            # Só diz que mandou se a DM saiu; senão a pessoa pede a palavra no direct (tratar_dm entrega)
            aviso = "Te chamei no direct 📩 Se não aparecer, olha em Solicitações" if foi else \
                f"Me manda \"{chave}\" no direct que eu te envio na hora 📩"
            # Resposta dentro de uma thread vai no comentário principal
            ok = _req("POST", f"{v['id']}/replies", {"message": aviso}) or (
                v.get("parent_id") and _req("POST", f"{v['parent_id']}/replies", {"message": aviso}))
            print("Comentário", v["id"], post["id"], "DM:", foi, "resposta pública:", bool(ok))
            return
        if not v.get("parent_id"):  # só comentário principal, nunca resposta em thread
            resposta = _resposta_por_regra(v.get("text", ""), texto)
            if resposta:
                _req("POST", f"{v['id']}/replies", {"message": resposta})
                print("Resposta automática", post["id"], resposta[:30])
                return
        print("Comentário sem palavra-chave", v.get("id"), post["id"])
        return
    print("Comentário em post fora da fila", v.get("id"), "media", media_id)


# Respostas automáticas pra comentário sem palavra-chave. Só texto fixo (grátis, sem IA).
# Dúvida (com "?") e qualquer coisa fora das regras ficam sem resposta: o dono responde.
_NAO_RECEBI = ("NAO RECEBI", "NAO CHEGOU", "NAO VEIO", "CADE O PDF", "CADE O LINK", "NAO MANDOU", "NADA AINDA")
_GOSTEI = ("FUNCIONOU", "DEU CERTO", "VALEU", "OBRIGADO", "OBRIGADA", "BRIGADO", "SALVOU", "AJUDOU",
           "MUITO BOM", "MUITO UTIL", "TOP", "SHOW", "SENSACIONAL", "MASSA", "PERFEITO")
_RESPOSTAS = {
    "nao_recebi": [
        "Te mandei no direct! Se não apareceu, me segue e toca em \"Me envie\" lá na conversa 📩",
        "Já tá no seu direct! Abre a conversa e toca em \"Me envie\" 😉",
    ],
    "marcou": [
        "Manda pra ele comentar a palavra do post que eu mando o PDF pra ele também 😉",
        "Boa! Se ele comentar a palavra do post, recebe o PDF no direct também 📩",
    ],
    "gostei": [
        "Aí sim! Valeu demais 🙌 Compartilha com aquele amigo que precisa disso também",
        "Que bom que ajudou! Conta aqui depois se melhorou aí 🙌",
        "Valeu! Salva o post que amanhã tem mais 😉",
    ],
}


def _resposta_por_regra(bruto: str, texto: str) -> str:
    if "?" in bruto:
        return ""
    if any(f in texto for f in _NAO_RECEBI):
        grupo = "nao_recebi"
    elif "@" in bruto and len(texto.split()) <= 6:
        grupo = "marcou"
    elif any(f in texto.split() or (" " in f and f in texto) for f in _GOSTEI):
        grupo = "gostei"
    else:
        return ""
    return random.choice(_RESPOSTAS[grupo])


def _entregar(usuario: str, texto: str, botoes: list) -> bool:
    """Botão; se o Instagram recusar o botão, manda o link em texto."""
    return _enviar({"id": usuario}, _botoes(texto, botoes)) or _enviar(
        {"id": usuario}, {"text": texto + "\n\n" + "\n".join(b["url"] for b in botoes)})


def tratar_postback(evento: dict):
    payload = (evento.get("postback") or {}).get("payload") \
        or ((evento.get("message") or {}).get("quick_reply") or {}).get("payload", "")
    if not payload.startswith("PDF:"):
        return
    post_id = payload[4:]
    usuario = evento["sender"]["id"]
    segue = _segue(usuario)
    if segue is None:  # erro da API não é "não segue"
        print("Falha ao conferir seguidor", post_id)
        _enviar({"id": usuario}, _rapida(
            "Não consegui conferir agora 😅 Espera uns segundos e toca em \"Seguindo\" de novo que eu te mando!",
            "Seguindo", f"PDF:{post_id}"))
    elif segue:
        post = _post_por_id(post_id) or {}
        link = post.get("link_dm")  # entrega um link (ex.: vídeo) no lugar do PDF
        if link:
            botoes = link.get("botoes") or [{"url": link["url"], "botao": link.get("botao", "Acessar agora")}]
            foi = _entregar(usuario, link.get("texto", "Pronto, aqui está! 👇"),
                [{"type": "web_url", "url": b["url"], "title": b.get("botao", "Acessar agora")[:20]} for b in botoes[:3]])
        else:
            foi = _entregar(usuario, "Pronto, aqui está! 📄 O PDF completo com todos os slides 👇",
                [{"type": "web_url", "url": _pdf_url(post_id), "title": "Acessar agora"}])
        _enviar({"id": usuario}, _botoes(
            "Valeu demais por me seguir aqui! 🙏\n\n"
            "Se puder, me faz uma gentileza: se inscreve no meu canal do YouTube, o Dann Tech. "
            "Lá tem muito mais dica de Windows, PC e Android 🎬\n\n"
            "Obrigado pelo apoio, de verdade! 💙",
            # /api/yt abre o app do YouTube no celular (fora do navegador do Instagram)
            [{"type": "web_url", "url": "https://dann-tech-dm-bot.vercel.app/api/yt",
              "title": "Inscrever no YouTube"}]))
        print("PDF enviado" if foi else "Erro: entrega falhou", post_id, post.get("palavra_chave"))
    else:
        print("Ainda não segue", post_id)
        _enviar({"id": usuario}, _rapida(
            "Você já me segue? O PDF é liberado só pra seguidores 😉\n\n"
            "👆 Toca no meu nome lá em cima, aqui na conversa, e depois em Seguir.\n\n"
            "Depois volta aqui e toca em \"Seguindo\" que eu confiro e te mando na hora!",
            "Seguindo", f"PDF:{post_id}"))


_DIGITOU_BOTAO = {"ME ENVIE", "SEGUINDO", "JA SIGO", "JA SEGUI", "SEGUI", "TO SEGUINDO", "ESTOU SEGUINDO"}


def tratar_dm(evento: dict):
    """Resposta ao story ou DM com a palavra-chave de um post já publicado: entrega igual ao comentário."""
    msg = evento["message"]
    texto = msg.get("text", "")
    postados = [p for p in _fila() if p.get("palavra_chave") and p.get("status") == "postado"]
    postados.sort(key=lambda p: p.get("postado_em", ""), reverse=True)  # chave repetida: vale o mais novo
    post = next((p for p in postados if _tem_chave(p["palavra_chave"], texto)), None)
    if not post:
        if " ".join(_normalizar(texto).split()) in _DIGITOU_BOTAO:  # escreveu em vez de tocar no botão
            _enviar({"id": evento["sender"]["id"]}, {"text": "Boa! Me escreve aqui a palavra do post que eu confiro e te mando 😉"})
        return  # conversa normal: fica pro dono
    origem = "story" if (msg.get("reply_to") or {}).get("story") else "dm"
    print("Palavra-chave por", origem, post["id"], post["palavra_chave"])
    tratar_postback({"sender": evento["sender"], "postback": {"payload": f"PDF:{post['id']}"}})


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urllib.parse.urlparse(self.path).path.rstrip("/").endswith("/yt"):
            return yt.responder(self)  # botão do YouTube (abre o app no celular)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if q.get("hub.mode", [""])[0] == "subscribe" and \
                hmac.compare_digest(q.get("hub.verify_token", [""])[0], os.environ.get("VERIFY_TOKEN", "")):
            self._responder(200, q.get("hub.challenge", [""])[0])
        else:
            self._responder(403, "proibido")

    def do_POST(self):
        corpo = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        assinatura = self.headers.get("X-Hub-Signature-256", "")
        esperado = "sha256=" + hmac.new(os.environ["APP_SECRET"].encode(), corpo, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(assinatura, esperado):
            return self._responder(401, "assinatura inválida")
        try:
            dados = json.loads(corpo)
            for entrada in dados.get("entry", []):
                for mudanca in entrada.get("changes", []):
                    if mudanca.get("field") == "comments":
                        tratar_comentario(mudanca.get("value", {}))
                for evento in entrada.get("messaging", []):
                    msg = evento.get("message") or {}
                    if msg.get("is_echo"):
                        continue
                    if evento.get("postback") or msg.get("quick_reply"):
                        tratar_postback(evento)
                    elif msg.get("text"):
                        tratar_dm(evento)
        except Exception as e:  # nunca devolver erro pra Meta, senão ela reenvia em loop
            print("Falha ao processar:", repr(e))
        self._responder(200, "ok")

    def _responder(self, codigo: int, texto: str):
        self.send_response(codigo)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(texto.encode())

"""Formulário das páginas danntech.vercel.app/<palavra>: guarda o contato e devolve a entrega (PDF, links, passo a passo).

POST /api/lead  {"email", "telefone", "palavra", "origem", "consentimento": true, "site": ""}
  - "site" é isca pra robô (campo escondido): preenchido = ignora em silêncio.
  - Contato vai pro Blob privado da Vercel (leads/AAAA-MM-DD/<hora>-<hash>.json), fora do repo público.
  - Com BREVO_API_KEY (e opcional BREVO_LIST_ID), também cria/atualiza o contato no Brevo.
  - Resposta: {"ok": true, "entrega": {"texto", "botoes": [{"url", "botao"}], "pdf"}} lida do main no GitHub.

Variáveis (Vercel): BLOB_READ_WRITE_TOKEN (criada ao ligar o Blob), BREVO_API_KEY, BREVO_REMETENTE (e-mail validado
no Brevo; com ele, o material também vai por e-mail), BREVO_LIST_ID, REPO_RAW_URL.
"""
import datetime as dt
import hashlib
import json
import os
import re
import unicodedata
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler

SITE = "https://danntechbr.vercel.app"
DT_TXT = ("O DT Boost é o otimizador do canal Dann Tech pra Windows 10 e 11: acha o desempenho que o PC está perdendo, "
          "corrige só o que você marcar, mede antes e depois e desfaz tudo. Grátis.")
RAW = os.environ.get("REPO_RAW_URL", "https://raw.githubusercontent.com/DannRoch4/carrosseis-dann-tech/main")
CONSENTIMENTO = "Aceito receber conteúdos e novidades do Dann Tech por e-mail (e WhatsApp, se informei). Posso sair quando quiser."
EMAIL = re.compile(r"^[^@\s]{1,64}@[^@\s]+\.[a-z]{2,}$", re.I)


def _norm(s: str) -> str:
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper().strip()


def _json(url: str):
    with urllib.request.urlopen(url, timeout=15) as r:
        return json.loads(r.read())


def entrega(palavra: str) -> dict | None:
    """Mesmo conteúdo que o bot manda na DM: link_dm do Reels/post, ou o PDF do carrossel."""
    kw = _norm(palavra)
    for arq in ("reels.json", "fila.json"):
        for x in _json(f"{RAW}/{arq}"):
            if _norm(x.get("palavra_chave", "")) == kw and x.get("status") != "descartado":
                ln = x.get("link_dm") or {}
                botoes = ln.get("botoes") or ([{"url": ln["url"], "botao": ln.get("botao", "Abrir")}] if ln.get("url") else [])
                texto = re.sub(r"^Pronto, aqui está 👇\s*", "", ln.get("texto", ""))
                slug = kw.lower()
                return {"texto": texto, "botoes": [b for b in botoes if "dtboost" not in b["url"]],
                        "dtboost": any("dtboost" in b["url"] for b in botoes), "slug": slug,
                        "pdf": x.get("pdf_url") or f"{SITE}/pdf/{slug}.pdf"}
    return None


def telefone(t: str) -> str:
    d = re.sub(r"\D", "", t or "")
    if d.startswith("55") and len(d) in (12, 13):
        d = d[2:]
    return "+55" + d if len(d) in (10, 11) else ""


def salvar_blob(lead: dict):
    agora = dt.datetime.now(dt.timezone.utc)
    nome = f"leads/{agora:%Y-%m-%d}/{agora:%H%M%S}-{hashlib.sha1(lead['email'].encode()).hexdigest()[:10]}.json"
    r = urllib.request.Request(
        "https://vercel.com/api/blob/?" + urllib.parse.urlencode({"pathname": nome}),
        data=json.dumps(lead, ensure_ascii=False).encode(), method="PUT",
        headers={"authorization": f"Bearer {os.environ['BLOB_READ_WRITE_TOKEN']}", "x-api-version": "11",
                 "x-vercel-blob-access": "private", "x-add-random-suffix": "1", "x-content-type": "application/json"})
    with urllib.request.urlopen(r, timeout=15) as resp:
        resp.read()


def salvar_brevo(lead: dict):
    chave = os.environ.get("BREVO_API_KEY")
    if not chave:
        return
    attrs = {"PALAVRA": lead["palavra"], "ORIGEM": lead["origem"]}
    if lead.get("nome"):
        attrs["FIRSTNAME"] = attrs["NOME"] = lead["nome"]
    if lead["telefone"]:
        attrs["SMS"] = lead["telefone"]
        attrs["WHATSAPP"] = lead["telefone"]
    corpo = {"email": lead["email"], "attributes": attrs, "updateEnabled": True}
    if os.environ.get("BREVO_LIST_ID"):
        corpo["listIds"] = [int(os.environ["BREVO_LIST_ID"])]
    r = urllib.request.Request("https://api.brevo.com/v3/contacts", data=json.dumps(corpo).encode(), method="POST",
                               headers={"api-key": chave, "content-type": "application/json", "accept": "application/json"})
    try:
        urllib.request.urlopen(r, timeout=15).read()
    except urllib.error.HTTPError as e:  # contato já existe com outro telefone etc.: o Blob já guardou
        print("Brevo", e.code, e.read()[:300])


IG, YT = "https://www.instagram.com/dann.tech/", "https://www.youtube.com/channel/UCDdaJ7XIoqfCI-aYctIG4Qw/?sub_confirmation=1"


def enviar_email(email: str, titulo: str, ent: dict, nome: str = "") -> bool:
    """Manda o material por e-mail pelo Brevo (precisa de BREVO_API_KEY e BREVO_REMETENTE validado lá)."""
    chave, de = os.environ.get("BREVO_API_KEY"), os.environ.get("BREVO_REMETENTE")
    if not (chave and de):
        return False
    import html as h
    bt = lambda url, txt, cor="#0ea5e9": (f'<p style="margin:14px 0"><a href="{h.escape(url)}" style="display:inline-block;background:{cor};'
                                         f'color:#fff;padding:14px 22px;border-radius:10px;text-decoration:none;font-weight:700">{h.escape(txt)}</a></p>')
    corpo = (f'<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;color:#111">'
             + (f'<p>Oi, {h.escape(nome.split()[0])}! Aqui está o que você pediu 👇</p>' if nome else "") + f'<h2>{h.escape(titulo)}</h2>')
    if ent.get("texto"):
        corpo += f'<div style="white-space:pre-line;background:#f3f5f8;border-radius:10px;padding:16px;line-height:1.5">{h.escape(ent["texto"])}</div>'
    if ent.get("pdf"):
        corpo += '<p style="margin:16px 0 4px"><b>O PDF com o guia completo vai anexado neste e-mail.</b></p>' + bt(ent["pdf"], "Baixar o PDF")
    for b in ent.get("botoes") or []:
        corpo += bt(b["url"], b.get("botao", "Abrir"), "#334155")
    if ent.get("dtboost"):
        corpo += (f'<div style="margin-top:22px;border:2px solid #2b6be2;border-radius:12px;padding:16px"><b>Quer deixar o PC ainda melhor, além dessa dica?</b>'
                  f'<p>{h.escape(DT_TXT)}</p>{bt("https://dtboost.pages.dev/", "Conhecer o DT Boost", "#2b6be2")}</div>')
    corpo += ('<p style="margin-top:26px"><b>Tem dica nova todo dia:</b></p>' + bt(YT, "Inscrever no YouTube", "#ff0033")
              + bt(IG, "Seguir no Instagram", "#d62976") + '<p style="color:#888;font-size:12px">Você recebeu porque pediu este material no site do Dann Tech.</p></div>')
    msg = {"sender": {"name": "Dann Tech", "email": de}, "to": [{"email": email}], "subject": f"Seu guia: {titulo}", "htmlContent": corpo}
    if ent.get("pdf"):  # anexa o PDF: chega mesmo se o link do botão não abrir
        try:
            import base64
            with urllib.request.urlopen(urllib.request.Request(ent["pdf"], headers={"user-agent": "danntech"}), timeout=15) as pr:
                msg["attachment"] = [{"name": f"guia-{ent.get('slug') or 'dann-tech'}.pdf", "content": base64.b64encode(pr.read(8_000_000)).decode()}]
        except Exception as e:  # noqa: BLE001
            print("PDF não anexado", e)
    r = urllib.request.Request("https://api.brevo.com/v3/smtp/email", method="POST", headers={"api-key": chave, "content-type": "application/json", "accept": "application/json"},
                               data=json.dumps(msg).encode())
    try:
        urllib.request.urlopen(r, timeout=15).read()
        return True
    except urllib.error.HTTPError as e:
        print("Brevo e-mail", e.code, e.read()[:300])
        return False


class handler(BaseHTTPRequestHandler):
    def _resp(self, cod: int, dados: dict):
        corpo = json.dumps(dados, ensure_ascii=False).encode()
        self.send_response(cod)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("cache-control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def do_POST(self):
        try:
            d = json.loads(self.rfile.read(min(int(self.headers.get("content-length") or 0), 4000)) or b"{}")
        except ValueError:
            return self._resp(400, {"ok": False, "erro": "Pedido inválido."})
        ent = entrega(d.get("palavra", ""))
        if ent is None:
            return self._resp(404, {"ok": False, "erro": "Conteúdo não encontrado."})
        if d.get("site"):  # robô
            return self._resp(200, {"ok": True, "entrega": ent})
        email, tel = (d.get("email") or "").strip().lower(), telefone(d.get("telefone", ""))
        if not EMAIL.match(email):
            return self._resp(400, {"ok": False, "erro": "Confere o e-mail."})
        if (d.get("telefone") or "").strip() and not tel:
            return self._resp(400, {"ok": False, "erro": "Confere o WhatsApp com DDD (ou deixa em branco)."})
        if d.get("consentimento") is not True:
            return self._resp(400, {"ok": False, "erro": "Marca a caixa de consentimento pra continuar."})
        nome = re.sub(r"[<>\"]", "", (d.get("nome") or "").strip())[:60]
        lead = {"nome": nome, "email": email, "telefone": tel, "palavra": _norm(d.get("palavra", "")),
                "origem": re.sub(r"[^a-z0-9_-]", "", (d.get("origem") or "site").lower())[:20] or "site",
                "consentimento": CONSENTIMENTO, "data": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
        try:
            salvar_blob(lead)
        except Exception as e:  # noqa: BLE001
            print("Erro Blob", e)
            return self._resp(500, {"ok": False, "erro": "Falhou ao salvar. Tenta de novo em instantes."})
        salvar_brevo(lead)
        enviado = enviar_email(email, d.get("titulo") or lead["palavra"], ent, nome)
        print("Lead salvo", lead["palavra"], lead["origem"], "email" if enviado else "sem email")
        return self._resp(200, {"ok": True, "entrega": ent, "email_enviado": enviado})

    def do_GET(self):
        self._resp(405, {"ok": False})

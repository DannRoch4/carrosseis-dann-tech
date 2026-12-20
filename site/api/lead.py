"""Formulário das páginas danntech.vercel.app/<palavra>: guarda o contato e devolve a entrega (PDF, links, passo a passo).

POST /api/lead  {"email", "telefone", "palavra", "origem", "consentimento": true, "site": ""}
  - "site" é isca pra robô (campo escondido): preenchido = ignora em silêncio.
  - Contato vai pro Blob privado da Vercel (leads/AAAA-MM-DD/<hora>-<hash>.json), fora do repo público.
  - Com BREVO_API_KEY (e opcional BREVO_LIST_ID), também cria/atualiza o contato no Brevo.
  - Resposta: {"ok": true, "entrega": {"texto", "botoes": [{"url", "botao"}], "pdf"}} lida do main no GitHub.

Variáveis (Vercel): BLOB_READ_WRITE_TOKEN (criada ao ligar o Blob), BREVO_API_KEY, BREVO_LIST_ID, REPO_RAW_URL.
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

RAW = os.environ.get("REPO_RAW_URL", "https://raw.githubusercontent.com/DannRoch4/carrosseis-dann-tech/main")
CONSENTIMENTO = "Aceito receber conteúdos e novidades do Dann Tech por e-mail e WhatsApp. Posso sair quando quiser."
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
                return {"texto": texto, "botoes": botoes, "pdf": x.get("pdf_url", "")}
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
        if not tel:
            return self._resp(400, {"ok": False, "erro": "Confere o WhatsApp com DDD."})
        if d.get("consentimento") is not True:
            return self._resp(400, {"ok": False, "erro": "Marca a caixa de consentimento pra continuar."})
        lead = {"email": email, "telefone": tel, "palavra": _norm(d.get("palavra", "")),
                "origem": re.sub(r"[^a-z0-9_-]", "", (d.get("origem") or "site").lower())[:20] or "site",
                "consentimento": CONSENTIMENTO, "data": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
        try:
            salvar_blob(lead)
        except Exception as e:  # noqa: BLE001
            print("Erro Blob", e)
            return self._resp(500, {"ok": False, "erro": "Falhou ao salvar. Tenta de novo em instantes."})
        salvar_brevo(lead)
        print("Lead salvo", lead["palavra"], lead["origem"])
        return self._resp(200, {"ok": True, "entrega": ent})

    def do_GET(self):
        self._resp(405, {"ok": False})

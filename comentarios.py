"""Lista comentários recentes do Instagram ou responde um deles (workflow comentarios.yml).

O log do repo é público: nunca imprimir o @ de quem comentou.
"""
import os
import sys

import requests

API = "https://graph.facebook.com/v23.0"
TOKEN = os.environ["IG_ACCESS_TOKEN"]
IG = os.environ["IG_USER_ID"]


def req(metodo, caminho, **dados):
    r = requests.request(metodo, f"{API}/{caminho}", timeout=60,
                         headers={"Authorization": f"Bearer {TOKEN}"},
                         **({"params": dados} if metodo == "GET" else {"data": dados}))
    j = r.json()
    if "error" in j:
        sys.exit(f"Erro da API: {j['error'].get('code')} {j['error'].get('message')}")
    return j


def listar():
    midias = req("GET", f"{IG}/media", limit=50,
                 fields="id,caption,timestamp,permalink,comments_count")["data"]
    for m in midias:
        if not m.get("comments_count"):
            continue
        print(f"\n## {m['id']} {m['timestamp'][:10]} {m['permalink']} | {(m.get('caption') or '')[:70]!r}")
        cs = req("GET", f"{m['id']}/comments", limit=50,
                 fields="id,text,timestamp,replies{id,text,timestamp}")["data"]
        for c in cs:
            print(f"- {c['id']} {c['timestamp'][:16]} {c.get('text', '')!r}")
            for x in (c.get("replies") or {}).get("data", []):
                print(f"    > {x['id']} {x['timestamp'][:16]} {x.get('text', '')[:100]!r}")


def responder(comentario, texto):
    if not comentario.isdigit() or not texto.strip():
        sys.exit("Faltou o id do comentário ou o texto")
    feitas = req("GET", f"{comentario}/replies", fields="text").get("data", [])
    if any(x.get("text", "").strip() == texto.strip() for x in feitas):
        sys.exit("Essa resposta já foi publicada")
    print("Respondido:", req("POST", f"{comentario}/replies", message=texto)["id"])


def tentar(caminho, **params):
    """GET que não derruba a listagem (o token pode não ter ads_read)."""
    j = requests.get(f"{API}/{caminho}", params=params, timeout=30,
                     headers={"Authorization": f"Bearer {TOKEN}"}).json()
    if "error" in j:
        print("Sem acesso:", caminho.split("/")[-1], j["error"].get("code"), j["error"].get("message"))
    return j.get("data", [])


def listar_anuncios():
    """Anúncio criado no Gerenciador não aparece em /media: busca pela conta de anúncios."""
    print("\n# Anúncios")
    vistos = set()
    for conta in tentar("me/adaccounts", fields="id", limit=20):
        for ad in tentar(f"{conta['id']}/ads", limit=50,
                         fields="effective_status,creative{effective_instagram_media_id}"):
            mid = (ad.get("creative") or {}).get("effective_instagram_media_id")
            if not mid or mid in vistos:
                continue
            vistos.add(mid)
            print(f"\n## anúncio {ad.get('effective_status')} mídia {mid}")
            for c in tentar(f"{mid}/comments", limit=50, fields="id,text,timestamp"):
                print(f"- {c['id']} {c['timestamp'][:16]} {c.get('text', '')!r}")
    print("mídias de anúncio:", len(vistos))


if os.environ.get("MODO") == "responder":
    responder(os.environ.get("COMENTARIO", "").strip(), os.environ.get("TEXTO", ""))
else:
    listar()
    listar_anuncios()

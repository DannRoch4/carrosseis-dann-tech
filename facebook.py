"""Publica carrossel(éis) já gerados na Página do Facebook (post com várias fotos).
Uso: FB_PAGE_ID=... FB_PAGE_TOKEN=... IMAGE_BASE_URL=... python facebook.py 001 002"""
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
API = "https://graph.facebook.com/v23.0"
PAGE = os.environ["FB_PAGE_ID"].strip()
TOK = os.environ["FB_PAGE_TOKEN"].strip()
BASE = os.environ["IMAGE_BASE_URL"].rstrip("/")


def legenda(p):  # o bot de DM só existe no Instagram: mandar a pessoa pra lá
    kw = p.get("palavra_chave")
    blocos = p["legenda"].split("\n\n")
    if kw:
        blocos = [f'Comenta "{kw}" no meu Instagram @dann.tech que eu te mando no direct 👉 instagram.com/dann.tech'
                  if b.startswith("Comenta") else b for b in blocos]
    return "\n\n".join(blocos)


fila = {p["id"]: p for p in json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))}
for pid in sys.argv[1:]:
    fotos = []
    for img in sorted((ROOT / "saida" / pid).glob("*.jpg")):
        r = requests.post(f"{API}/{PAGE}/photos", data={"url": f"{BASE}/saida/{pid}/{img.name}", "published": "false",
                                                        "access_token": TOK}, timeout=90).json()
        if "id" not in r:
            sys.exit(f"Foto {img.name}: {r}")
        fotos.append(r["id"])
    dados = {"message": legenda(fila[pid]), "access_token": TOK}
    for i, f in enumerate(fotos):
        dados[f"attached_media[{i}]"] = json.dumps({"media_fbid": f})
    r = requests.post(f"{API}/{PAGE}/feed", data=dados, timeout=90).json()
    if "id" not in r:
        sys.exit(f"Post {pid}: {r}")
    print(f"Facebook {pid}: publicado {r['id']}")

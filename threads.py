"""Publica carrossel(éis) já gerados no Threads. Uso: THREADS_TOKEN=... IMAGE_BASE_URL=... python threads.py 001 002"""
import json
import os
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
API = "https://graph.threads.net/v1.0"
TOK = os.environ["THREADS_TOKEN"].strip()
BASE = os.environ["IMAGE_BASE_URL"].rstrip("/")


def post(caminho, **d):
    d["access_token"] = TOK
    r = requests.post(f"{API}/{caminho}", data=d, timeout=60).json()
    if "id" not in r:
        raise RuntimeError(f"{caminho}: {r}")
    return r["id"]


def esperar(cid):
    for _ in range(30):
        st = requests.get(f"{API}/{cid}", params={"fields": "status", "access_token": TOK}, timeout=30).json()
        if st.get("status") == "FINISHED":
            return
        if st.get("status") == "ERROR":
            raise RuntimeError(f"container {cid}: {st}")
        time.sleep(5)


def cta(p):
    """Link curto do post no Instagram (instagram.com/p/XXXX), sem https nem www.
    Sem permalink (post antigo), manda pro perfil."""
    link = (p.get("permalink") or "").split("://")[-1].removeprefix("www.").rstrip("/") or "instagram.com/dann.tech"
    onde = "nesse post do Instagram" if p.get("permalink") else "no meu Instagram @dann.tech"
    return f'Comenta "{p["palavra_chave"]}" {onde} que eu te mando no direct 👉 {link}'


def legenda(p):  # Threads aceita até 500 caracteres
    t = p["legenda"].split("\n\n#")[0]
    kw = p.get("palavra_chave")
    if kw:  # o bot de DM só existe no Instagram: mandar a pessoa pra lá
        t = "\n\n".join(cta(p) if bloco.startswith("Comenta") else bloco for bloco in t.split("\n\n"))
    return t if len(t) <= 500 else t[:497] + "..."


fila = {p["id"]: p for p in json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))}
for pid in sys.argv[1:]:
    imgs = sorted((ROOT / "saida" / pid).glob("*.jpg"))[:20]
    if not imgs:
        sys.exit(f"Threads {pid}: sem imagens em saida/{pid} (o branch midia só guarda o último post)")
    filhos = []
    for img in imgs:
        c = post("me/threads", media_type="IMAGE", image_url=f"{BASE}/saida/{pid}/{img.name}", is_carousel_item="true")
        filhos.append(c)
    for c in filhos:
        esperar(c)
    car = post("me/threads", media_type="CAROUSEL", children=",".join(filhos), text=legenda(fila[pid]))
    esperar(car)
    print(f"Threads {pid}: publicado {post('me/threads_publish', creation_id=car)}")

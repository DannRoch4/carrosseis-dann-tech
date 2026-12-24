"""Publica um Reels do reels.json (vídeo na release "reels") no Threads ou na Página do Facebook.
Uso: python reels_redes.py threads|facebook <id> [--dry-run]   (secrets em env, ver reels-redes.yml)"""
import json
import os
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
REPO = os.environ.get("GITHUB_REPOSITORY", "DannRoch4/carrosseis-dann-tech")


def legenda(r: dict, limite: int = 0) -> str:
    """Nessas redes o link é clicável e não existe bot: sai o "Comenta X", fica o link."""
    d = r.get("link_dm") or {}
    url = d.get("url") or (d.get("botoes") or [{}])[0].get("url", "")
    linhas = [x for x in r["legenda"].split("\n") if not x.startswith("Comenta ")]
    blocos = [b.strip() for b in "\n".join(linhas).split("\n\n") if b.strip()]
    if url and url not in r["legenda"]:
        blocos.insert(1, f"🔗 {url}")
    if limite:  # Threads: sem hashtags e até 500 caracteres, cortando bloco inteiro
        blocos = [b for b in blocos if not b.startswith("#")]
        while len(blocos) > 1 and len("\n\n".join(blocos)) > limite:
            blocos.pop()
    return "\n\n".join(blocos)


def pedir(metodo: str, url: str, tok: str, **d) -> dict:
    d["access_token"] = tok
    r = requests.request(metodo, url, params=d if metodo == "GET" else None,
                         data=d if metodo == "POST" else None, timeout=180).json()
    if "error" in r:
        sys.exit(f"Erro da API: {r['error']}")
    return r


def threads(video: str, texto: str):
    api, tok = "https://graph.threads.net/v1.0", os.environ["THREADS_TOKEN"].strip()
    c = pedir("POST", f"{api}/me/threads", tok, media_type="VIDEO", video_url=video, text=texto)["id"]
    for _ in range(60):
        st = pedir("GET", f"{api}/{c}", tok, fields="status,error_message")
        if st.get("status") == "FINISHED":
            break
        if st.get("status") in ("ERROR", "EXPIRED"):
            sys.exit(f"Threads recusou o vídeo: {st}")
        time.sleep(5)
    else:
        sys.exit("Threads não terminou de processar a tempo (nada publicado).")
    pid = pedir("POST", f"{api}/me/threads_publish", tok, creation_id=c)["id"]
    print("Threads publicado:", pid, flush=True)
    print(pedir("GET", f"{api}/{pid}", tok, fields="permalink").get("permalink"))


def facebook(video: str, texto: str):
    api, pagina = "https://graph.facebook.com/v23.0", os.environ["FB_PAGE_ID"].strip()
    tok = os.environ["FB_PAGE_TOKEN"].strip()
    tok = pedir("GET", f"{api}/{pagina}", tok, fields="access_token").get("access_token") or tok
    vid = pedir("POST", f"{api}/{pagina}/videos", tok, file_url=video, description=texto)["id"]
    print("Facebook recebeu o vídeo:", vid, flush=True)
    for _ in range(60):
        st = pedir("GET", f"{api}/{vid}", tok, fields="status,published,permalink_url")
        s = (st.get("status") or {}).get("video_status")
        if s == "ready":
            print("Facebook publicado:", st.get("published"), "https://www.facebook.com" + st.get("permalink_url", ""))
            return
        if s == "error":
            sys.exit(f"Facebook recusou o vídeo: {st}")
        time.sleep(5)
    sys.exit("Facebook ainda processando: conferir na Página antes de repetir.")


if __name__ == "__main__":
    rede, rid = sys.argv[1], sys.argv[2]
    r = next(x for x in json.loads((ROOT / "reels.json").read_text(encoding="utf-8")) if x["id"] == rid)
    video = f"https://github.com/{REPO}/releases/download/reels/{r.get('video') or r['youtube_id'] + '.mp4'}"
    texto = legenda(r, 500 if rede == "threads" else 0)
    if "--dry-run" in sys.argv:
        print(video, len(texto), texto, sep="\n")
    else:
        {"threads": threads, "facebook": facebook}[rede](video, texto)

"""Reels a partir dos Shorts do canal (reels.json). 1 por dia pelo workflow reels.yml.

Uso:
  python reels.py novos      # Short novo no canal vira "rascunho" no reels.json (sem texto ainda)
  python reels.py baixar     # baixa o vídeo dos pendentes/rascunhos e guarda na release "reels"
  python reels.py postar     # posta o próximo pendente pronto no Instagram e marca "postado"

Cada item do reels.json:
  {"id":"R01","status":"pendente","youtube_id":"...","titulo":"...",
   "palavra_chave":"OCULOS","entrega":"002","legenda":"..."}
- "entrega": id do post do fila.json cuja entrega (PDF ou link_dm) o bot manda na DM.
  A palavra_chave tem que ser a mesma desse post. PDF só existe depois que o carrossel
  foi postado (pdf_url), então o Reels espera até lá.
- "rascunho" nunca é postado: alguém precisa escrever palavra_chave, entrega e legenda
  e trocar pra "pendente".

Variáveis: IG_ACCESS_TOKEN, IG_USER_ID (postar); GH_TOKEN no Actions (gh release);
FFMPEG (opcional, caminho do ffmpeg pro yt-dlp juntar vídeo e áudio).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REELS = ROOT / "reels.json"
CANAL = "UCDdaJ7XIoqfCI-aYctIG4Qw"
RSS = f"https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH{CANAL[2:]}"
DESDE = "2026-11-01"  # só Shorts novos (com facecam) a partir daqui
TAG = "reels"


def ler() -> list:
    return json.loads(REELS.read_text(encoding="utf-8")) if REELS.exists() else []


def gravar(reels: list):
    REELS.write_text(json.dumps(reels, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fila() -> dict:
    return {p["id"]: p for p in json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))}


def gh(*args, check=True) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=check)


def assets() -> set:
    r = gh("release", "view", TAG, "--json", "assets", "--jq", ".assets[].name", check=False)
    return set(r.stdout.split()) if r.returncode == 0 else set()


def novos():
    reels = ler()
    conhecidos = {r["youtube_id"] for r in reels}
    with urllib.request.urlopen(RSS, timeout=30) as r:
        xml = r.read().decode()
    novos_itens = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        vid = re.search(r"<yt:videoId>(.*?)<", e).group(1)
        data = re.search(r"<published>(.{10})", e).group(1)
        if vid in conhecidos or data < DESDE:
            continue
        titulo = re.search(r"<title>(.*?)</title>", e).group(1)
        novos_itens.append({"youtube_id": vid, "titulo": titulo, "publicado": data})
    n = len(reels)
    for i, it in enumerate(sorted(novos_itens, key=lambda x: x["publicado"])):
        reels.append({"id": f"R{n + i + 1:02d}", "status": "rascunho", **it})
        print("Novo Short (rascunho):", it["youtube_id"], it["titulo"])
    if novos_itens:
        gravar(reels)


def baixar():
    tem = assets()
    if not tem and gh("release", "view", TAG, check=False).returncode != 0:
        gh("release", "create", TAG, "--title", "Vídeos dos Reels", "--latest=false",
           "--notes", "Vídeos dos Shorts usados nos Reels (reels.py baixar).")
    for r in ler():
        nome = f"{r['youtube_id']}.mp4"
        if r["status"] == "postado" or nome in tem:
            continue
        with tempfile.TemporaryDirectory() as d:
            saida = Path(d) / nome
            cmd = [sys.executable, "-m", "yt_dlp", "-q", "--no-warnings", "-o", str(saida),
                   "-f", "bv*[vcodec^=avc1][height<=1920]+ba[ext=m4a]/b[ext=mp4]",
                   "--merge-output-format", "mp4", f"https://www.youtube.com/shorts/{r['youtube_id']}"]
            if os.environ.get("FFMPEG"):
                cmd[3:3] = ["--ffmpeg-location", os.environ["FFMPEG"]]
            if subprocess.run(cmd).returncode != 0 or not saida.exists():
                print("Falha ao baixar", r["id"], r["youtube_id"], "(rode python reels.py baixar no PC)")
                continue
            gh("release", "upload", TAG, str(saida), "--clobber")
            print("Vídeo guardado:", r["id"], nome, f"{saida.stat().st_size / 1e6:.1f} MB")


def pronto(r: dict, posts: dict, tem: set) -> bool:
    p = posts.get(r.get("entrega", ""), {})
    return (r["status"] == "pendente" and f"{r['youtube_id']}.mp4" in tem
            and bool(p.get("link_dm") or p.get("pdf_url")))


def postar():
    import requests
    from publish import API, chamar

    reels, posts, tem = ler(), fila(), assets()
    r = next((x for x in reels if pronto(x, posts, tem)), None)
    if not r:
        print("Nenhum Reels pronto (pendente + vídeo na release + entrega disponível).")
        return
    tok, usuario = os.environ["IG_ACCESS_TOKEN"], os.environ["IG_USER_ID"]
    with tempfile.TemporaryDirectory() as d:
        gh("release", "download", TAG, "-p", f"{r['youtube_id']}.mp4", "-D", d)
        video = Path(d) / f"{r['youtube_id']}.mp4"
        cont = chamar("POST", f"{usuario}/media", media_type="REELS", upload_type="resumable",
                      caption=r["legenda"], share_to_feed="true")["id"]
        up = requests.post(f"https://rupload.facebook.com/ig-api-upload/{API.rsplit('/', 1)[1]}/{cont}",
                           headers={"Authorization": f"OAuth {tok}", "offset": "0",
                                    "file_size": str(video.stat().st_size)},
                           data=video.read_bytes(), timeout=300)
        if up.status_code >= 400:
            sys.exit(f"Upload do vídeo falhou: {up.status_code} {up.text[:300]}")
    for _ in range(60):  # vídeo demora mais que imagem pra processar
        st = chamar("GET", cont, fields="status_code,status").get("status_code")
        if st == "FINISHED":
            break
        if st in ("ERROR", "EXPIRED"):
            sys.exit(f"Reels {r['id']} falhou no processamento: {chamar('GET', cont, fields='status')}")
        time.sleep(10)
    else:
        sys.exit(f"Reels {r['id']} não terminou de processar a tempo.")
    media_id = chamar("POST", f"{usuario}/media_publish", creation_id=cont)["id"]
    r.update(status="postado", media_id=media_id,
             postado_em=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    gravar(reels)
    print(f"Reels publicado! {r['id']} media_id={media_id}")


if __name__ == "__main__":
    acoes = {"novos": novos, "baixar": baixar, "postar": postar}
    if len(sys.argv) < 2 or sys.argv[1] not in acoes:
        sys.exit(__doc__)
    acoes[sys.argv[1]]()

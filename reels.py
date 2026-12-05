"""Reels a partir dos Shorts do canal (reels.json). 1 por dia pelo workflow reels.yml.

Uso:
  python reels.py novos      # Short novo no canal vira "rascunho" no reels.json (sem texto ainda)
  python reels.py baixar     # baixa o vídeo dos pendentes/rascunhos e guarda na release "reels"
  python reels.py motion     # carrossel já postado vira Reels animado (reels_motion.py) e entra como pendente
  python reels.py postar     # posta o próximo pendente pronto no Instagram e marca "postado"

Cada item do reels.json:
  {"id":"R01","status":"pendente","youtube_id":"...","titulo":"...",
   "palavra_chave":"OCULOS","entrega":"002","legenda":"..."}
- "entrega": id do post do fila.json cuja entrega (PDF ou link_dm) o bot manda na DM.
  A palavra_chave tem que ser a mesma desse post. PDF só existe depois que o carrossel
  foi postado (pdf_url), então o Reels espera até lá.
- Reels animado (motion): {"id":"M003","fonte":"motion","post":"003","video":"motion-003.mp4",...},
  gerado sozinho a partir do carrossel, com legenda própria (a do carrossel com "aqui" no CTA).
  O bot entrega pela DM só pra quem segue, igual ao carrossel.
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
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REELS = ROOT / "reels.json"
CANAL = "UCDdaJ7XIoqfCI-aYctIG4Qw"
RSS = f"https://www.youtube.com/feeds/videos.xml?playlist_id=UUSH{CANAL[2:]}"
DESDE = "2026-11-01"  # só Shorts novos (com facecam) a partir daqui
TAG = "reels"
# config.json "reels_motion_pausado": true = não gera nem posta Reels animado (voz em ajuste)
_CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
PAUSADO = _CFG.get("reels_motion_pausado", False)
# só gera Reels animado de carrossel postado a partir desta data (nada de repetir carrossel antigo)
DESDE = _CFG.get("reels_motion_desde", "")


def ler() -> list:
    return json.loads(REELS.read_text(encoding="utf-8")) if REELS.exists() else []


def gravar(reels: list):
    REELS.write_text(json.dumps(reels, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fila() -> dict:
    return {p["id"]: p for p in json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))}


def video(r: dict) -> str:
    return r.get("video") or f"{r['youtube_id']}.mp4"


def gh(*args, check=True) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=check)


def assets() -> set:
    r = gh("release", "view", TAG, "--json", "assets", "--jq", ".assets[].name", check=False)
    return set(r.stdout.split()) if r.returncode == 0 else set()


def novos():
    reels = ler()
    conhecidos = {r.get("youtube_id") for r in reels}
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
        if not r.get("youtube_id"):
            continue
        nome = video(r)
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
    # Reels com conteúdo próprio (fonte "roteiro") entrega o próprio link_dm/pdf_url; os outros, o post do fila.json
    p = posts.get(r.get("entrega", ""), {}) if r.get("entrega") else r
    if PAUSADO and r.get("fonte") == "motion":
        return False
    return (r["status"] == "pendente" and video(r) in tem
            and bool(p.get("link_dm") or p.get("pdf_url")))


def processar(cont: str) -> str:
    """Espera o container. Retorna "" se pronto, ou o motivo da falha."""
    from publish import chamar
    for _ in range(60):  # vídeo demora mais que imagem pra processar
        st = chamar("GET", cont, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return ""
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            return str(st.get("status"))
        time.sleep(10)
    return "não terminou de processar a tempo"


def enviar(r: dict, usuario: str) -> str:
    """Container pronto pra publicar: upload direto e, se falhar, por link da release."""
    import requests
    from publish import API, chamar

    tok = os.environ["IG_ACCESS_TOKEN"]
    nome = video(r)
    base = dict(media_type="REELS", caption=r["legenda"], share_to_feed="true")
    with tempfile.TemporaryDirectory() as d:
        gh("release", "download", TAG, "-p", nome, "-D", d)
        arq = Path(d) / nome
        cont = chamar("POST", f"{usuario}/media", upload_type="resumable", **base)["id"]
        up = requests.post(f"https://rupload.facebook.com/ig-api-upload/{API.rsplit('/', 1)[1]}/{cont}",
                           headers={"Authorization": f"OAuth {tok}", "offset": "0",
                                    "file_size": str(arq.stat().st_size)},
                           data=arq.read_bytes(), timeout=300)
    erro = f"{up.status_code} {up.text[:300]}" if up.status_code >= 400 else processar(cont)
    if not erro:
        print("Envio direto ok.")
        return cont
    print("Envio direto falhou:", erro)
    repo = os.environ.get("GITHUB_REPOSITORY", "DannRoch4/carrosseis-dann-tech")
    url = f"https://github.com/{repo}/releases/download/{TAG}/{nome}"
    cont = chamar("POST", f"{usuario}/media", video_url=url, **base)["id"]
    erro = processar(cont)
    if erro:
        sys.exit(f"Reels {r['id']} falhou também por link: {erro}")
    print("Envio por link ok.")
    return cont


def legenda_motion(p: dict) -> str:
    """Legenda do carrossel com o CTA apontando pro próprio Reels (legenda diferente = não confunde com o post)."""
    pal = p["palavra_chave"]
    leg = p["legenda"].replace(f'Comenta "{pal}"', f'Comenta "{pal}" aqui', 1)
    if leg == p["legenda"]:
        leg = leg + f'\n\nComenta "{pal}" aqui que eu te mando no direct.'
    return leg


def motion(limite: int = 2):
    """Gera até `limite` Reels animados dos carrosséis já postados (mais recente primeiro) e guarda na release."""
    if PAUSADO:
        print("Reels animado pausado (config.json: reels_motion_pausado).")
        return
    reels, tem = ler(), assets()
    if not tem and gh("release", "view", TAG, check=False).returncode != 0:
        gh("release", "create", TAG, "--title", "Vídeos dos Reels", "--latest=false",
           "--notes", "Vídeos usados nos Reels (Shorts do canal e animados).")
    feitos = {r.get("post") for r in reels if r.get("fonte") == "motion"}
    postados = sorted((p for p in fila().values() if p["status"] == "postado" and p.get("palavra_chave")
                       and (p.get("pdf_url") or p.get("link_dm")) and p["id"] not in feitos
                       and p.get("postado_em", "") >= DESDE),
                      key=lambda p: p.get("postado_em", ""), reverse=True)
    if os.environ.get("GITHUB_ACTIONS"):  # dá 6 h pro PC gerar com a voz clonada; depois o Actions gera com edge-tts
        agora = datetime.now(timezone.utc)
        postados = [p for p in postados if p.get("postado_em") and
                    (agora - datetime.fromisoformat(p["postado_em"])).total_seconds() > 6 * 3600]
    faltando = [r for r in reels if r.get("fonte") == "motion" and r["status"] == "pendente" and video(r) not in tem]
    novos_itens = [{"id": f"M{p['id']}", "status": "pendente", "fonte": "motion", "post": p["id"],
                    "video": f"motion-{p['id']}.mp4", "palavra_chave": p["palavra_chave"], "entrega": p["id"],
                    "legenda": legenda_motion(p)} for p in postados]
    for r in (faltando + novos_itens)[:limite]:
        r_motion = subprocess.run([sys.executable, str(ROOT / "reels_motion.py"), r["post"]])
        arquivo = ROOT / "saida" / r["post"] / "reels.mp4"
        if r_motion.returncode or not arquivo.exists():
            print("Falha ao gerar o Reels animado do post", r["post"])
            continue
        with tempfile.TemporaryDirectory() as d:
            alvo = Path(d) / video(r)
            alvo.write_bytes(arquivo.read_bytes())
            gh("release", "upload", TAG, str(alvo), "--clobber")
        if r not in reels:
            reels.append(r)
        gravar(reels)
        print("Reels animado pronto:", r["id"], video(r), f"{arquivo.stat().st_size / 1e6:.1f} MB")


def postar(testar: bool = False):
    from publish import chamar, ja_publicado

    reels, posts, tem = ler(), fila(), assets()
    prontos = [x for x in reels if pronto(x, posts, tem)]
    # 18h = Reels gravado (Short do canal, com rosto); 21h = Reels de roteiro animado.
    # Sem o tipo preferido pronto, posta o outro pra não deixar o horário vazio.
    alvo = os.environ.get("ALVO")
    hora = datetime.fromtimestamp(int(alvo), timezone(timedelta(hours=-3))).hour if alvo else datetime.now(timezone(timedelta(hours=-3))).hour
    gravado = hora < 20
    prontos.sort(key=lambda x: (x.get("fonte") in ("roteiro", "motion")) == gravado)
    if not prontos:
        print("Nenhum Reels pronto (pendente + vídeo na release + entrega disponível).")
        return
    usuario = os.environ["IG_USER_ID"]
    erro = None
    for r in prontos[:3]:  # vídeo recusado não trava a fila: tenta o próximo
        antigo = None if testar else ja_publicado(usuario, r["legenda"])
        if antigo:
            media_id = antigo["id"]
        else:
            try:
                cont = enviar(r, usuario)
            except SystemExit as e:
                erro = e
                print(e)
                continue
            if testar:
                print(f"Teste ok: {r['id']} pronto pra publicar (nada foi publicado).")
                return
            media_id = chamar("POST", f"{usuario}/media_publish", creation_id=cont)["id"]
        r.update(status="postado", media_id=media_id,
                 postado_em=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        gravar(reels)
        print(f"Reels publicado! {r['id']} media_id={media_id}")
        return
    sys.exit(erro)


if __name__ == "__main__":
    acoes = {"novos": novos, "baixar": baixar, "postar": postar, "motion": motion,
             "testar": lambda: postar(testar=True)}
    if len(sys.argv) < 2 or sys.argv[1] not in acoes:
        sys.exit(__doc__)
    if sys.argv[1] == "motion" and len(sys.argv) > 2:
        motion(int(sys.argv[2]))
    else:
        acoes[sys.argv[1]]()

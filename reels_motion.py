"""Gera um Reels animado e narrado (1080x1920) a partir de um carrossel da fila.json. Não publica.

Uso: python reels_motion.py 003   ->  saida/003/reels.mp4
Precisa de ffmpeg no PATH (ou FFMPEG) e do pacote edge-tts (voz pt-BR gratuita).
"""
import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
VOZ, RITMO, FPS = "pt-BR-AntonioNeural", "+14%", 30
PAUSA = 0.18


def limpo(t: str) -> str:
    return re.sub(r"\*\*|==", "", t or "").strip()


def cenas_do_post(p: dict) -> list:
    capa = limpo(p["slides"][0].get("titulo") or p["slides"][0]["texto"]).split("\n")[0]
    itens = [s for s in p["slides"][1:] if re.match(r"\s*\d+\s*/", s.get("titulo", ""))]
    cenas = [{"tipo": "gancho", "titulo": capa, "fala": f"{capa} Olha quantas dessas você já fez."}]
    for i, s in enumerate(itens, 1):
        titulo = re.sub(r"^\s*\d+\s*/\s*", "", limpo(s["titulo"]))
        cenas.append({"tipo": "item", "n": i, "titulo": titulo, "fala": f"{titulo}.",
                      "detalhe": " ".join(limpo(s.get("texto", "")).split())})
    total = p.get("promessa")
    premio = f"as {total} configurações" if total else "o PDF completo"
    cenas.append({"tipo": "cta", "titulo": p["palavra_chave"],
                  "fala": f"Comenta {p['palavra_chave'].lower()} no post que eu te mando {premio} no direct."})
    return cenas, len(itens)


def narrar(cena: dict, pasta: Path, i: int):
    """Áudio da cena em WAV + tempo de cada palavra."""
    mp3, wav = pasta / f"{i}.mp3", pasta / f"{i}.wav"
    palavras = []
    with open(mp3, "wb") as f:
        for parte in edge_tts.Communicate(cena["fala"], VOZ, rate=RITMO, boundary="WordBoundary").stream_sync():
            if parte["type"] == "audio":
                f.write(parte["data"])
            elif parte["type"] == "WordBoundary":
                palavras.append((parte["offset"] / 1e7, parte["text"]))
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(mp3), "-af", f"apad=pad_dur={PAUSA}",
                    "-ar", "48000", "-ac", "1", str(wav)], check=True)
    with wave.open(str(wav)) as w:
        cena["dur"] = w.getnframes() / w.getframerate()
    cena["palavras"] = palavras
    return wav


HTML = """<!doctype html><meta charset="utf-8"><style>
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:#07090f;color:#fff;font-family:'Segoe UI',system-ui,sans-serif}
#fundo{position:absolute;inset:-200px;background:radial-gradient(circle at 50% 35%,var(--cor) 0%,transparent 55%),
 linear-gradient(#ffffff0a 2px,transparent 2px) 0 0/90px 90px,linear-gradient(90deg,#ffffff0a 2px,transparent 2px) 0 0/90px 90px}
#topo{position:absolute;top:190px;left:80px;right:80px;display:flex;gap:12px}
#topo i{flex:1;height:16px;border-radius:8px;background:#ffffff26}#topo i.on{background:var(--cor)}
#marca{position:absolute;top:240px;left:80px;display:flex;align-items:center;gap:18px;font-size:34px;font-weight:700}
#marca img{width:64px;height:64px;border-radius:50%}
#num{position:absolute;top:400px;width:100%;text-align:center;font-size:260px;font-weight:900;color:#fff;text-shadow:0 0 60px #000a,0 10px 0 #0006;line-height:1}
#card{position:absolute;top:720px;left:70px;right:70px;background:#121724;border:3px solid var(--cor);border-radius:40px;
 padding:60px 56px;box-shadow:0 30px 90px #000c}
#titulo{font-size:84px;font-weight:900;line-height:1.08}
#detalhe{font-size:40px;line-height:1.35;color:#c4cbda;margin-top:30px}
#legenda{position:absolute;bottom:430px;left:80px;right:80px;text-align:center;font-size:62px;font-weight:900;
 text-shadow:0 4px 18px #000;line-height:1.25}
#legenda b{color:var(--cor)}
</style><div id="fundo"></div><div id="topo"></div><div id="marca"><img id="av"><span>@dann.tech</span></div>
<div id="num"></div><div id="card"><div id="titulo"></div><div id="detalhe"></div></div><div id="legenda"></div>
<script>
const CORES = ["#22d3ee", "#a3e635", "#a78bfa", "#fb923c"];
const $ = id => document.getElementById(id);
function preparar(avatar, total) { $("av").src = avatar; $("topo").innerHTML = "<i></i>".repeat(total); }
function quadro(c, i, t) {
  const cor = c.tipo === "gancho" ? "#fb923c" : c.tipo === "cta" ? "#a3e635" : CORES[i % CORES.length];
  document.body.style.setProperty("--cor", cor);
  const e = 1 - Math.pow(1 - Math.min(1, t / 0.28), 3);  // entrada suave
  [...$("topo").children].forEach((x, k) => x.className = (c.tipo === "cta" || k < (c.n || 0)) ? "on" : "");
  $("num").textContent = c.tipo === "item" ? c.n : c.tipo === "cta" ? "↓" : "!";
  $("num").style.transform = `scale(${0.6 + 0.4 * e})`;
  $("titulo").textContent = c.tipo === "cta" ? `Comenta "${c.titulo}"` : c.titulo;
  $("detalhe").textContent = c.detalhe || "";
  $("card").style.transform = `translateY(${(1 - e) * 140}px)`;
  $("card").style.opacity = e;
  $("fundo").style.transform = `scale(${1 + t * 0.02})`;
  const atual = c.palavras.filter(p => p[0] <= t).length - 1;
  const ini = Math.max(0, Math.floor(Math.max(0, atual) / 3) * 3);
  $("legenda").innerHTML = c.palavras.slice(ini, ini + 3)
    .map((p, k) => ini + k === atual ? `<b>${p[1]}</b>` : p[1]).join(" ");
}
</script>"""


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pid = sys.argv[1]
    fila = json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))
    post = next((p for p in fila if p["id"] == pid), None)
    if not post:
        sys.exit(f"Post {pid} não está na fila.json")
    cenas, total = cenas_do_post(post)
    if not total:
        sys.exit("O post não tem itens numerados (N/ ...).")
    destino = ROOT / "saida" / pid / "reels.mp4"
    destino.parent.mkdir(parents=True, exist_ok=True)
    avatar = "data:image/jpeg;base64," + base64.b64encode((ROOT / "assets/avatar.jpg").read_bytes()).decode()

    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d)
        wavs = [narrar(c, pasta, i) for i, c in enumerate(cenas)]
        (pasta / "lista.txt").write_text("".join(f"file '{w.as_posix()}'\n" for w in wavs), encoding="utf-8")
        voz = pasta / "voz.wav"
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                        str(pasta / "lista.txt"), "-c", "copy", str(voz)], check=True)
        video = subprocess.Popen(
            [FFMPEG, "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-i", str(voz),
             "-vf", "scale=out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
             "-movflags", "+faststart", "-shortest", str(destino)], stdin=subprocess.PIPE)
        with sync_playwright() as p:
            navegador = p.chromium.launch()
            pagina = navegador.new_page(viewport={"width": 1080, "height": 1920})
            pagina.set_content(HTML)
            pagina.evaluate("([a, n]) => preparar(a, n)", [avatar, total])
            fim, n = 0.0, 0
            for i, c in enumerate(cenas):  # quadros contados no tempo total pra não acumular atraso
                inicio, fim = fim, fim + c["dur"]
                while n / FPS < fim:
                    pagina.evaluate("([c, i, t]) => quadro(c, i, t)", [c, i, n / FPS - inicio])
                    video.stdin.write(pagina.screenshot(type="jpeg", quality=90))
                    n += 1
            navegador.close()
        video.stdin.close()
        if video.wait():
            sys.exit("ffmpeg falhou ao montar o vídeo.")
    print(f"Reels pronto: {destino} ({fim:.0f}s)")


if __name__ == "__main__":
    main()

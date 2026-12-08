"""Gera um Reels animado e narrado (1080x1920) a partir de um carrossel da fila.json. Não publica.

Uso: python reels_motion.py 003 [--leve|--forte] [--edge]   ->  saida/003/reels.mp4
Precisa de ffmpeg no PATH (ou FFMPEG), do pacote edge-tts (voz pt-BR gratuita) e do Chromium do Playwright.
Voz: no modo forte usa o clone do Dann (Qwen3-TTS em %LOCALAPPDATA%\\voz-clone, ou VOZ_CLONE, fora do repo);
sem ele, no Actions ou com --edge, usa o edge-tts.

Formato dos Reels virais de tech: gancho na tela no 1º segundo, cada dica com "print" animado
(tela do Windows, teclas, Executar, busca, terminal ou foto), legenda palavra por palavra,
efeito sonoro nas trocas e CTA "comenta PALAVRA" com caixa de comentário.
Print real opcional por dica: assets/prints/<id>/<n>.png (ou .jpg), n = número da dica.
Música de fundo opcional: assets/musica.mp3 (volume baixo, sem direitos autorais).
"""
import array
import concurrent.futures as cf
import base64
import json
import math
import os
import random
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
VOZ, RITMO, TAXA = "pt-BR-AntonioNeural", "+12%", 48000
PAUSA = 0.22
# Modos (REELS_MODO ou --leve/--forte; sem nada: forte se tiver placa NVIDIA, senão leve)
#   leve:  notebook e GitHub Actions. 720x1280, 24 fps, Chromium sem GPU, x264.
#   forte: PC com RTX. 1080x1920, 30 fps, Chromium com GPU, encoder NVENC, mais núcleos.
MODOS = {"leve": {"escala": 0.6667, "fps": 24, "args": ["--disable-gpu"], "nucleos": 4, "nvenc": False},
         "forte": {"escala": 1.0, "fps": 30, "nucleos": 12, "nvenc": True,
                   "args": ["--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--enable-zero-copy"]}}


def _modo() -> str:
    for m in MODOS:
        if f"--{m}" in sys.argv:
            return m
    if os.environ.get("REELS_MODO") in MODOS:
        return os.environ["REELS_MODO"]
    try:
        subprocess.run(["nvidia-smi", "-L"], capture_output=True, check=True, timeout=10)
        return "forte"
    except Exception:
        return "leve"


def _ram_gb() -> float:
    try:
        if os.name == "nt":
            import ctypes

            class M(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("c", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                            ("tot", "livre", "pt", "pl", "vt", "vl", "ve")]
            m = M()
            m.l = ctypes.sizeof(M)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.tot / 2**30
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
    except Exception:
        return 8.0


def _nucleos() -> int:
    """Um Chromium por núcleo livre, ~1,5 GB de RAM cada, até o limite do modo."""
    return max(1, min((os.cpu_count() or 2) - 1, int(_ram_gb() // 1.5), CFG["nucleos"]))


MODO = _modo()
CFG = MODOS[MODO]
ESCALA, FPS = CFG["escala"], CFG["fps"]


def _encoder() -> list:
    if CFG["nvenc"]:
        r = subprocess.run([FFMPEG, "-hide_banner", "-encoders"], capture_output=True, text=True)
        if "h264_nvenc" in r.stdout:
            return ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "20", "-b:v", "0"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
CLIQUE = 0.72  # fração da cena em que o cursor clica (tela, Executar, busca)
TELAS_CONFIG = {"Sistema", "Bluetooth e dispositivos", "Rede e Internet", "Personalização", "Aplicativos",
                "Aplicativos instalados", "Contas", "Hora e idioma", "Jogos", "Acessibilidade", "Privacidade e segurança",
                "Privacidade", "Windows Update", "Energia e bateria", "Armazenamento", "Tela"}
COMANDOS = ("powercfg", "sfc", "dism", "winget", "ipconfig", "netsh", "chkdsk", "cleanmgr", "shutdown",
            "wsreset", "cmd", "powershell", "bcdedit", "reg ", "taskkill", "systeminfo", "ping", "tracert")


def limpo(t: str) -> str:
    return re.sub(r"\*\*|==", "", t or "").strip()


def frases(t: str, n: int) -> str:
    partes = re.split(r"(?<=[.!?:])\s+", " ".join(limpo(t).split()))
    return " ".join(partes[:n])


def falavel(t: str) -> str:
    """Texto pra voz: sem símbolos que o TTS lê errado."""
    t = limpo(t).replace(" > ", ", ").replace(">", ", ").replace("%", "")
    return re.sub(r"\s+", " ", t.replace("\n", " ")).strip()


def imagem_data(caminho: Path) -> str:
    tipo = "png" if caminho.suffix.lower() == ".png" else "jpeg"
    return f"data:image/{tipo};base64," + base64.b64encode(caminho.read_bytes()).decode()


def print_de(post: dict, slide: dict, n: int) -> dict:
    """Qual "print" animado acompanha a dica."""
    for ext in ("png", "jpg", "jpeg"):
        manual = ROOT / "assets" / "prints" / post["id"] / f"{n}.{ext}"
        if manual.is_file():
            return {"tipo": "foto", "src": imagem_data(manual)}
    if slide.get("imagem") and (ROOT / slide["imagem"]).is_file():
        return {"tipo": "foto", "src": imagem_data(ROOT / slide["imagem"])}
    titulo = re.sub(r"^\s*\d+\s*/\s*", "", limpo(slide.get("titulo", "")))
    texto = slide.get("texto", "")
    capa = post["slides"][0].get("texto", "")
    negritos = re.findall(r"\*\*(.+?)\*\*", texto)
    if re.search(r"Win\s*\+\s*R\b", capa) and re.fullmatch(r"[%\w.\-]+", titulo):
        return {"tipo": "executar", "cmd": titulo}
    combo = re.search(r"\b(?:Win|Windows|Ctrl|Alt|Shift|Fn)(?:\s*\+\s*(?:[A-Z][a-z]{0,4}|\d|F\d{1,2}|Tab|Esc|"
                      r"Del|Enter|Print|Espaço|PrtSc|[.,;]))+", limpo(titulo + " " + texto))
    if combo:
        teclas = [k.strip().replace("Windows", "Win") for k in combo.group(0).split("+")]
        return {"tipo": "teclas", "teclas": teclas}
    for b in negritos:
        if b.lower().startswith(COMANDOS):
            return {"tipo": "terminal", "cmd": b}
    for b in negritos:
        if ">" in b:
            passos = [x.strip() for x in b.split(">") if x.strip()]
            if passos and passos[0].lower() == "configurações":
                passos = passos[1:]
            if passos and passos[0] not in TELAS_CONFIG:  # outro programa: janela com o nome dele
                return {"tipo": "config", "app": passos[0], "passos": passos[1:] or passos}
            if passos:
                return {"tipo": "config", "app": "⚙ Configurações", "passos": passos}
    busca = re.search(r"(?:Pesquise|Busque|Procure|digite)\s+(?:por\s+)?\*\*(.+?)\*\*", texto, re.I)
    if busca:
        return {"tipo": "busca", "termo": busca.group(1)}
    return {"tipo": "numero"}


def cenas_do_post(p: dict):
    capa = p["slides"][0].get("texto", "")
    gancho = re.split(r"\n\s*\n(?=[^\n]*(?:Aqui est|Olha o que|Olha só|Veja))", capa)[0]
    gancho = " ".join(limpo(gancho).split())
    itens = [s for s in p["slides"][1:] if re.match(r"\s*\d+\s*/", s.get("titulo", ""))]
    if not itens:  # post sem lista numerada: cada slide vira uma cena
        itens = [dict(s, titulo=f"{i}/ {s.get('titulo') or frases(s.get('texto', ''), 1)}")
                 for i, s in enumerate(p["slides"][1:], 1)]
    cenas = [{"tipo": "gancho", "titulo": gancho, "fala": falavel(gancho), "print": {"tipo": "gancho"}}]
    longo = sum(len(limpo(s.get("texto", ""))) for s in itens) > 900
    for i, s in enumerate(itens, 1):
        titulo = re.sub(r"^\s*\d+\s*/\s*", "", limpo(s["titulo"]))
        detalhe = frases(s.get("texto", ""), 1 if longo else 2)
        cenas.append({"tipo": "item", "n": i, "titulo": titulo, "detalhe": detalhe,
                      "print": print_de(p, s, i), "fala": falavel(f"{titulo}. {detalhe}")})
    total = p.get("promessa")
    if p.get("link_dm"):
        premio = "o link com o cupom"
    else:
        premio = f"as {total} no PDF" if total else "o PDF completo"
    palavra = p["palavra_chave"]
    for c in cenas:
        if c["tipo"] == "item":
            c["kw"] = palavra
    cenas.append({"tipo": "cta", "titulo": palavra, "print": {"tipo": "cta", "premio": premio},
                  "fala": f"Comenta {palavra.lower()} aqui embaixo que eu te mando {premio} no direct."})
    return cenas, len(itens)


def narrar_clone(cenas: list, pasta: Path):
    """Voz clonada do Dann (Qwen3-TTS, só no PC com GPU, fora do repo). Retorna os WAVs ou None se não tiver."""
    base = Path(os.environ.get("VOZ_CLONE", Path(os.environ.get("LOCALAPPDATA", "~")) / "voz-clone")).expanduser()
    py, script = base / "qwen" / "Scripts" / "python.exe", base / "gerar_voz.py"
    if MODO != "forte" or "--edge" in sys.argv or not (py.is_file() and script.is_file()):
        return None
    falas = pasta / "falas.json"
    falas.write_text(json.dumps([c["fala"] for c in cenas], ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([str(py), "-I", str(script), str(falas), str(pasta / "clone.wav"), "--cenas", str(pasta)],
                       # NUMBA_CACHE_DIR: sem ele o numba (librosa) tenta gravar cache na pasta do pacote, que
                       # não é gravável, e o tempfile do Windows fica em loop infinito (travou o render em 08/12/2026)
                       env={**os.environ, "PYTHONUTF8": "1", "NUMBA_CACHE_DIR": os.environ.get("NUMBA_CACHE_DIR", str(base / "numba-cache"))})
    saida = pasta / "clone.json"
    if r.returncode or not saida.is_file():
        # Reels publicado só com a voz clonada (decisão de 05/12/2026): no PC, falha do clone para o render
        sys.exit("Voz clonada falhou (VoiceStudio). Render cancelado; edge-tts só com --edge.")
    tempos = json.loads(saida.read_text(encoding="utf-8"))
    for c, t in zip(cenas, tempos):
        c["dur"], c["palavras"] = t["dur"], [tuple(p) for p in t["palavras"]]
    print("Voz: clone do Dann (gerar_voz.py: VoiceStudio ou Qwen)")
    return [Path(t["wav"]) for t in tempos]


def narrar(cena: dict, pasta: Path, i: int) -> Path:
    """Áudio da cena em WAV + tempo de cada palavra."""
    mp3, wav = pasta / f"{i}.mp3", pasta / f"{i}.wav"
    palavras = []
    with open(mp3, "wb") as f:
        for parte in edge_tts.Communicate(cena["fala"], VOZ, rate=RITMO, boundary="WordBoundary").stream_sync():
            if parte["type"] == "audio":
                f.write(parte["data"])
            elif parte["type"] == "WordBoundary":
                palavras.append((parte["offset"] / 1e7, parte["text"]))
    pausa = 0.05 if cena["tipo"] == "gancho" else PAUSA
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(mp3), "-af", f"apad=pad_dur={pausa}",
                    "-ar", str(TAXA), "-ac", "1", "-sample_fmt", "s16", str(wav)], check=True)
    with wave.open(str(wav)) as w:
        cena["dur"] = w.getnframes() / w.getframerate()
    cena["palavras"] = palavras
    return wav


# ---------- efeitos sonoros (sintetizados, sem arquivo de terceiros) ----------
def _whoosh(dur=0.32, forte=0.5):
    rnd, y, out = random.Random(7), 0.0, []
    n = int(dur * TAXA)
    for k in range(n):
        x = k / n
        a = 0.04 + 0.5 * x  # filtro abre ao longo do som
        y += a * (rnd.uniform(-1, 1) - y)
        out.append(y * forte * math.sin(math.pi * x) ** 1.5)
    return out


def _impacto(dur=0.45):
    n = int(dur * TAXA)
    return [0.9 * math.sin(2 * math.pi * (70 - 30 * k / n) * k / TAXA) * math.exp(-6 * k / n) for k in range(n)]


def _clique(dur=0.03):
    n = int(dur * TAXA)
    return [0.35 * math.sin(2 * math.pi * 2200 * k / TAXA) * math.exp(-12 * k / n) for k in range(n)]


def eventos_som(cenas: list) -> list:
    ev, t = [], 0.0
    for c in cenas:
        ev.append((t, _impacto() if c["tipo"] == "gancho" else _whoosh()))
        tipo = c["print"]["tipo"]
        if tipo in ("config", "executar", "busca"):
            ev.append((t + CLIQUE * c["dur"], _clique()))
        elif tipo == "teclas":
            ev += [(t + (0.15 + 0.12 * k) * c["dur"], _clique()) for k in range(len(c["print"]["teclas"]))]
        elif tipo == "cta":
            ev.append((t + 0.55 * c["dur"], _clique()))
        t += c["dur"]
    return ev


def mixar(voz: Path, cenas: list, destino: Path):
    with wave.open(str(voz)) as w:
        amostras = array.array("h", w.readframes(w.getnframes()))
    mix = [float(a) / 32768 for a in amostras]
    for inicio, som in eventos_som(cenas):
        base = int(inicio * TAXA)
        for k, v in enumerate(som):
            if base + k < len(mix):
                mix[base + k] += v * 0.5
    saida = array.array("h", (max(-32767, min(32767, int(v * 32767))) for v in mix))
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(TAXA)
        w.writeframes(saida.tobytes())


HTML = """<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800;900&family=JetBrains+Mono:wght@500;700&display=block" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:#06080e;color:#fff;font-family:Inter,'Segoe UI',system-ui,sans-serif}
#mundo{position:absolute;inset:0;transform-origin:50% 45%;will-change:transform}
#fundo,#palco,#cab,#gancho,#leg,#cursor{will-change:transform}
#fundo{position:absolute;inset:-240px;background:radial-gradient(circle at 50% 38%,var(--cor) 0%,transparent 52%),
 linear-gradient(#ffffff09 2px,transparent 2px) 0 0/90px 90px,linear-gradient(90deg,#ffffff09 2px,transparent 2px) 0 0/90px 90px;opacity:.55}
#barra{position:absolute;top:170px;left:80px;right:140px;height:12px;border-radius:6px;background:#ffffff22;overflow:hidden}
#barra i{display:block;height:100%;width:0;background:var(--cor)}
#marca{position:absolute;top:210px;left:80px;display:flex;align-items:center;gap:16px;font-size:32px;font-weight:800}
#marca img{width:60px;height:60px;border-radius:50%;border:3px solid var(--cor)}
#kw{display:none;position:absolute;top:214px;right:140px;padding:10px 24px;border-radius:30px;background:var(--cor);color:#06080e;font-size:32px;font-weight:900}
#cab{position:absolute;top:320px;left:80px;right:140px;display:flex;gap:28px;align-items:center}
#n{flex:none;width:150px;height:150px;border-radius:36px;background:var(--cor);color:#06080e;font-size:104px;font-weight:900;
 display:flex;align-items:center;justify-content:center}
#titulo{font-size:68px;font-weight:900;line-height:1.05;letter-spacing:-1px}
#palco{position:absolute;top:540px;left:70px;right:110px;height:720px}
#leg{position:absolute;top:1310px;left:70px;right:110px;text-align:center;font-size:70px;font-weight:900;line-height:1.2;
 text-shadow:0 4px 0 #000,0 0 3px #000}
#leg span{display:inline-block;margin:0 10px}
#leg .on{color:var(--cor)}
#gancho{position:absolute;top:430px;left:70px;right:110px;font-size:104px;font-weight:900;line-height:1.08;letter-spacing:-2px;
 text-shadow:0 6px 0 #000}
#gancho .on{color:var(--cor)}
.jan{position:absolute;inset:0;border-radius:28px;overflow:hidden;background:#202020;border:2px solid #ffffff1f;box-shadow:0 20px 40px #000b}
.tb{height:64px;display:flex;align-items:center;padding:0 26px;font-size:28px;color:#ddd;background:#2b2b2b;gap:14px}
.tb .x{margin-left:auto;letter-spacing:22px;color:#aaa}
.lado{position:absolute;top:64px;bottom:0;left:0;width:300px;padding:26px 18px;background:#1c1c1c}
.lado div{font-size:26px;color:#cfcfcf;padding:16px 18px;border-radius:12px}
.lado .sel{background:#ffffff14;color:#fff;box-shadow:inset 6px 0 0 var(--cor)}
.dir{position:absolute;top:64px;left:300px;right:0;bottom:0;padding:34px}
.trilha{font-size:40px;font-weight:800;line-height:1.3}
.trilha span{opacity:.35}.trilha .on{opacity:1}
.linha{margin-top:22px;height:96px;border-radius:14px;background:#2d2d2d;display:flex;align-items:center;padding:0 28px;font-size:30px;color:#ccc}
.linha.alvo{background:#3a3a3a;border:3px solid var(--cor);color:#fff;font-weight:700}
.tog{margin-left:auto;width:84px;height:44px;border-radius:22px;background:#555;position:relative}
.tog i{position:absolute;top:7px;left:8px;width:30px;height:30px;border-radius:50%;background:#fff}
#cursor{position:absolute;width:56px;height:56px;pointer-events:none;z-index:9}
.onda{position:absolute;width:30px;height:30px;border-radius:50%;border:5px solid var(--cor);transform:translate(-50%,-50%)}
.teclas{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:28px;flex-wrap:wrap}
.tecla{min-width:210px;height:210px;padding:0 40px;border-radius:36px;background:linear-gradient(#3a3f4d,#262a35);
 border:3px solid #ffffff2a;box-shadow:0 18px 0 #11141b,0 16px 30px #000b;display:flex;align-items:center;justify-content:center;
 font-size:80px;font-weight:900}
.tecla.on{background:var(--cor);color:#06080e;transform:translateY(14px);box-shadow:0 4px 0 #11141b,0 0 80px var(--cor)}
.mais{font-size:90px;font-weight:900;opacity:.6}
.exec{position:absolute;left:40px;right:40px;top:120px;border-radius:20px;overflow:hidden;background:#2b2b2b;border:2px solid #ffffff22;box-shadow:0 20px 40px #000b}
.exec .c{padding:40px}
.exec p{font-size:30px;color:#ccc;line-height:1.4}
.campo{margin-top:34px;height:96px;border-radius:10px;background:#1b1b1b;border:3px solid var(--cor);font-family:'JetBrains Mono',monospace;
 font-size:46px;display:flex;align-items:center;padding:0 24px}
.camp::after{content:"";}
.car{display:inline-block;width:4px;height:52px;background:#fff;margin-left:4px}
.bts{display:flex;gap:20px;justify-content:flex-end;margin-top:40px}
.bt{width:200px;height:72px;border-radius:10px;background:#3a3a3a;font-size:30px;display:flex;align-items:center;justify-content:center}
.bt.ok{background:var(--cor);color:#06080e;font-weight:800}
.term{position:absolute;inset:60px 0;border-radius:24px;overflow:hidden;background:#0c0c0c;border:2px solid #ffffff22;box-shadow:0 20px 40px #000b}
.term .c{padding:36px;font-family:'JetBrains Mono',monospace;font-size:40px;line-height:1.45;color:#e6e6e6;word-break:break-all}
.term .p{color:var(--cor)}
.busca{position:absolute;left:30px;right:30px;top:80px}
.caixa{height:120px;border-radius:60px;background:#2b2b2b;border:3px solid #ffffff2a;display:flex;align-items:center;padding:0 40px;font-size:42px;gap:24px}
.res{margin-top:30px;border-radius:24px;background:#262626;padding:34px;border:2px solid #ffffff1a}
.res .t{font-size:24px;color:#aaa;margin-bottom:18px}
.res .r{font-size:38px;font-weight:700;padding:24px;border-radius:14px}
.res .r.on{background:#ffffff14;box-shadow:inset 6px 0 0 var(--cor)}
.foto{position:absolute;inset:0;border-radius:32px;overflow:hidden;border:3px solid var(--cor);box-shadow:0 20px 40px #000b;background:#111}
.foto img{width:100%;height:100%;object-fit:cover}
.cartao{position:absolute;inset:40px 0;border-radius:36px;background:#121724;border:3px solid var(--cor);padding:60px;box-shadow:0 20px 40px #000b;
 display:flex;flex-direction:column;justify-content:center}
.cartao .g{font-size:220px;font-weight:900;color:var(--cor);line-height:1}
.cartao .d{font-size:50px;font-weight:700;line-height:1.3;color:#e3e8f2;margin-top:30px}
.cmt{position:absolute;left:0;right:0;top:120px;border-radius:30px;background:#1b1d24;padding:40px;border:2px solid #ffffff1a}
.cmt .h{font-size:30px;color:#aaa;margin-bottom:26px}
.cmt .in{height:110px;border-radius:55px;background:#2b2e38;display:flex;align-items:center;padding:0 36px;font-size:52px;font-weight:800;gap:18px}
.cmt .in img{width:64px;height:64px;border-radius:50%}
.env{margin-left:auto;color:var(--cor);font-size:36px}
.dm{margin-top:40px;margin-left:120px;border-radius:30px 30px 6px 30px;background:var(--cor);color:#06080e;padding:30px 36px;font-size:40px;font-weight:800}
</style>
<div id="mundo"><div id="fundo"></div><div id="barra"><i></i></div>
<div id="marca"><img id="av"><span>@dann.tech</span></div><div id="kw"></div>
<div id="cab"><div id="n"></div><div id="titulo"></div></div><div id="gancho"></div>
<div id="palco"></div><div id="leg"></div></div>
<script>
const CORES = ["#22d3ee", "#a3e635", "#a78bfa", "#fb923c", "#f472b6", "#facc15"];
const LADO = ["Sistema", "Bluetooth e dispositivos", "Rede e Internet", "Personalização", "Aplicativos", "Contas", "Jogos", "Privacidade"];
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c]));
const ease = x => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const SETA = '<svg width="56" height="56" viewBox="0 0 24 24"><path d="M4 2l16 11-7 1 4 8-3 1-4-8-6 5z" fill="#fff" stroke="#000" stroke-width="1.2"/></svg>';
let AV = "";
function preparar(avatar) { AV = avatar; $("av").src = avatar; }
function cursor(x0, y0, x1, y1, p, clique) {
  const k = ease((p - (clique - 0.3)) / 0.28);
  const x = x0 + (x1 - x0) * k, y = y0 + (y1 - y0) * k;
  let h = `<div id="cursor" style="left:${x}px;top:${y}px">${SETA}</div>`;
  if (p > clique) { const r = Math.min(1, (p - clique) / 0.12);
    h += `<div class="onda" style="left:${x1 + 6}px;top:${y1 + 6}px;width:${30 + 120 * r}px;height:${30 + 120 * r}px;opacity:${1 - r}"></div>`; }
  return h;
}
function legenda(c, t, el, grupo) {
  const atual = c.palavras.filter(p => p[0] <= t).length - 1;
  const ini = Math.max(0, Math.floor(Math.max(0, atual) / grupo) * grupo);
  el.innerHTML = c.palavras.slice(ini, ini + grupo).map((p, k) => {
    const on = ini + k === atual, s = on ? 1 + 0.18 * (1 - ease((t - p[0]) / 0.15)) : 1;
    return `<span class="${on ? "on" : ""}" style="transform:scale(${s})">${esc(p[1])}</span>`;
  }).join(" ");
}
function palco(c, p) {
  const P = c.print, cl = p > 0.72;
  if (P.tipo === "config") {
    const n = P.passos.length, vis = Math.min(n, Math.floor(ease(p / 0.6) * n + 0.0001) + 1);
    const trilha = P.passos.map((s, k) => `<span class="${k < vis ? "on" : ""}">${esc(s)}</span>`).join(' <span class="on">›</span> ');
    const sel = LADO.indexOf(P.passos[0]);
    const lado = LADO.map((s, k) => `<div class="${k === (sel < 0 ? 0 : sel) ? "sel" : ""}">${s}</div>`).join("");
    const alvo = P.passos[n - 1], nativo = P.app.includes("Configurações");
    return `<div class="jan"><div class="tb">${esc(P.app)}<span class="x">— ▢ ✕</span></div>${nativo ? `<div class="lado">${lado}</div>` : ""}
      <div class="dir" style="left:${nativo ? 300 : 0}px"><div class="trilha">${trilha}</div>
      <div class="linha">Opções avançadas</div>
      <div class="linha alvo">${esc(alvo)}<div class="tog" style="background:${cl ? "var(--cor)" : "#555"}"><i style="left:${cl ? 46 : 8}px"></i></div></div>
      <div class="linha">Ajuda relacionada</div></div></div>` + cursor(840, 700, 820, 375, p, 0.72);
  }
  if (P.tipo === "teclas") {
    return `<div class="teclas">` + P.teclas.map((k, i) => (i ? '<span class="mais">+</span>' : "") +
      `<div class="tecla ${p > 0.15 + 0.12 * i ? "on" : ""}">${k === "Win" ? "⊞ Win" : esc(k)}</div>`).join("") + `</div>`;
  }
  if (P.tipo === "executar") {
    const txt = P.cmd.slice(0, Math.round(ease((p - 0.12) / 0.45) * P.cmd.length));
    return `<div class="exec"><div class="tb">Executar<span class="x">✕</span></div><div class="c">
      <p>Digite o nome de um programa, pasta, documento ou recurso da Internet, e o Windows o abrirá para você.</p>
      <div class="campo">${esc(txt)}<span class="car"></span></div>
      <div class="bts"><div class="bt ok" style="transform:scale(${cl && p < 0.8 ? 0.94 : 1})">OK</div><div class="bt">Cancelar</div></div></div></div>`
      + cursor(900, 700, 560, 520, p, 0.72);
  }
  if (P.tipo === "terminal") {
    const txt = P.cmd.slice(0, Math.round(ease((p - 0.1) / 0.55) * P.cmd.length));
    return `<div class="term"><div class="tb">Terminal — Administrador<span class="x">— ▢ ✕</span></div><div class="c">
      <span class="p">PS C:\\&gt;</span> ${esc(txt)}<span class="car"></span>${p > 0.75 ? '<br><br><span style="color:#8f8">✔ Concluído</span>' : ""}</div></div>`;
  }
  if (P.tipo === "busca") {
    const txt = P.termo.slice(0, Math.round(ease((p - 0.1) / 0.45) * P.termo.length));
    return `<div class="busca"><div class="caixa">🔍 <span>${esc(txt)}<span class="car"></span></span></div>
      ${p > 0.5 ? `<div class="res"><div class="t">Melhor correspondência</div><div class="r ${cl ? "on" : ""}">${esc(P.termo)}</div>
      <div class="r" style="opacity:.5">Configurações do sistema</div></div>` : ""}</div>` + cursor(880, 640, 560, 330, p, 0.72);
  }
  if (P.tipo === "foto") {
    return `<div class="foto"><img src="${P.src}" style="transform:scale(${1 + 0.12 * p})"></div>`;
  }
  if (P.tipo === "cta") {
    const txt = c.titulo.slice(0, Math.round(ease((p - 0.1) / 0.35) * c.titulo.length));
    return `<div class="cmt"><div class="h">Comentários</div><div class="in"><img src="${AV}">${esc(txt)}<span class="car"></span><span class="env">Publicar</span></div>
      ${p > 0.55 ? `<div class="dm" style="opacity:${ease((p - 0.55) / 0.1)}">Te mandei ${esc(c.print.premio)} no direct 📩</div>` : ""}</div>`;
  }
  return `<div class="cartao"><div class="g">${c.n}</div><div class="d">${esc(c.detalhe || "")}</div></div>`;
}
function quadro(c, i, t, total) {
  const cor = c.tipo === "gancho" ? "#fb923c" : c.tipo === "cta" ? "#a3e635" : CORES[(c.n - 1) % CORES.length];
  document.body.style.setProperty("--cor", cor);
  const p = Math.min(1, t / c.dur), e = ease(t / 0.25);
  $("barra").firstChild.style.width = (100 * total) + "%";
  const soco = c.tipo === "gancho" ? 1.18 - 0.18 * ease(t / 0.35) : 1;
  const tremor = c.tipo === "gancho" && t < 0.3 ? `translate(${Math.sin(t * 90) * 10}px,${Math.cos(t * 70) * 8}px)` : "";
  $("mundo").style.transform = soco > 1.0005 || tremor ? `${tremor} scale(${soco})` : "none";
  const g = c.tipo === "gancho";
  $("gancho").style.display = g ? "block" : "none";
  $("cab").style.display = $("palco").style.display = $("leg").style.display = g ? "none" : "";
  if (g) { legenda(c, t, $("gancho"), 7); return; }
  $("kw").style.display = c.kw ? "block" : "none";  // selo fixo com a palavra-chave durante as dicas
  $("kw").textContent = c.kw ? `Comenta "${c.kw}" 👇` : "";
  $("n").textContent = c.tipo === "cta" ? "↓" : c.n;
  $("titulo").textContent = c.tipo === "cta" ? `Comenta "${c.titulo}"` : c.titulo;
  $("cab").style.transform = `translateX(${(1 - e) * 120}px)`; $("cab").style.opacity = e;
  $("palco").innerHTML = palco(c, p);
  $("palco").style.transform = `translateX(${(1 - e) * 1100}px) rotate(${(1 - e) * 4}deg)`;
  legenda(c, t, $("leg"), 3);
}
</script>"""


ENCODER = _encoder()


def renderizar(trechos: list, pasta: str, avatar: str, duracao: float):
    """Renderiza cenas em c<i>.mp4 (só vídeo). Print pelo CDP: bem mais rápido que page.screenshot."""
    with sync_playwright() as p:
        navegador = p.chromium.launch(args=CFG["args"])
        pagina = navegador.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=ESCALA)
        pagina.set_content(HTML, wait_until="networkidle")
        pagina.evaluate("document.fonts.ready")
        pagina.evaluate("a => preparar(a)", avatar)
        cdp = pagina.context.new_cdp_session(pagina)
        for i, c, q0, q1, inicio in trechos:
            enc = subprocess.Popen(
                [FFMPEG, "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                 "-vf", "scale=out_range=tv,format=yuv420p", *ENCODER,
                 "-r", str(FPS), str(Path(pasta) / f"c{i}.mp4")], stdin=subprocess.PIPE)
            for n in range(q0, q1):
                pagina.evaluate("([c, i, t, tot]) => quadro(c, i, t, tot)", [c, i, n / FPS - inicio, n / FPS / duracao])
                img = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 88, "optimizeForSpeed": True})
                enc.stdin.write(base64.b64decode(img["data"]))
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError(f"ffmpeg falhou na cena {i}")
        navegador.close()


def gerar(post: dict) -> Path:
    cenas, total = cenas_do_post(post)
    if not total:
        sys.exit("O post não tem slides de conteúdo.")
    pid = post["id"]
    destino = ROOT / "saida" / pid / "reels.mp4"
    destino.parent.mkdir(parents=True, exist_ok=True)
    avatar = imagem_data(ROOT / "assets/avatar.jpg")
    musica = ROOT / "assets" / "musica.mp3"

    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d)
        wavs = narrar_clone(cenas, pasta) or [narrar(c, pasta, i) for i, c in enumerate(cenas)]
        (pasta / "lista.txt").write_text("".join(f"file '{w.as_posix()}'\n" for w in wavs), encoding="utf-8")
        voz, audio = pasta / "voz.wav", pasta / "audio.wav"
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                        str(pasta / "lista.txt"), "-c", "copy", str(voz)], check=True)
        mixar(voz, cenas, audio)
        duracao = sum(c["dur"] for c in cenas)
        trechos, t = [], 0.0
        for i, c in enumerate(cenas):  # quadros pelo tempo total pra não acumular atraso
            trechos.append((i, c, math.ceil(t * FPS), math.ceil((t + c["dur"]) * FPS), t))
            t += c["dur"]
        nucleos = min(len(trechos), _nucleos())
        print(f"Modo {MODO} ({_ram_gb():.0f} GB RAM, {os.cpu_count()} núcleos): "
              f"{round(1080 * ESCALA)}x{round(1920 * ESCALA)}, {FPS} fps, {nucleos} Chromium em paralelo, {ENCODER[1]}")
        grupos = [trechos[k::nucleos] for k in range(nucleos)]
        with cf.ProcessPoolExecutor(nucleos) as ex:  # cenas em paralelo, um Chromium por núcleo
            list(ex.map(renderizar, grupos, [str(pasta)] * nucleos, [avatar] * nucleos, [duracao] * nucleos))
        linhas = [f"file '{(pasta / f'c{i}.mp4').as_posix()}'" for i in range(len(cenas))]
        (pasta / "videos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
        entradas = ["-f", "concat", "-safe", "0", "-i", str(pasta / "videos.txt"), "-i", str(audio)]
        mapa = ["-map", "0:v", "-map", "1:a"]
        if musica.is_file():
            entradas += ["-stream_loop", "-1", "-i", str(musica)]
            mapa = ["-filter_complex", "[2:a]volume=0.07[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]"]
        subprocess.run([FFMPEG, "-v", "error", "-y", *entradas, *mapa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", "-shortest", str(destino)], check=True)
        fim = duracao
    print(f"Reels pronto: {destino} ({fim:.0f}s, {len(cenas) - 2} dicas)")
    return destino


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pid = sys.argv[1]
    fila = json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))
    post = next((p for p in fila if p["id"] == pid), None)
    if not post:
        sys.exit(f"Post {pid} não está na fila.json")
    if "--cenas" in sys.argv:  # confere os prints escolhidos sem gerar vídeo
        for c in cenas_do_post(post)[0]:
            pr = {k: v for k, v in c["print"].items() if k != "src"}
            print(c["tipo"], "|", c.get("titulo", "")[:50], "|", pr)
        return
    gerar(post)


if __name__ == "__main__":
    main()

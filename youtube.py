"""Prepara os posts da Comunidade do YouTube (não há API: você cola e agenda à mão).

Uso:
  python youtube.py            # todos os carrosséis já postados no Instagram
  python youtube.py 106 107    # só esses ids
Gera saida/youtube.html com os slides, o texto e o botão Copiar, e abre no navegador.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import webbrowser
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PERFIL = "https://www.instagram.com/dann.tech/"


def limpo(texto: str) -> str:
    return re.sub(r"\*\*|==", "", texto).strip()


def texto_post(p: dict) -> str:
    capa = p["slides"][0]
    gancho = limpo("\n\n".join(x for x in (capa.get("titulo"), capa.get("texto")) if x))
    premio = "o link" if p.get("link_dm") else "o PDF completo"
    kw, link = p["palavra_chave"], p.get("permalink")
    onde = (f"no post do Instagram:\n👉 {link}" if link else
            f"no post do Instagram (está no perfil):\n👉 {PERFIL}")
    return (f"{gancho}\n\n"
            f"Quer {premio}? Comenta \"{kw}\" {onde}\n\n"
            "Comenta lá, não aqui: o direct só responde no Instagram. "
            "Segue o @dann.tech pra receber e conta lá o que achou.")


def quadrados(pid: str) -> Path:
    """O YouTube corta pra 1:1: põe cada slide 4:5 inteiro num quadrado, com fundo desfocado."""
    from PIL import Image, ImageEnhance, ImageFilter

    pasta = ROOT / "saida" / pid
    destino = pasta / "youtube"
    destino.mkdir(exist_ok=True)
    for slide in sorted(pasta.glob("*.jpg")):
        saida = destino / slide.name
        if saida.exists() and saida.stat().st_mtime >= slide.stat().st_mtime:
            continue
        img = Image.open(slide).convert("RGB")
        lado = max(img.size)
        fundo = img.resize((lado, lado)).filter(ImageFilter.GaussianBlur(40))
        fundo = ImageEnhance.Brightness(fundo).enhance(0.6)
        fundo.paste(img, ((lado - img.width) // 2, (lado - img.height) // 2))
        fundo.save(saida, quality=92)
    return destino


def cartao(p: dict) -> str:
    pid = p["id"]
    pasta = quadrados(pid)
    slides = sorted(pasta.glob("*.jpg"))
    minis = "".join(f'<a href="{pid}/youtube/{s.name}" target="_blank"><img src="{pid}/youtube/{s.name}" loading="lazy"></a>'
                    for s in slides)
    aviso = "" if p.get("permalink") else '<p class="aviso">Sem link direto: o texto aponta pro perfil.</p>'
    texto = html.escape(texto_post(p))
    return f"""<section>
<h2>{pid} · {html.escape(p["palavra_chave"])} <small>{p.get("postado_em", "")[:10]}</small></h2>
<div class="slides">{minis}</div>
<p>Pasta das imagens: <code>{html.escape(str(pasta))}</code> <button data-alvo="d{pid}">Copiar pasta</button></p>
<textarea id="d{pid}" hidden>{html.escape(str(pasta))}</textarea>
{aviso}
<textarea id="t{pid}" rows="11">{texto}</textarea>
<button data-alvo="t{pid}">Copiar texto</button>
</section>"""


def pagina(posts: list) -> str:
    return """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Comunidade do YouTube</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font:16px system-ui;background:#111;color:#eee;max-width:900px;margin:auto;padding:16px}
section{border:1px solid #333;border-radius:10px;padding:16px;margin:16px 0}
.slides{display:flex;gap:8px;overflow-x:auto}.slides img{height:200px;border-radius:6px}
textarea{width:100%;box-sizing:border-box;background:#1b1b1b;color:#eee;border:1px solid #444;border-radius:6px;padding:8px}
button{padding:8px 14px;margin-top:6px;cursor:pointer}code{word-break:break-all}.aviso{color:#fb3}
</style>
<h1>Comunidade do YouTube</h1>
<p>Criar → Criar post → Imagem (slides na ordem) → colar o texto → Agendar, 1 por dia.</p>
""" + "\n".join(cartao(p) for p in posts) + """
<script>
document.addEventListener("click", async e => {
  const b = e.target.closest("button[data-alvo]");
  if (!b) return;
  const t = document.getElementById(b.dataset.alvo);
  try { await navigator.clipboard.writeText(t.value); }
  catch { t.hidden = false; t.select(); document.execCommand("copy"); }
  b.textContent = "Copiado";
});
</script></html>"""


def publicar(ids: list):
    """Sobe as imagens 1:1 na release do mês e grava texto + links no fila.json (youtube.html lê)."""
    caminho = ROOT / "fila.json"
    fila = json.loads(caminho.read_text(encoding="utf-8"))
    repo = os.environ.get("GITHUB_REPOSITORY", "DannRoch4/carrosseis-dann-tech")
    tag = f"midia-{datetime.now(timezone.utc):%Y-%m}"
    for p in (p for p in fila if p["id"] in ids):
        pid = p["id"]
        if not list((ROOT / "saida" / pid).glob("*.jpg")):
            subprocess.run([sys.executable, str(ROOT / "render.py"), pid], check=True, cwd=ROOT)
        slides = sorted(quadrados(pid).glob("*.jpg"))
        with tempfile.TemporaryDirectory() as d:
            arquivos = [Path(shutil.copy(s, Path(d) / f"{pid}-yt-{s.name}")) for s in slides]
            pacote = Path(d) / f"{pid}-youtube.zip"
            with zipfile.ZipFile(pacote, "w") as z:
                for a in arquivos:
                    z.write(a, a.name)
            subprocess.run(["gh", "release", "upload", tag, *map(str, arquivos), str(pacote),
                            "--clobber", "--repo", repo], check=True)
        base = f"https://github.com/{repo}/releases/download/{tag}"
        p["youtube"] = {"texto": texto_post(p), "zip": f"{base}/{pid}-youtube.zip",
                        "imagens": [f"{base}/{a.name}" for a in arquivos]}
        print(f"YouTube {pid}: {len(slides)} imagens prontas")
    caminho.write_text(json.dumps(fila, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    if sys.argv[1:2] == ["--publicar"]:
        return publicar(sys.argv[2:])
    fila = json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))
    ids = [a for a in sys.argv[1:] if a != "--sem-abrir"]
    posts = [p for p in fila if (p["id"] in ids if ids else p.get("status") == "postado")]
    posts.sort(key=lambda p: p.get("postado_em", ""), reverse=True)
    if not posts:
        sys.exit("Nenhum post encontrado.")
    for p in posts:
        if not list((ROOT / "saida" / p["id"]).glob("*.jpg")):
            subprocess.run([sys.executable, str(ROOT / "render.py"), p["id"]], check=True, cwd=ROOT)
    destino = ROOT / "saida" / "youtube.html"
    destino.write_text(pagina(posts), encoding="utf-8")
    print(f"{len(posts)} posts em {destino}")
    if "--sem-abrir" not in sys.argv:
        webbrowser.open(destino.as_uri())


if __name__ == "__main__":
    main()

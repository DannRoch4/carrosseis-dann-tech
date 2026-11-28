"""Gera os slides de um carrossel da fila.json como JPEG 1080x1350.

Uso:
  python render.py 001          # gera o carrossel com id 001
  python render.py --proximo    # gera o próximo "pendente" (usado no GitHub Actions)

Saída: saida/<id>/01.jpg, 02.jpg, ... e saida/<id>/<id>.pdf
"""
import asyncio
import base64
import html
import json
import os
import re
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
W, H = 1080, 1350

SELO = (
    '<svg class="selo" viewBox="0 0 24 24"><path fill="#1D9BF0" d="M22.25 12c0-1.43-.88-2.67-2.19-3.34'
    '.46-1.39.2-2.9-.81-3.91s-2.52-1.27-3.91-.81C14.68 2.63 13.43 1.75 12 1.75s-2.67.88-3.33 2.19c-1.4-.46'
    '-2.91-.2-3.92.81s-1.26 2.52-.8 3.91C2.64 9.33 1.75 10.57 1.75 12s.89 2.67 2.2 3.34c-.46 1.39-.21 2.9.8'
    ' 3.91s2.52 1.26 3.91.81c.67 1.31 1.91 2.19 3.34 2.19s2.68-.88 3.34-2.19c1.39.45 2.9.2 3.91-.81s1.27-2.52'
    '.81-3.91c1.31-.67 2.19-1.91 2.19-3.34z"/><path fill="#fff" d="M10.54 16.4 6.9 12.77l1.42-1.42 2.17'
    ' 2.18 4.8-5.23 1.47 1.36z"/></svg>'
)

BANDEIRA = (
    '<svg class="bandeira" viewBox="0 0 28 20"><rect width="28" height="20" rx="2" fill="#229E45"/>'
    '<path d="M14 2.5 25.5 10 14 17.5 2.5 10z" fill="#F8E509"/><circle cx="14" cy="10" r="4.6" fill="#2B49A3"/>'
    '<path d="M9.6 9.1c2.9-.4 6.2.3 8.7 1.9" stroke="#fff" stroke-width=".9" fill="none"/></svg>'
)


def formatar(texto: str) -> str:
    """**negrito**, ==destaque==, linha em branco = parágrafo novo."""
    s = html.escape(texto)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"==(.+?)==", r'<span class="hl">\1</span>', s)
    paragrafos = [p.replace("\n", "<br>") for p in s.split("\n\n")]
    return "".join(f"<p>{p}</p>" for p in paragrafos)


def avatar_html(cfg: dict) -> str:
    caminho = ROOT / cfg.get("avatar", "")
    if cfg.get("avatar") and caminho.is_file():
        mime = "image/png" if caminho.suffix.lower() == ".png" else "image/jpeg"
        dados = base64.b64encode(caminho.read_bytes()).decode()
        return f'<img class="avatar" src="data:{mime};base64,{dados}">'
    inicial = html.escape((cfg.get("nome") or "?")[0].upper())
    return f'<div class="avatar vazio">{inicial}</div>'


def slide_html(cfg: dict, slide: dict, rodape: str | None) -> str:
    fonte = cfg.get("fonte", "Inter")
    titulo = f'<h1>{formatar(slide["titulo"])}</h1>' if slide.get("titulo") else ""
    rod = f'<div class="rodape">{formatar(rodape)}</div>' if rodape else ""
    nome_extra = (SELO if cfg.get("verificado") else "") + (BANDEIRA if cfg.get("bandeira_brasil") else "")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family={fonte.replace(' ', '+')}:wght@400;500;600;700&display=block" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;background:{cfg['cor_fundo']};overflow:hidden}}
body{{font-family:'{fonte}',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;color:{cfg['cor_texto']};
  -webkit-font-smoothing:antialiased}}
.slide{{position:absolute;inset:0;padding:150px 110px 190px;display:flex;flex-direction:column;justify-content:center}}
.topo{{display:flex;align-items:center;gap:26px;margin-bottom:50px}}
.avatar{{width:112px;height:112px;border-radius:50%;object-fit:cover;flex:none}}
.vazio{{background:#d9d4ca;display:flex;align-items:center;justify-content:center;font-size:52px;font-weight:600;color:#fff}}
.nome{{display:flex;align-items:center;gap:10px;font-size:38px;font-weight:600;color:#1a1a1a}}
.selo{{width:36px;height:36px}} .bandeira{{width:40px;height:29px;margin-left:4px}}
.usuario{{font-size:33px;color:{cfg['cor_secundaria']};margin-top:2px}}
.corpo{{font-size:var(--fs);line-height:1.45}}
.corpo h1{{font-size:calc(var(--fs) * 1.12);font-weight:500;color:#1a1a1a;margin-bottom:.6em;line-height:1.3}}
.corpo p+p{{margin-top:1.05em}}
.corpo b{{font-weight:700}}
.hl{{color:{cfg['cor_destaque']};font-weight:600}}
.rodape{{position:absolute;left:110px;right:110px;bottom:95px;font-size:38px;line-height:1.35}}
</style></head><body><div class="slide">
<div class="topo">{avatar_html(cfg)}<div><div class="nome">{html.escape(cfg['nome'])}{nome_extra}</div>
<div class="usuario">@{html.escape(cfg['usuario'])}</div></div></div>
<div class="corpo" style="--fs:{cfg.get('tamanho_fonte', 46)}px">{titulo}{formatar(slide.get('texto', ''))}</div>
</div>{rod}
<script>
// diminui a fonte até o texto caber no slide
document.fonts.ready.then(()=>{{
  const s=document.querySelector('.slide'),c=document.querySelector('.corpo');
  let fs=parseFloat(c.style.getPropertyValue('--fs'));
  while(s.scrollHeight>s.clientHeight && fs>26){{fs-=1;c.style.setProperty('--fs',fs+'px')}}
  document.body.dataset.pronto='1';
}});
</script></body></html>"""


def pdf_html(cfg: dict, arquivos: list[Path]) -> str:
    """Slides como páginas + página final com links. A URL fica escondida atrás do botão."""
    fonte = cfg.get("fonte", "Inter")
    paginas = "".join(
        f'<div class="pg"><img src="data:image/jpeg;base64,{base64.b64encode(a.read_bytes()).decode()}"></div>'
        for a in arquivos)
    cards = "".join(
        f'<a class="card" href="{html.escape(l["url"], quote=True)}" style="--c:{l.get("cor", cfg["cor_destaque"])}">'
        f'<div><div class="t">{html.escape(l["titulo"])}</div><div class="d">{html.escape(l.get("descricao", ""))}</div></div>'
        f'<div class="seta">&rarr;</div></a>'
        for l in cfg.get("links_pdf", []))
    links = "" if not cards else f"""<div class="pg links"><div class="slide">
<div class="topo">{avatar_html(cfg)}<div><div class="nome">{html.escape(cfg['nome'])}</div>
<div class="usuario">@{html.escape(cfg['usuario'])}</div></div></div>
<h2>{html.escape(cfg.get('links_pdf_titulo', 'Links'))}</h2>{cards}
<p class="toque">Toque nos botões para abrir.</p></div></div>"""
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family={fonte.replace(' ', '+')}:wght@400;500;600;700&display=block" rel="stylesheet">
<style>
@page{{size:{W}px {H}px;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'{fonte}',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;color:{cfg['cor_texto']}}}
.pg{{width:{W}px;height:{H}px;overflow:hidden;page-break-after:always;position:relative}}
.pg>img{{display:block;width:{W}px;height:{H}px}}
.links{{background:{cfg['cor_fundo']}}}
.slide{{position:absolute;inset:0;padding:130px 110px;display:flex;flex-direction:column;justify-content:center}}
.topo{{display:flex;align-items:center;gap:26px;margin-bottom:56px}}
.avatar{{width:112px;height:112px;border-radius:50%;object-fit:cover;flex:none}}
.vazio{{background:#d9d4ca;display:flex;align-items:center;justify-content:center;font-size:52px;color:#fff}}
.nome{{font-size:38px;font-weight:600;color:#1a1a1a}}
.usuario{{font-size:33px;color:{cfg['cor_secundaria']}}}
h2{{font-size:52px;font-weight:600;color:#1a1a1a;margin-bottom:44px}}
.card{{display:flex;align-items:center;justify-content:space-between;gap:24px;text-decoration:none;color:inherit;
  background:#fff;border-radius:28px;padding:28px 40px;margin-bottom:20px;border-left:14px solid var(--c);
  box-shadow:0 4px 18px rgba(0,0,0,.07)}}
.t{{font-size:38px;font-weight:600;color:#1a1a1a}}
.d{{font-size:29px;color:{cfg['cor_secundaria']};margin-top:6px}}
.seta{{font-size:52px;font-weight:700;color:var(--c)}}
.toque{{font-size:28px;color:{cfg['cor_secundaria']};margin-top:18px;text-align:center}}
</style></head><body>{paginas}{links}</body></html>"""


def final_html(cfg: dict) -> str:
    """Último slide automático de TODO carrossel: seguir + compartilhar + YouTube/promo/programa."""
    sf = cfg.get("slide_final", {})
    fonte = cfg.get("fonte", "Inter")
    pedidos = "".join(
        f'<div class="pedido"><span class="num">{i}</span><span>{formatar(t)[3:-4]}</span></div>'
        for i, t in enumerate(sf.get("pedidos", []), 1))
    cards = "".join(
        f'<div class="card" style="--c:{l.get("cor", cfg["cor_destaque"])}"><div class="t">{html.escape(l["titulo"])}</div>'
        f'<div class="d">{html.escape(l["texto_slide"])}</div></div>'
        for l in cfg.get("links_pdf", []) if l.get("texto_slide"))
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family={fonte.replace(' ', '+')}:wght@400;500;600;700&display=block" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;background:{cfg['cor_fundo']};overflow:hidden}}
body{{font-family:'{fonte}',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;color:{cfg['cor_texto']}}}
.slide{{position:absolute;inset:0;padding:110px 110px;display:flex;flex-direction:column;justify-content:center}}
.topo{{display:flex;align-items:center;gap:26px;margin-bottom:46px}}
.avatar{{width:112px;height:112px;border-radius:50%;object-fit:cover;flex:none}}
.vazio{{background:#d9d4ca;display:flex;align-items:center;justify-content:center;font-size:52px;color:#fff}}
.nome{{font-size:38px;font-weight:600;color:#1a1a1a}}
.usuario{{font-size:33px;color:{cfg['cor_secundaria']}}}
h2{{font-size:50px;font-weight:600;color:#1a1a1a;margin-bottom:30px}}
.pedido{{display:flex;align-items:center;gap:24px;font-size:42px;margin-bottom:22px}}
.num{{flex:none;width:64px;height:64px;border-radius:50%;background:{cfg['cor_destaque']};color:#fff;
  display:flex;align-items:center;justify-content:center;font-weight:700;font-size:34px}}
.hl{{color:{cfg['cor_destaque']};font-weight:600}}
h3{{font-size:34px;font-weight:600;color:{cfg['cor_secundaria']};margin:34px 0 20px}}
.card{{background:#fff;border-radius:24px;padding:22px 34px;margin-bottom:16px;border-left:12px solid var(--c);
  box-shadow:0 4px 18px rgba(0,0,0,.07)}}
.t{{font-size:36px;font-weight:600;color:#1a1a1a}}
.d{{font-size:30px;color:var(--c);font-weight:600;margin-top:4px}}
</style></head><body><div class="slide">
<div class="topo">{avatar_html(cfg)}<div><div class="nome">{html.escape(cfg['nome'])}</div>
<div class="usuario">@{html.escape(cfg['usuario'])}</div></div></div>
<h2>{html.escape(sf.get('titulo', 'Curtiu?'))}</h2>{pedidos}
<h3>{html.escape(sf.get('subtitulo', 'Mais conteúdo:'))}</h3>{cards}
</div><script>document.fonts.ready.then(()=>document.body.dataset.pronto='1')</script></body></html>"""


async def renderizar(post: dict, cfg: dict) -> list[Path]:
    slides = post["slides"]
    if not 1 <= len(slides) <= 9:
        sys.exit(f"Post {post['id']}: precisa ter de 1 a 9 slides (tem {len(slides)}); o 10º é o final automático.")
    pasta = ROOT / "saida" / post["id"]
    pasta.mkdir(parents=True, exist_ok=True)
    for antigo in pasta.glob("*.jpg"):
        antigo.unlink()
    arquivos = []
    async with async_playwright() as p:
        nav = await p.chromium.launch()
        pagina = await nav.new_page(viewport={"width": W, "height": H})
        for i, slide in enumerate(slides, 1):
            rodape = post.get("rodape") if i > 1 else None
            await pagina.set_content(slide_html(cfg, slide, rodape), wait_until="networkidle")
            await pagina.wait_for_selector("body[data-pronto='1']", timeout=15000)
            destino = pasta / f"{i:02d}.jpg"
            await pagina.screenshot(path=str(destino), type="jpeg", quality=92)
            arquivos.append(destino)
        if cfg.get("slide_final"):
            await pagina.set_content(final_html(cfg), wait_until="networkidle")
            await pagina.wait_for_selector("body[data-pronto='1']", timeout=15000)
            destino = pasta / f"{len(arquivos) + 1:02d}.jpg"
            await pagina.screenshot(path=str(destino), type="jpeg", quality=92)
            arquivos.append(destino)
        # PDF (o que o bot de DM manda): slides + página final com links clicáveis
        await pagina.set_content(pdf_html(cfg, arquivos), wait_until="networkidle")
        await pagina.pdf(path=str(pasta / f"{post['id']}.pdf"), width=f"{W}px", height=f"{H}px",
                         print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await nav.close()
    return arquivos


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    fila = json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))
    alvo = sys.argv[1]
    if alvo == "--proximo":
        post = next((p for p in fila if p.get("status") == "pendente"), None)
    else:
        post = next((p for p in fila if p["id"] == alvo), None)
    if post is None:
        print("Nada para gerar.")
        return
    arquivos = asyncio.run(renderizar(post, cfg))
    print(f"Post {post['id']}: {len(arquivos)} slides em saida/{post['id']}/")
    saida_gh = os.environ.get("GITHUB_OUTPUT")
    if saida_gh:
        with open(saida_gh, "a", encoding="utf-8") as f:
            f.write(f"id={post['id']}\n")


if __name__ == "__main__":
    main()

"""Gera o site danntechbr.vercel.app a partir do fila.json e do reels.json (pasta site/public, não vai pro git).

Uso: python site.py            (gera site/public)
     python site.py --deploy   (gera e publica na Vercel: projeto "danntech", pasta site/)
     python site.py --deploy-se-mudou   (só publica se as páginas mudaram; usado pela tarefa "Socialpost Reels")

Cada palavra-chave vira uma página /<palavra> com o passo a passo aberto (bom pro Google) e um formulário
(e-mail + WhatsApp + consentimento) que libera a entrega da DM: PDF, links e passo a passo completo.
?o=tiktok / ?o=youtube na URL marca a origem do contato. O formulário fala com site/api/lead.py.
"""
import html
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "site" / "public"
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
LINKS = {l["titulo"]: l["url"] for l in CFG["links_pdf"]}
YT = next(u for t, u in LINKS.items() if "YouTube" in t or "canal" in t)
IG = next(u for t, u in LINKS.items() if "Instagram" in t)
DOMINIO = "danntechbr.vercel.app"


def slug(kw: str) -> str:
    return unicodedata.normalize("NFKD", kw).encode("ascii", "ignore").decode().lower()


def marca(t: str) -> str:
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"==(.+?)==", r"<mark>\1</mark>", t).replace("\n", "<br>")


CSS = """*{box-sizing:border-box;margin:0}body{font-family:Inter,system-ui,'Segoe UI',sans-serif;background:#070a12;color:#eef2f8;line-height:1.55}
a{color:#38bdf8}main{max-width:680px;margin:0 auto;padding:28px 20px 60px}
.top{display:flex;align-items:center;gap:12px;font-weight:800}.top img{width:44px;height:44px;border-radius:50%;border:2px solid #38bdf8}
h1{font-size:34px;line-height:1.15;margin:26px 0 10px;letter-spacing:-.5px}mark{background:none;color:#38bdf8}
.sub{opacity:.75;margin-bottom:26px}.passo{background:#0f1522;border:1px solid #1e2b3d;border-radius:16px;padding:18px 20px;margin:12px 0}
.passo small{display:inline-block;background:#38bdf8;color:#04121c;font-weight:900;border-radius:8px;padding:2px 10px;margin-bottom:8px;letter-spacing:1px;text-transform:uppercase;font-size:12px}
.passo h3{font-size:19px;margin-bottom:4px}.box{background:linear-gradient(160deg,#0f2235,#0b1220);border:2px solid #38bdf8;border-radius:20px;padding:24px;margin:30px 0}
.box h2{font-size:24px;margin-bottom:6px}label{display:block;font-weight:700;margin:14px 0 6px;font-size:14px}
input[type=email],input[type=tel],input[type=text]{width:100%;padding:14px;border-radius:12px;border:1px solid #2b3b52;background:#060a12;color:#fff;font-size:16px}
.ck{display:flex;gap:10px;align-items:flex-start;font-weight:500;font-size:13px;opacity:.9}.ck input{margin-top:3px;width:18px;height:18px}
button,.bt{display:block;width:100%;text-align:center;margin-top:16px;padding:16px;border:0;border-radius:14px;background:#38bdf8;color:#04121c;font-weight:900;font-size:17px;cursor:pointer;text-decoration:none}
.bt.sec{background:#1c2636;color:#fff}.erro{color:#f87171;margin-top:10px;font-weight:700}.oculto{position:absolute;left:-9999px}
.ent{white-space:pre-line;background:#060a12;border-radius:12px;padding:16px;margin-top:14px}.seg{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.seg a{margin:0}.yt{background:#ff0033!important;color:#fff!important}.ig{background:#d62976!important;color:#fff!important}
footer{opacity:.55;font-size:13px;margin-top:40px}.lista a{display:block;padding:14px 16px;border:1px solid #1e2b3d;border-radius:14px;margin:10px 0;text-decoration:none;color:#eef2f8}
.lista b{color:#38bdf8}"""

def pagina(titulo: str, corpo: str, desc: str = "") -> str:
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(titulo)} | Dann Tech</title><meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(titulo)}"><meta property="og:description" content="{html.escape(desc)}">
<link rel="icon" href="/avatar.jpg"><style>{CSS}</style></head><body><main>
<a class="top" href="/" style="text-decoration:none;color:inherit"><img src="/avatar.jpg" alt="">Dann Tech <span style="opacity:.6;font-weight:500">@dann.tech</span></a>
{corpo}
<footer>Dann Tech · <a href="/politica/">Privacidade</a> · <a href="{IG}">Instagram</a> · <a href="{YT}">YouTube</a></footer></main></body></html>"""


SEGUIR = f"""<div class="seg" style="margin-top:14px"><a class="bt yt" href="{YT}">Inscrever no YouTube</a><a class="bt ig" href="{IG}">Seguir no Instagram</a></div>"""

FORM = """<div class="box" id="box"><h2>Recebe o guia completo</h2><p class="sub" style="margin:0">{oferta}</p>
<form id="f"><label>Nome <span style="opacity:.6;font-weight:500">(opcional)</span></label><input type="text" name="nome" autocomplete="given-name" maxlength="60" placeholder="Seu nome">
<label>E-mail</label><input type="email" name="email" required autocomplete="email" placeholder="voce@email.com">
<label>WhatsApp com DDD <span style="opacity:.6;font-weight:500">(opcional)</span></label><input type="tel" name="telefone" autocomplete="tel" placeholder="(11) 91234-5678">
<input class="oculto" name="site" tabindex="-1" autocomplete="off">
<label class="ck"><input type="checkbox" name="consentimento" required>Aceito receber conteúdos e novidades do Dann Tech por e-mail (e WhatsApp, se informei). Posso sair quando quiser. <a href="/politica/">Privacidade</a></label>
<button>Quero o guia</button><p class="erro" id="erro"></p></form></div>
<script>
const f=document.getElementById("f"),rf=document.referrer.includes(location.host)?"":document.referrer.replace(/^https?:\\/\\/(www\\.)?([^./]+).*/,"$2"),o=new URLSearchParams(location.search).get("o")||rf||"site";
f.onsubmit=async e=>{e.preventDefault();const b=f.querySelector("button");b.disabled=true;b.textContent="Enviando...";
const d=Object.fromEntries(new FormData(f));d.consentimento=f.consentimento.checked;d.palavra="{kw}";d.origem=o;d.titulo=document.title.split(" | ")[0];
try{const r=await fetch("/api/lead",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify(d)});const j=await r.json();
if(!j.ok)throw new Error(j.erro||"Erro");const en=j.entrega;let h="<h2>Pronto! Aqui está 👇</h2>"+(j.email_enviado?"<p class='sub' style='margin:6px 0 0'>Também mandei pro seu e-mail (olha o spam se não achar).</p>":"");
if(en.texto)h+=`<div class="ent">${en.texto.replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]))}</div>`;
if(en.pdf)h+=`<a class="bt" href="${en.pdf}" download>Baixar o PDF</a>`;
for(const x of en.botoes||[])h+=`<a class="bt sec" href="${x.url}">${x.botao}</a>`;
if(en.dtboost)h+=`<div class="passo" style="margin-top:18px;border-color:#2b6be2"><h3>Quer deixar o PC ainda melhor, além dessa dica?</h3><p>{dt}</p><a class="bt sec" href="https://dtboost.pages.dev/">Conhecer o DT Boost</a></div>`;
h+=`<p style="margin-top:20px;font-weight:800">Tem dica nova todo dia:</p>{seguir}`;
document.getElementById("box").innerHTML=h;}catch(err){document.getElementById("erro").textContent=err.message;b.disabled=false;b.textContent="Quero o guia";}};
</script>"""


def itens():
    reels = json.loads((ROOT / "reels.json").read_text(encoding="utf-8"))
    fila = json.loads((ROOT / "fila.json").read_text(encoding="utf-8"))
    vistos = set()
    for r in reels:  # Reels de roteiro primeiro (é o que vai pro TikTok/Shorts)
        if r.get("fonte") == "roteiro" and r.get("status") in ("pendente", "postado") and r.get("cenas"):
            passos = [(c.get("rotulo", ""), c["titulo"], c["fala"]) for c in r["cenas"][1:] if (c.get("visual") or {}).get("tipo") not in ("perfil", "cta", "flash")]
            yield r["palavra_chave"], r["cenas"][0]["titulo"], r["cenas"][0]["fala"], passos, "PDF com o passo a passo completo e os links.", r.get("link_dm") or {}, ""
    for p in fila:
        if p.get("palavra_chave") and p.get("status") in ("pendente", "postado"):
            s = p["slides"]
            passos = [("", x.get("titulo", ""), x.get("texto", "")) for x in s[1:]]
            pdf_passos = passos + [("Bônus", x.get("titulo", ""), x.get("texto", "")) for x in p.get("pdf_extra") or []]
            yield (p["palavra_chave"], s[0]["texto"].split("\n")[0], s[0]["texto"], (passos, pdf_passos),
                   "PDF completo com os bônus que não couberam no post.", p.get("link_dm") or {}, p.get("pdf_url", ""))


DT_TXT = ("O DT Boost é o otimizador do canal Dann Tech pra Windows 10 e 11: acha o desempenho que o PC está perdendo, "
          "corrige só o que você marcar, mede antes e depois e desfaz tudo. Grátis.")
PDF_CSS = """*{box-sizing:border-box;margin:0}body{font-family:Inter,'Segoe UI',Arial,sans-serif;color:#0f172a;font-size:13.5px;line-height:1.55}
.cab{display:flex;align-items:center;gap:12px;border-bottom:3px solid #0ea5e9;padding-bottom:12px}.cab img{width:46px;height:46px;border-radius:50%}
.cab b{font-size:16px}.cab span{color:#64748b}h1{font-size:26px;line-height:1.2;margin:20px 0 8px}mark{background:none;color:#0284c7}
.sub{color:#475569;margin-bottom:16px}.p{border:1px solid #e2e8f0;border-left:5px solid #0ea5e9;border-radius:10px;padding:12px 14px;margin:10px 0;page-break-inside:avoid}
.p small{font-weight:800;color:#0284c7;text-transform:uppercase;font-size:10.5px;letter-spacing:1px}.p h3{font-size:15px;margin:2px 0}
h2{font-size:18px;margin:22px 0 8px}.box{background:#f1f5f9;border-radius:10px;padding:14px;white-space:pre-line;page-break-inside:avoid}
a{color:#0284c7;font-weight:700}.l{margin:6px 0}.dt{margin-top:22px;border:2px solid #2b6be2;border-radius:12px;padding:14px;page-break-inside:avoid}
.rod{margin-top:26px;border-top:1px solid #e2e8f0;padding-top:12px;color:#475569}"""


def pdf_html(gancho, intro, passos, ln, avatar):
    bts = [b for b in ln.get("botoes") or ([ln] if ln.get("url") else []) if b.get("url")]
    dt = any("dtboost" in b["url"] for b in bts)
    links = [b for b in bts if "dtboost" not in b["url"]]
    texto = re.sub(r"^Pronto, aqui está 👇\s*", "", ln.get("texto", ""))
    h = (f"<div class='cab'><img src='{avatar}'><div><b>Dann Tech</b> <span>@dann.tech</span><br><span>{DOMINIO}</span></div></div>"
         f"<h1>{marca(gancho)}</h1><p class='sub'>{marca(intro)}</p>")
    h += "".join(f"<div class='p'>{f'<small>{html.escape(r)}</small>' if r else ''}<h3>{marca(t)}</h3><p>{marca(f)}</p></div>" for r, t, f in passos)
    if texto:
        h += f"<div style='page-break-inside:avoid'><h2>Passo a passo completo</h2><div class='box'>{html.escape(texto)}</div></div>"
    if links:
        h += "<h2>Links</h2>" + "".join(f"<p class='l'>{html.escape(b.get('botao', 'Link'))}: <a href='{html.escape(b['url'])}'>{html.escape(b['url'])}</a></p>" for b in links)
    if dt:
        h += f"<div class='dt'><b>Quer deixar o PC ainda melhor, além dessa dica?</b><p>{DT_TXT}</p><p class='l'><a href='https://dtboost.pages.dev/'>dtboost.pages.dev</a></p></div>"
    h += f"<div class='rod'>Tem dica nova todo dia: <a href='{YT}'>canal Dann Tech no YouTube</a> · <a href='{IG}'>@dann.tech no Instagram</a></div>"
    return f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><style>{PDF_CSS}</style></head><body>{h}</body></html>"


def gerar_pdfs(pdfs):
    from playwright.sync_api import sync_playwright
    import base64
    (OUT / "pdf").mkdir(exist_ok=True)
    av = "data:image/jpeg;base64," + base64.b64encode((ROOT / CFG["avatar"]).read_bytes()).decode()
    with sync_playwright() as p:
        nav = p.chromium.launch(); pg = nav.new_page()
        for s, gancho, intro, passos, ln in pdfs:
            pg.set_content(pdf_html(gancho, intro, passos, ln, av))
            pg.pdf(path=str(OUT / "pdf" / f"{s}.pdf"), format="A4", print_background=True, margin={"top": "16mm", "bottom": "16mm", "left": "14mm", "right": "14mm"})
        nav.close()


def gerar():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copy(ROOT / CFG["avatar"], OUT / "avatar.jpg")
    lista, feitos = [], set()
    pdfs = []
    for kw, gancho, intro, passos, oferta, ln, pdf_url in itens():
        passos, pdf_passos = passos if isinstance(passos, tuple) else (passos, passos)
        s = slug(kw)
        if s in feitos:
            continue
        feitos.add(s)
        titulo = re.sub(r"==|\*\*", "", gancho)
        corpo = f"<h1>{marca(gancho)}</h1><p class='sub'>{marca(intro)}</p>" + "".join(
            f"<div class='passo'>{f'<small>{html.escape(r)}</small>' if r else ''}<h3>{marca(t)}</h3><p>{marca(f)}</p></div>" for r, t, f in passos)
        corpo += FORM.replace("{oferta}", html.escape(oferta)).replace("{kw}", kw).replace("{seguir}", SEGUIR.replace("`", "")).replace("{dt}", DT_TXT)
        (OUT / s).mkdir()
        (OUT / s / "index.html").write_text(pagina(titulo, corpo, re.sub(r"==|\*\*", "", intro)[:160]), encoding="utf-8")
        lista.append((s, titulo))
        if not pdf_url:
            pdfs.append((s, gancho, intro, pdf_passos, ln))
    corpo = "<h1>Dicas de <mark>Windows, PC e IA</mark></h1><p class='sub'>Escolhe o assunto do vídeo que você viu:</p><div class='lista'>" + "".join(
        f"<a href='/{s}/'><b>/{s}</b><br>{html.escape(t)}</a>" for s, t in lista) + "</div>" + SEGUIR
    gerar_pdfs(pdfs)
    (OUT / "index.html").write_text(pagina("Dann Tech", corpo, "Dicas de Windows, PC e IA do Dann Tech."), encoding="utf-8")
    (OUT / "politica").mkdir(exist_ok=True)
    priv = """<h1>Privacidade</h1><p class='sub'>Como o Dann Tech usa os seus dados (LGPD).</p>
<div class='passo'><h3>O que guardamos</h3><p>E-mail, nome e WhatsApp (se você informar), o assunto da página e a data em que você pediu o material.</p></div>
<div class='passo'><h3>Pra quê</h3><p>Entregar o material pedido e mandar conteúdos e novidades do Dann Tech, como dicas, vídeos, programas e ofertas. Nunca vendemos nem passamos seus dados pra terceiros.</p></div>
<div class='passo'><h3>Onde fica</h3><p>Em armazenamento privado da Vercel e na ferramenta de e-mail Brevo, só com acesso do Dann Tech.</p></div>
<div class='passo'><h3>Sair ou apagar</h3><p>Todo e-mail tem link pra sair. Pra apagar seus dados, manda mensagem no direct do <a href='""" + IG + """'>@dann.tech</a> com o e-mail usado.</p></div>"""
    (OUT / "politica" / "index.html").write_text(pagina("Privacidade", priv, "Política de privacidade do Dann Tech."), encoding="utf-8")
    print(f"{len(lista)} páginas em {OUT}")
    import redes
    print(f"{redes.atualizar()} textos de TikTok/Shorts atualizados")


def assinatura() -> str:
    import hashlib
    h = hashlib.sha1()
    for p in sorted(OUT.rglob("*.html")):
        h.update(p.as_posix().encode() + p.read_bytes())
    return h.hexdigest()


def python_com_playwright():
    """Os PDFs precisam do Playwright; o python do PATH às vezes é o venv da voz (sem ele): troca pro que tem."""
    import importlib.util
    import os
    if importlib.util.find_spec("playwright"):
        return
    for py in (Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Python/Python312/python.exe", Path.home() / ".local/bin/python3.12.exe"):
        if py.is_file():
            sys.exit(subprocess.run([str(py), "-X", "utf8", __file__, *sys.argv[1:]]).returncode)
    sys.exit("Playwright não encontrado: pip install playwright && playwright install chromium")


if __name__ == "__main__":
    python_com_playwright()
    gerar()
    marca_deploy = ROOT / "site" / ".vercel" / "ultimo-deploy.txt"
    if "--deploy" in sys.argv or ("--deploy-se-mudou" in sys.argv and (not marca_deploy.is_file() or marca_deploy.read_text() != assinatura())):
        r = subprocess.run("vercel deploy --prod --yes", cwd=ROOT / "site", shell=True, check=True, capture_output=True, text=True)
        url = re.findall(r"https://danntech-[a-z0-9]+-[a-z0-9]+\.vercel\.app", r.stdout + r.stderr)[-1]
        subprocess.run(f"vercel alias set {url} {DOMINIO}", cwd=ROOT / "site", shell=True, check=True)
        marca_deploy.write_text(assinatura())
        print("Site publicado em https://" + DOMINIO)

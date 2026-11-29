"""Anúncio vertical do DT Boost (Reels e Shorts), animado e narrado. Não publica.

Uso: python reels_dtboost.py   ->  saida/dtboost/dtboost.mp4
Só afirma o que está em https://dtboost.pages.dev/ (sem número de FPS não medido).
Preço mudou no site? Atualizar a cena "preco".
"""
import base64
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from reels_motion import FFMPEG, FPS, ROOT, narrar

CENAS = [
    {"id": "gancho", "fala": "Seu PC está rendendo menos do que você pagou. E você nem sabe."},
    {"id": "hz", "fala": "Monitor de 144 hertz rodando a 60."},
    {"id": "itens", "fala": "Memória abaixo da velocidade, pente no canal errado, cabo na placa-mãe."},
    {"id": "app", "fala": "O DT Boost encontra isso no seu computador, de graça."},
    {"id": "prova", "fala": "E mede antes e depois. Se não passou da variação normal, ele não chama de ganho."},
    {"id": "volta", "fala": "Você marca o que quer mudar, e tudo volta com um clique."},
    {"id": "preco", "fala": "O diagnóstico é grátis. O Pro anual sai por 4 reais e 92 por mês."},
    {"id": "cta", "fala": "Baixa o DT Boost agora e descobre o que o seu PC está perdendo."},
]

HTML = """<!doctype html><meta charset="utf-8"><style>
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:#070b10;color:#fff;font-family:'Segoe UI',system-ui,sans-serif}
#fundo{position:absolute;inset:-250px;background:radial-gradient(circle at 50% 42%,var(--cor) 0%,transparent 52%),
 linear-gradient(#ffffff0d 2px,transparent 2px) 0 0/96px 96px,linear-gradient(90deg,#ffffff0d 2px,transparent 2px) 0 0/96px 96px;opacity:.75}
#barra{position:absolute;top:0;left:0;height:12px;background:var(--cor)}
#marca{position:absolute;top:170px;width:100%;display:flex;justify-content:center;align-items:center;gap:18px;font-size:40px;font-weight:800}
#marca img{width:68px;height:68px;border-radius:50%}
#palco{position:absolute;top:300px;left:70px;right:70px;height:950px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:34px;text-align:center}
h1{font-size:112px;font-weight:900;line-height:1.04;text-shadow:0 8px 30px #000}
h2{font-size:66px;font-weight:900;line-height:1.15}
em{font-style:normal;color:var(--cor)}
.cartao{background:#111826ee;border:3px solid var(--cor);border-radius:36px;padding:44px;width:100%;box-shadow:0 30px 80px #000c}
.linha{display:flex;justify-content:space-between;align-items:center;gap:20px;font-size:44px;font-weight:700;text-align:left}
.selo{font-size:32px;font-weight:900;padding:12px 22px;border-radius:14px;background:#ef4444;white-space:nowrap}
.selo.ok{background:#22c55e;color:#04210f}
.grande{font-size:260px;font-weight:900;line-height:1}
.foto{width:100%;max-height:820px;object-fit:contain;border-radius:28px;border:3px solid var(--cor);box-shadow:0 30px 80px #000c}
.trilho{height:56px;border-radius:16px;background:#ffffff14;overflow:hidden}.trilho i{display:block;height:100%;background:var(--cor)}
.botao{font-size:62px;font-weight:900;background:var(--cor);color:#04130a;border-radius:24px;padding:34px 56px}
.nota{font-size:38px;color:#b9c3d6}
#legenda{position:absolute;top:1300px;left:80px;right:80px;text-align:center;font-size:60px;font-weight:900;text-shadow:0 4px 18px #000,0 0 8px #000;line-height:1.25}
#legenda b{color:var(--cor)}
.arte{width:100%;display:block;overflow:visible}
#fx{position:absolute;inset:0}
#flash{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none;z-index:9}
.janela{width:100%;height:600px;overflow:hidden;border-radius:28px;border:3px solid var(--cor);position:relative;box-shadow:0 30px 80px #000c}
.janela img{width:100%;display:block}
#scan{position:absolute;left:0;right:0;height:6px;background:var(--cor);box-shadow:0 0 50px 18px var(--cor)}
</style><div id="fundo"></div><canvas id="fx" width="1080" height="1920"></canvas><div id="flash"></div><div id="barra"></div><div id="marca"><img id="av"><span>DT BOOST · Dann Tech</span></div>
<div id="palco"></div><div id="legenda"></div>
<script>
const $ = id => document.getElementById(id);
const entra = (t, atraso, dur = 0.32) => 1 - Math.pow(1 - Math.min(1, Math.max(0, (t - atraso) / dur)), 3);
const anim = (atraso, html, classe = "", estilo = "") => `<div class="a ${classe}" data-a="${atraso}" style="${estilo}">${html}</div>`;
const linha = (atraso, nome, selo, ok) => anim(atraso, `<div class="linha"><span>${nome}</span><span class="selo ${ok ? "ok" : ""}">${selo}</span></div>`, "cartao");
let imagens = {};
const svg = (h, corpo) => `<svg class="arte" viewBox="0 0 940 ${h}" style="height:${h}px">${corpo}</svg>`;
const vento = (x, y, r) => `<g transform="translate(${x} ${y})"><circle r="${r}" fill="#0b1220" stroke="var(--cor)" stroke-width="7"/>
  <g class="gira">${[0, 60, 120, 180, 240, 300].map(a => `<path transform="rotate(${a})" d="M0 0 C ${r*.35} ${-r*.15} ${r*.75} ${-r*.55} ${r*.3} ${-r*.85} C ${r*.05} ${-r*.6} ${-r*.05} ${-r*.3} 0 0Z" fill="var(--cor)" opacity=".85"/>`).join("")}</g><circle r="${r*.18}" fill="#fff"/></g>`;
const ARTE_PC = h => svg(h, `<g transform="scale(${h/520}) translate(${470*(520/h-1)} 0)"><rect x="250" y="10" width="440" height="500" rx="34" fill="#111a2b" stroke="#ffffff40" stroke-width="6"/>
  ${vento(380, 140, 90)}${vento(380, 360, 90)}<rect x="510" y="60" width="140" height="300" rx="16" fill="#0b1220" stroke="#ffffff30" stroke-width="4"/>
  ${[0,1,2,3].map(k => `<rect class="pisca" x="${525+k*30}" y="80" width="18" height="260" rx="8" fill="var(--cor)"/>`).join("")}
  <polyline class="queda" pathLength="100" points="40,180 110,200 170,175 230,260 290,250 360,340 450,330 540,420 640,410 760,480 900,500" fill="none" stroke="#ff3b3b" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="100"/></g>`);
const tela = (x, nome, cor, id) => `<g transform="translate(${x} 0)"><rect width="440" height="270" rx="22" fill="#0b1220" stroke="${cor}" stroke-width="8"/>
  <rect x="195" y="270" width="50" height="40" fill="#334155"/><rect x="130" y="305" width="180" height="16" rx="8" fill="#334155"/>
  <g id="${id}"></g><text x="220" y="372" text-anchor="middle" font-size="48" font-weight="900" fill="${cor}">${nome}</text></g>`;
const ARTE_HZ = () => svg(385, tela(0, "60 Hz", "#ff4d4d", "b60") + tela(500, "144 Hz", "#22c55e", "b144"));
const ARTE_HW = () => svg(290, `<g class="flutua">${[0, 1].map(k => `<g transform="translate(${20 + k*70} ${20 + k*12}) rotate(-8)"><rect width="55" height="230" rx="8" fill="#14532d" stroke="#4ade80" stroke-width="4"/>
  ${[0,1,2,3].map(j => `<rect x="12" y="${18+j*52}" width="31" height="36" rx="4" fill="#0b1220"/>`).join("")}</g>`).join("")}</g>
  <g class="flutua"><g transform="translate(220 50)"><rect width="430" height="180" rx="20" fill="#1e293b" stroke="var(--cor)" stroke-width="6"/>${vento(115, 90, 68)}${vento(300, 90, 68)}<rect x="40" y="180" width="260" height="22" fill="#fbbf24"/></g></g>
  <path class="cabo" d="M690 60 C 900 70 740 260 920 250" fill="none" stroke="#38bdf8" stroke-width="20" stroke-linecap="round" stroke-dasharray="36 18"/>
  <rect x="660" y="35" width="60" height="50" rx="8" fill="#94a3b8"/>`);
const ARTE_VOLTA = () => svg(320, `<g transform="translate(470 165)"><g class="desfaz"><path d="M 0 -130 A 130 130 0 1 1 -130 0" fill="none" stroke="var(--cor)" stroke-width="34" stroke-linecap="round"/>
  <path d="M -185 -5 L -128 -85 L -75 -2 Z" fill="var(--cor)"/></g><text y="30" text-anchor="middle" font-size="90" font-weight="900" fill="#fff">1×</text></g>`);
function particulas(g, cena, t) {
  const c = $("fx").getContext("2d"), cor = COR[cena.id];
  c.clearRect(0, 0, 1080, 1920);
  for (let k = 0; k < 90; k++) {  // posições fixas por índice: mesmo vídeo a cada geração
    const x = (k * 263.7) % 1080, v = 90 + (k * 37) % 260, y = 1920 - ((g * v + k * 151) % 1920);
    c.globalAlpha = 0.12 + (k % 5) * 0.08; c.fillStyle = k % 4 ? cor : "#fff";
    c.fillRect(x, y, 3 + k % 5, 10 + (k % 7) * 9);
  }
  if (t < 0.25) {  // riscos de velocidade na troca de cena
    c.globalAlpha = 1 - t / 0.25; c.strokeStyle = "#fff"; c.lineWidth = 5;
    for (let k = 0; k < 40; k++) {
      const a = k * 0.157, r = 380 + t * 3000;
      c.beginPath(); c.moveTo(540 + Math.cos(a) * r, 900 + Math.sin(a) * r);
      c.lineTo(540 + Math.cos(a) * (r + 260), 900 + Math.sin(a) * (r + 260)); c.stroke();
    }
  }
}
function mover(t) {
  document.querySelectorAll(".gira").forEach(e => e.setAttribute("transform", `rotate(${t * 620})`));
  document.querySelectorAll(".pisca").forEach((e, k) => e.style.opacity = 0.25 + 0.75 * Math.abs(Math.sin(t * 5 + k)));
  document.querySelectorAll(".queda").forEach(e => e.style.strokeDashoffset = 100 - 100 * entra(t, 0.6, 1.8));
  document.querySelectorAll(".flutua").forEach((e, k) => e.style.translate = `0 ${Math.sin(t * 3 + k * 2) * 12}px`);
  document.querySelectorAll(".cabo").forEach(e => e.style.strokeDashoffset = -t * 140);
  document.querySelectorAll(".desfaz").forEach(e => e.setAttribute("transform", `rotate(${-360 * entra(t, 0.3, 1.6)})`));
  for (const [id, hz] of [["b60", 7], ["b144", 30]]) {  // o de 60 anda aos saltos, com rastro
    const g = $(id); if (!g) continue;
    const q = Math.floor(t * hz) / hz;
    g.innerHTML = [2, 1, 0].map(k => {
      const s = q - k / hz, x = 60 + 320 * Math.abs((s * 0.9) % 2 - 1), y = 215 - 150 * Math.abs(Math.sin(s * 4));
      return `<circle cx="${x}" cy="${y}" r="34" fill="#fff" opacity="${k ? 0.3 / k : 1}"/>`;
    }).join("");
  }
  const scan = $("scan"); if (scan) scan.style.top = ((t * 330) % 600) + "px";
  document.querySelectorAll(".janela img").forEach(i => { i.style.transformOrigin = "50% 0"; i.style.transform = `scale(${1 + t * 0.06}) translateY(${-t * 22}px)`; });
}
function preparar(avatar, imgs) { $("av").src = avatar; imagens = imgs; }
const COR = {gancho: "#ef4444", hz: "#f97316", itens: "#ef4444", app: "#22c55e", prova: "#38bdf8", volta: "#a78bfa", preco: "#22c55e", cta: "#22c55e"};
const TELA = {
  gancho: () => anim(0, "<h1>Seu PC está<br><em>perdendo</em><br>desempenho</h1>") + anim(0.3, ARTE_PC(430)) + anim(1.4, "<h2>e você nem sabe</h2>"),
  hz: () => anim(0, "<h2>Seu monitor é de 144 Hz?</h2>") + anim(0.15, ARTE_HZ()) + anim(0.3, '<div class="grande" id="hz" style="font-size:190px">144</div>') + anim(1.1, '<span class="selo">PODE ESTAR EM 60 Hz</span>'),
  itens: () => anim(0, "<h2>Desempenho escondido</h2>") + anim(0.1, ARTE_HW()) + linha(0.15, "Memória abaixo da velocidade", "PERDENDO") +
    linha(1.5, "Pente no canal errado", "PERDENDO") + linha(2.7, "Cabo na placa-mãe", "PERDENDO"),
  app: () => anim(0, "<h2>O <em>DT Boost</em> encontra</h2>") + anim(0.15, `<div class="janela"><img src="${imagens.app}"><div id="scan"></div></div>`),
  prova: () => anim(0, "<h2>Prova <em>antes × depois</em></h2>") +
    anim(0.3, '<div class="linha">ANTES</div><div class="trilho"><i data-de="0" data-ate="62"></i></div>', "cartao") +
    anim(1.2, '<div class="linha">DEPOIS</div><div class="trilho"><i data-de="0" data-ate="84"></i></div>', "cartao") +
    anim(2.6, '<div class="nota">Ilustração. Dentro da variação normal = <b>ruído</b>, não ganho.</div>'),
  volta: () => anim(0, "<h2>Nada muda sem você ver</h2>") + anim(0.1, ARTE_VOLTA()) + linha(0.2, "Você marca cada item", "OK", 1) +
    linha(0.9, "Valor original guardado", "OK", 1) + linha(1.6, "Desfaz com 1 clique", "OK", 1),
  preco: () => anim(0, '<h2>Diagnóstico</h2><h1><em>GRÁTIS</em></h1>', "cartao") +
    anim(1.6, '<h2>Pro anual</h2><h1><em>R$ 4,92</em></h1><div class="nota">por mês · R$ 59 por ano · 7 dias de garantia</div>', "cartao"),
  cta: () => anim(0, "<h2>Quanto o seu PC está <em>perdendo?</em></h2>") + anim(0.2, ARTE_PC(380)) + anim(0.5, '<div class="botao">BAIXE GRÁTIS</div>') +
    anim(0.8, '<h2>dtboost.pages.dev</h2><div class="nota">Windows 10 e 11 · link na bio e na descrição</div>'),
};
let atualCena = "";
function quadro(c, t, progresso, g) {
  document.body.style.setProperty("--cor", COR[c.id]);
  if (atualCena !== c.id) { atualCena = c.id; $("palco").innerHTML = TELA[c.id](); }
  $("barra").style.width = (progresso * 100) + "%";
  $("fundo").style.transform = `scale(${1 + t * 0.025})`;
  document.querySelectorAll(".a").forEach(el => {
    const e = entra(t, +el.dataset.a);
    el.style.opacity = e;
    el.style.transform = `translateY(${(1 - e) * 90}px) scale(${0.92 + 0.08 * e})`;
  });
  const hz = $("hz");
  if (hz) { const k = entra(t, 1.0, 0.7); hz.textContent = Math.round(144 - 84 * k); hz.style.color = k > 0.5 ? "#ef4444" : "#fff"; }
  document.querySelectorAll("i[data-ate]").forEach((i, n) => i.style.width = (+i.dataset.ate * entra(t, 0.5 + n * 0.9, 0.9)) + "%");
  mover(t);
  particulas(g, c, t);
  $("flash").style.opacity = g > 0.2 ? Math.max(0, 0.7 - t * 5) : 0;
  const treme = ["gancho", "hz", "itens"].includes(c.id) ? Math.max(0, 1 - t / 0.45) * 16 : 0;
  $("palco").style.transform = `translate(${Math.sin(t * 90) * treme}px, ${Math.cos(t * 70) * treme}px) scale(${1 + Math.max(0, 0.25 - t) * 0.6})`;
  const atual = c.palavras.filter(p => p[0] <= t).length - 1;
  const ini = Math.floor(Math.max(0, atual) / 3) * 3;
  $("legenda").innerHTML = c.palavras.slice(ini, ini + 3).map((p, k) => ini + k === atual ? `<b>${p[1]}</b>` : p[1]).join(" ");
}
</script>"""


def main():
    destino = ROOT / "saida" / "dtboost" / "dtboost.mp4"
    destino.parent.mkdir(parents=True, exist_ok=True)
    cenas = [dict(c) for c in CENAS]
    avatar = "data:image/jpeg;base64," + base64.b64encode((ROOT / "assets/avatar.jpg").read_bytes()).decode()
    imagens = {"app": "https://dtboost.pages.dev/img/app.jpg"}

    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d)
        wavs = [narrar(c, pasta, i) for i, c in enumerate(cenas)]
        (pasta / "lista.txt").write_text("".join(f"file '{w.as_posix()}'\n" for w in wavs), encoding="utf-8")
        voz = pasta / "voz.wav"
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                        str(pasta / "lista.txt"), "-c", "copy", str(voz)], check=True)
        total = sum(c["dur"] for c in cenas)
        video = subprocess.Popen(
            [FFMPEG, "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-i", str(voz),
             "-vf", "scale=out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "20",
             "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest",
             str(destino)], stdin=subprocess.PIPE)
        with sync_playwright() as p:
            navegador = p.chromium.launch()
            pagina = navegador.new_page(viewport={"width": 1080, "height": 1920})
            pagina.set_content(HTML)
            pagina.evaluate("([a, i]) => preparar(a, i)", [avatar, imagens])
            pagina.evaluate("src => new Promise((ok, erro) => { const i = new Image(); i.onload = ok; i.onerror = erro; i.src = src; })",
                            imagens["app"])
            fim, n = 0.0, 0
            for c in cenas:
                inicio, fim = fim, fim + c["dur"]
                while n / FPS < fim:
                    pagina.evaluate("([c, t, p, g]) => quadro(c, t, p, g)", [c, n / FPS - inicio, n / FPS / total, n / FPS])
                    video.stdin.write(pagina.screenshot(type="jpeg", quality=90))
                    n += 1
            navegador.close()
        video.stdin.close()
        if video.wait():
            sys.exit("ffmpeg falhou ao montar o vídeo.")
    print(f"Pronto: {destino} ({total:.0f}s)")


if __name__ == "__main__":
    main()

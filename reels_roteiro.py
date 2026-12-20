"""Reels com conteúdo próprio (não derivado de carrossel), em motion graphics, narrado com a voz clonada.

Uso: python reels_roteiro.py <id>        (item do reels.json com "fonte": "roteiro")
     python reels_roteiro.py <id> --quadros   (só tira 1 quadro por cena pra conferir o visual, sem voz)
     python reels_roteiro.py <id> --previa    (vídeo mudo, 3,5 s por cena, pra conferir o movimento)

Cada cena do item ("cenas"):
  {"titulo": "texto grande na tela, ==destaque==", "fala": "o que a voz fala", "visual": {...}}
Visuais ("visual.tipo"):
  github   {"repo": "dono/nome", "desc": "...", "estrelas": 120942, "chips": ["AGPL-3.0", "Python"]}
  chips    {"itens": ["Clona voz", "Dubla vídeo"]}
  contador {"valor": 646, "rotulo": "idiomas"}
  passos   {"itens": ["Baixa o instalador", "..."]}
  terminal {"linhas": ["> comando", "saída"]}
  foto     {"src": "assets/prints/x.png"} ou {"url": "https://..."}  (print real; a URL é capturada na hora)
  flash    {}                                    (tela cheia na cor do tema, só o título)
  cta      {"premio": "o link"}                  (caixa de comentário com a palavra-chave + DM)
  Ilustrações (reels_ilustra.js): ram {pentes 0|1|2, rotulo, de, para} · bios {linhas [[rótulo, antes, depois]], destaque, aba}
  · gerenciador {aba, total, campos [[rótulo, valor]], destaque} · gpu {uso, temp} · fps {media, low, picos}
  · dispositivos {rotulos [a, b], sentido "pc>cel"|"cel>pc", espelho} · ssd {saude} · gargalo {cpu, gpu}
  · whatsapp {nome, msgs [["eu"|"ia", texto]]} · precos {produto, lojas [[nome, preço]], nota}
  · cpuz {campos [[rótulo, valor]], destaque, para} (aba Memory; "para" troca o valor em destaque)
  · slots {usados [índices 0-3 de A1 A2 B1 B2], certo true|false}
  Estilo guia (20/12/2026): janela {titulo, abas, aba, foco, botoes, itens [{t, k radio|check|campo|botao|texto|grupo, on, vira, v, v2}]}
  · executar {texto} · teclas {teclas, sep} · vs {esq [rótulo, selo], dir [...]} · perfil {bio} (Seguir vira Seguindo)
  · "selo" em qualquer visual: ["TEXTO", "ok"|"x"] ou [[antes, "x"], [depois, "ok"]]. Cena aceita "rotulo" (contador 03/07 no topo).
  foto aceita "foco": [x, y, largura, altura] (0-1) pra dar zoom e destacar um trecho do print.
Tema (rodízio pelo id se faltar): neon, rosa, creme, verde.
Vídeo: saida/<id>/reels.mp4. --site = versão TikTok/Shorts (fim manda pro site, sem "Comenta"): saida/<id>/reels-site.mp4 + cópia em ~/Videos/Reels Dann Tech com os textos do redes.py. A versão do Instagram não vai pra pasta. A voz e o render reaproveitam o reels_motion.py.
"""
import concurrent.futures as cf
import base64
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

import reels_motion as rm

ROOT = rm.ROOT
# o "impacto" do gancho soava como latido e cobria a 1ª palavra: aqui o gancho entra só com o whoosh, mais baixo
rm._impacto = lambda dur=0.45, forte=0.5: rm._whoosh(0.3, 0.2)
TEMAS = ["neon", "rosa", "creme", "verde"]
SOM = {"cta": "cta", "perfil": "cta", "passos": "config", "terminal": "config", "janela": "config", "executar": "config", "teclas": "config"}  # tipo do efeito sonoro do reels_motion

HTML = """<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800;900&family=JetBrains+Mono:wght@500;700&family=Instrument+Serif:ital@1&display=block" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;font-family:Inter,'Segoe UI',sans-serif;background:var(--bg);color:var(--fg)}
body.neon{--bg:#05070d;--fg:#f8fafc;--cor:#38bdf8;--tx:#04121c;--card:#0d1522;--borda:#1e2b3d;--glow:#38bdf855}
body.rosa{--bg:#08040a;--fg:#fdf2f8;--cor:#f43f5e;--tx:#fff;--card:#160b12;--borda:#3a1626;--glow:#f43f5e44}
body.creme{--bg:#f4efe6;--fg:#1c1917;--cor:#c2410c;--tx:#fff;--card:#ffffff;--borda:#e7dccb;--glow:#c2410c22}
body.verde{--bg:#03090a;--fg:#ecfdf5;--cor:#22c55e;--tx:#03140a;--card:#0b1712;--borda:#173326;--glow:#22c55e44}
#fundo{position:absolute;inset:0;background:radial-gradient(circle at 50% 30%,var(--glow),transparent 60%)}
body.creme #fundo{background:radial-gradient(circle at 20% 10%,#fde68a55,transparent 50%),radial-gradient(circle at 90% 80%,#bfdbfe66,transparent 50%)}
#barra{position:absolute;top:120px;left:80px;right:80px;height:10px;border-radius:5px;background:#8882;overflow:hidden}
#barra i{display:block;height:100%;width:0;background:var(--cor)}
#marca{position:absolute;top:160px;left:80px;display:flex;align-items:center;gap:16px;font-size:32px;font-weight:800}
#marca img{width:62px;height:62px;border-radius:50%;border:3px solid var(--cor)}
#kw{position:absolute;top:166px;right:80px;padding:10px 26px;border-radius:30px;background:var(--cor);color:var(--tx);font-size:32px;font-weight:900;display:none}
#tit{position:absolute;left:80px;right:80px;top:400px;font-size:80px;font-weight:900;line-height:1.06;letter-spacing:-2px;text-transform:uppercase}
#tit.g{top:360px;font-size:108px}
#passo{position:absolute;left:80px;top:300px;display:none;align-items:center;gap:18px;font-size:34px;font-weight:900;letter-spacing:2px;text-transform:uppercase;opacity:.9}
#passo b{background:var(--cor);color:var(--tx);padding:8px 18px;border-radius:12px;font-family:'JetBrains Mono',monospace;letter-spacing:0}
#guia{position:absolute;left:80px;right:80px;top:1760px;font-size:26px;font-weight:900;letter-spacing:3px;opacity:.85}
#guia .lb{display:flex;justify-content:space-between;margin-bottom:12px}
#guia .sg{display:flex;gap:8px}#guia .sg i{flex:1;height:14px;border-radius:7px;background:#8883;overflow:hidden}#guia .sg i u{display:block;height:100%;background:var(--cor)}
body.creme #tit{text-transform:none;font-weight:800;letter-spacing:-1px}
#tit span{display:inline-block;margin-right:22px}
#tit .hl{color:var(--cor)}
body.creme #tit .hl{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;color:#1e3a8a;font-size:1.12em;text-transform:none}
#palco{position:absolute;left:60px;right:60px;top:640px;height:820px}
#tit.g ~ #palco{top:820px;height:640px}
#leg{position:absolute;left:50px;right:50px;top:1530px;text-align:center;font-size:66px;font-weight:800;line-height:1.35}
#leg span{display:inline-block;margin:6px 8px;padding:2px 14px;border-radius:14px}
#leg .on{background:var(--cor);color:var(--tx)}
#flash{position:absolute;inset:0;background:var(--cor);color:var(--tx);display:none;align-items:center;justify-content:center;
 font-size:150px;font-weight:900;letter-spacing:-4px;text-align:center;padding:80px;line-height:1.02;text-transform:uppercase}
.card{position:absolute;inset:0;border-radius:36px;background:var(--card);border:3px solid var(--borda);box-shadow:0 30px 60px #0006;padding:56px;overflow:hidden}
.gh .top{display:flex;align-items:center;gap:20px;font-size:40px;font-weight:700;opacity:.85}
.gh .nome{font-size:72px;font-weight:900;margin-top:24px;letter-spacing:-2px}
.gh .d{font-size:40px;line-height:1.3;margin-top:22px;opacity:.8}
.gh .est{display:flex;align-items:center;gap:22px;margin-top:26px;font-size:96px;font-weight:900;color:var(--cor);font-family:'JetBrains Mono',monospace}
.gh .ch{display:flex;gap:16px;margin-top:22px}
.pill{padding:12px 28px;border-radius:40px;border:3px solid var(--borda);font-size:36px;font-weight:700}
.chips{position:absolute;inset:0;display:flex;flex-wrap:wrap;gap:30px;align-content:center;justify-content:center}
.chips .pill{font-size:64px;padding:30px 54px;background:var(--card)}
.chips.col{flex-direction:column;flex-wrap:nowrap;align-items:center;gap:26px}
.chips .pill.on{background:var(--cor);color:var(--tx);border-color:var(--cor)}
.cont{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.cont .v{font-size:300px;font-weight:900;color:var(--cor);font-family:'JetBrains Mono',monospace;letter-spacing:-12px;line-height:1}
.cont .r{font-size:70px;font-weight:800;margin-top:20px}
.passo{display:flex;align-items:center;gap:30px;margin-bottom:34px;font-size:50px;font-weight:700}
.passo b{flex:none;width:96px;height:96px;border-radius:26px;background:var(--borda);display:flex;align-items:center;justify-content:center;font-size:56px}
.passo.on b{background:var(--cor);color:var(--tx)}
.term{font-family:'JetBrains Mono',monospace;font-size:42px;line-height:1.6;background:#0a0a0a;color:#e5e5e5}
.term .bar{display:flex;gap:14px;margin-bottom:30px}.term .bar i{width:26px;height:26px;border-radius:50%;background:#555}
.term .p{color:var(--cor)}
.car{display:inline-block;width:5px;height:50px;background:currentColor;vertical-align:middle;margin-left:4px}
.foto img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:24px}
.foto{padding:16px}
.cmt .h{font-size:34px;opacity:.7;margin-bottom:30px}
.cmt .in{height:120px;border-radius:60px;background:#8881;display:flex;align-items:center;padding:0 40px;font-size:58px;font-weight:900;gap:20px;border:3px solid var(--borda)}
.cmt .in img{width:70px;height:70px;border-radius:50%}
.cmt .dm{margin:44px 0 0 140px;border-radius:34px 34px 8px 34px;background:var(--cor);color:var(--tx);padding:32px 40px;font-size:42px;font-weight:800}
.cmt .seg{margin-top:30px;font-size:34px;opacity:.75;text-align:right}
.ilu{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;gap:24px;color:var(--fg)}
.velo{font-family:'JetBrains Mono',monospace;font-size:120px;font-weight:900;color:var(--cor);text-align:center;line-height:1}
.velo small{font-size:48px;color:var(--fg);opacity:.7}
.bios{position:absolute;inset:0;background:#0a1a33;border:4px solid #3b82f6;border-radius:18px;font-family:'JetBrains Mono',monospace;color:#e5ecf5;overflow:hidden}
.bios .bh{background:#1e3a8a;padding:20px 28px;font-size:40px;font-weight:700}
.bios .bt{display:flex;gap:30px;padding:16px 28px;font-size:30px;border-bottom:2px solid #1e3a8a;color:#93a4c3}
.bios .bt .on{color:#fde047;border-bottom:4px solid #fde047}
.bios .br{display:flex;justify-content:space-between;padding:26px 28px;font-size:42px}
.bios .br span{color:#fde047}
.bios .sel{background:#1d4ed8}
.bios .fl{background:#fde047;color:#0a1a33}.bios .fl span{color:#0a1a33}
.cpuz{position:absolute;inset:0;background:#f0f0f0;border:4px solid #4a6fa5;border-radius:14px;font-family:Tahoma,'Segoe UI',sans-serif;color:#111;overflow:hidden}
.cpuz .zh{background:#4a6fa5;color:#fff;padding:18px 28px;font-size:40px;font-weight:700}
.cpuz .zt{display:flex;gap:6px;padding:14px 18px 0;font-size:28px;border-bottom:3px solid #9aa7b8}
.cpuz .zt span{padding:10px 14px;border:2px solid #b9c2cf;border-bottom:none;border-radius:8px 8px 0 0;color:#444}
.cpuz .zt .on{background:#fff;color:#000;font-weight:700}
.cpuz .zg{margin:24px 28px 6px;font-size:30px;color:#4a6fa5;font-weight:700}
.cpuz .zr{display:flex;justify-content:space-between;align-items:center;margin:14px 28px;padding:18px 22px;font-size:44px;background:#fff;border:2px solid #c9d1dc;border-radius:8px}
.cpuz .zr small{font-size:36px;color:#555}.cpuz .zr span{font-weight:700}
.cpuz .sel{border:5px solid var(--cor);box-shadow:0 0 0 6px #0002}
.cpuz .fl{background:var(--cor)}
.bios .bf{position:absolute;bottom:0;left:0;right:0;padding:16px 28px;font-size:26px;color:#93a4c3;border-top:2px solid #1e3a8a}
.ger{padding:0}.ger .gt{padding:18px 30px;font-size:30px;opacity:.8;border-bottom:2px solid var(--borda)}
.ger .gc{display:flex;height:calc(100% - 70px)}.ger .gl{width:230px;padding:20px;border-right:2px solid var(--borda)}
.ger .gl div{padding:16px;font-size:34px;border-radius:12px;opacity:.6}.ger .gl .on{opacity:1;background:#8882;box-shadow:inset 6px 0 0 var(--cor)}
.ger .gr{flex:1;padding:22px 30px}.ger .gh{display:flex;justify-content:space-between;font-size:54px;font-weight:800}.ger .gh b{opacity:.7;font-size:34px}
.ger .gg{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:10px}
.ger .gg div{font-size:50px;font-weight:800;padding:10px 16px;border-radius:12px;border:3px solid transparent}
.ger .gg small{display:block;font-size:30px;font-weight:600;opacity:.6}
.ger .gg .on{border-color:var(--cor);background:var(--glow)}
.barra{display:flex;align-items:center;gap:20px;font-size:36px;font-weight:800}
.barra span{width:270px}.barra i{display:block;height:34px;border-radius:17px;background:var(--cor);min-width:10px;max-width:440px}.barra b{font-family:'JetBrains Mono',monospace}
.fpsl{display:flex;gap:20px;justify-content:center}.fpsl .on{background:#ef4444;color:#fff;border-color:#ef4444}
.garg{position:absolute;inset:0;display:flex;justify-content:center;gap:120px;align-items:flex-end}
.garg .col{display:flex;flex-direction:column;align-items:center;gap:14px}
.garg .tubo{width:170px;height:400px;border-radius:24px;border:4px solid var(--borda);display:flex;align-items:flex-end;overflow:hidden;background:var(--card)}
.garg .tubo i{display:block;width:100%}.garg b{font-size:70px;font-family:'JetBrains Mono',monospace}.garg span{font-size:36px;font-weight:800}
#vivo{position:absolute;inset:0;overflow:hidden}
#vivo .bl{position:absolute;width:900px;height:900px;border-radius:50%;filter:blur(150px);opacity:.5;background:var(--cor)}
#vivo .bl.b2{background:#a855f7;opacity:.3}
body.creme #vivo .bl{opacity:.16}
#chao{position:absolute;left:-50%;right:-50%;bottom:-260px;height:1000px;transform:perspective(600px) rotateX(64deg);transform-origin:50% 100%;
 background-image:linear-gradient(var(--cor) 2px,transparent 2px),linear-gradient(90deg,var(--cor) 2px,transparent 2px);background-size:120px 120px;opacity:.14;
 -webkit-mask-image:linear-gradient(transparent,#000 75%)}
#vivo .pt{position:absolute;width:9px;height:9px;border-radius:50%;background:var(--cor);box-shadow:0 0 20px var(--cor)}
#cena{position:absolute;inset:0;transform-origin:50% 45%}
#palco{perspective:1700px}
#cam{position:absolute;inset:0;transform-style:preserve-3d}
#anel{position:absolute;left:50%;top:1100px;border-radius:50%;border:8px solid var(--cor);transform:translate(-50%,-50%);opacity:0;pointer-events:none}
#wipe{position:absolute;top:-20%;bottom:-20%;left:0;width:140%;background:var(--cor);display:none;z-index:8}
#flash{overflow:hidden}
.card::after{content:"";position:absolute;inset:-50%;background:linear-gradient(105deg,transparent 44%,#ffffff26 50%,transparent 56%);transform:translateX(var(--sh,-100%));pointer-events:none}
#tit .hl{position:relative}
#tit .hl::after{content:"";position:absolute;left:-8px;bottom:.08em;height:.42em;width:var(--u,0%);background:var(--cor);opacity:.35;border-radius:8px;z-index:-1}
#leg span{transition:none}#leg .on{transform:scale(1.14) rotate(-2deg);box-shadow:0 10px 30px var(--glow)}
.cont svg{position:absolute}
</style>
<body><div id="fundo"></div><div id="vivo"></div><div id="barra"><i></i></div>
<div id="marca"><img id="av"><span>@dann.tech</span></div><div id="kw"></div>
<div id="anel"></div><div id="cena"><div id="passo"></div><div id="tit"></div><div id="palco"></div></div><div id="leg"></div><div id="guia"></div><div id="flash"></div><div id="wipe"></div>
<script>
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c]));
const ease = x => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const back = x => { x = Math.min(1, Math.max(0, x)); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
let AV = "", KW = "", G = 0;
function preparar(d) { AV = d.avatar; KW = d.kw; document.body.className = d.tema; $("av").src = AV; }
function milhar(n) { return Math.round(n).toLocaleString("pt-BR"); }
function titulo(c, t) {
  // palavras entram uma a uma no ritmo da fala; ==x== vira destaque
  const partes = []; let hl = false;
  for (const w of c.titulo.split(/\\s+/)) {
    let x = w; const a = x.startsWith("=="), z = x.endsWith("==");
    x = x.replace(/==/g, ""); if (a) hl = true;
    partes.push([x, hl]); if (z) hl = false;
  }
  const n = partes.length, vel = Math.max(0.12, Math.min(0.28, (c.dur * 0.45) / n));
  return partes.map(([w, h], i) => {
    const k = ease((t - i * vel) / 0.18);
    const u = h ? `--u:${(ease((t - i * vel - 0.15) / 0.35) * 100 + 12) * (t - i * vel > 0.15 ? 1 : 0)}%;` : "";
    return `<span class="${h ? "hl" : ""}" style="${u}opacity:${k};transform:translateY(${(1 - k) * 40}px) scale(${0.9 + 0.1 * k})">${esc(w)}</span>`;
  }).join("");
}
function legenda(c, t) {
  const p = c.palavras || []; if (!p.length) return "";
  let k = 0; for (let i = 0; i < p.length; i++) if (p[i][0] <= t) k = i;
  const ini = Math.floor(k / 4) * 4;
  return p.slice(ini, ini + 4).map(([_, w], i) => `<span class="${ini + i === k ? "on" : ""}">${esc(w)}</span>`).join("");
}
function palco(c, t, p) {
  const v = c.visual || {}, e = back(t / 0.45);
  const il = ilustra2(v, t, p, c) ?? ilustra(v, t, p, c);
  if (il !== null) return il;
  const tr = `style="transform:translateY(${(1 - e) * 220}px) scale(${0.85 + 0.15 * e});opacity:${Math.min(1, t / 0.25)}"`;
  if (v.tipo === "github") {
    const est = v.estrelas * ease((t - 0.3) / (c.dur * 0.55));
    return `<div class="card gh" ${tr}><div class="top">⌂ GitHub · Public</div><div class="nome">${esc(v.repo)}</div>
      <div class="d">${esc(v.desc || "")}</div><div class="est">★ ${milhar(est)}</div>
      <div class="ch">${(v.chips || []).map(x => `<span class="pill">${esc(x)}</span>`).join("")}</div></div>`;
  }
  if (v.tipo === "chips") {
    const n = v.itens.length, passo = (c.dur * 0.8) / n;
    return `<div class="chips${n > 2 ? " col" : ""}">${v.itens.map((x, i) => { const k = back((t - i * passo) / 0.35);
      const on = t >= i * passo && t < (i + 1) * passo;
      return `<span class="pill ${on ? "on" : ""}" style="opacity:${Math.min(1, k)};transform:translateY(${14 * Math.sin(G * 2.2 + i * 1.7)}px) scale(${(0.6 + 0.4 * k) * (on ? 1.08 : 1)})">${esc(x)}</span>`; }).join("")}</div>`;
  }
  if (v.tipo === "contador") {
    const kk = ease((t - 0.2) / (c.dur * 0.6));
    return `<div class="cont" ${tr}><div style="position:relative;width:480px;height:480px;display:flex;align-items:center;justify-content:center">
      <svg width="480" height="480" viewBox="0 0 480 480"><circle cx="240" cy="240" r="220" fill="none" stroke="var(--borda)" stroke-width="18"/>
      <circle cx="240" cy="240" r="220" fill="none" stroke="var(--cor)" stroke-width="18" stroke-linecap="round" stroke-dasharray="${1382 * kk} 1382" transform="rotate(-90 240 240)" style="filter:drop-shadow(0 0 18px var(--cor))"/></svg>
      <div class="v" style="font-size:${String(milhar(v.valor)).length > 4 ? 150 : 230}px">${milhar(v.valor * kk)}</div></div><div class="r">${esc(v.rotulo)}</div></div>`;
  }
  if (v.tipo === "passos") {
    const n = v.itens.length, passo = (c.dur * 0.85) / n;
    return `<div class="card" ${tr}>${v.itens.map((x, i) => { const k = ease((t - i * passo) / 0.3);
      const pu = 1 + 0.12 * Math.max(0, 1 - Math.abs(t - i * passo - 0.15) / 0.15);
      return `<div class="passo ${t >= i * passo ? "on" : ""}" style="opacity:${0.25 + 0.75 * k};transform:translateX(${(1 - k) * 60}px)"><b style="transform:scale(${pu})">${t >= (i + 1) * passo ? "✓" : i + 1}</b>${esc(x)}</div>`; }).join("")}</div>`;
  }
  if (v.tipo === "terminal") {
    const tudo = v.linhas.join("\\n"), q = Math.round(ease((t - 0.3) / (c.dur * 0.6)) * tudo.length);
    const txt = esc(tudo.slice(0, q)).replace(/^(&gt;.*)$/gm, '<span class="p">$1</span>').replace(/\\n/g, "<br>");
    return `<div class="card term" ${tr}><div class="bar"><i></i><i></i><i></i></div>${txt}<span class="car"></span></div>`;
  }
  if (v.tipo === "foto") {
    // print real: zoom lento até o "foco" [x, y, largura, altura] (0-1) e caixa de destaque piscando nele
    const f = v.foco, kz = ease((t - 0.4) / (c.dur * 0.5)), z = f ? 1 + (Math.min(1.7, 0.92 / Math.max(f[2], f[3])) - 1) * kz + 0.03 * p : 1 + 0.08 * p;
    const org = f ? `${(f[0] + f[2] / 2) * 100}% ${(f[1] + f[3] / 2) * 100}%` : "50% 0";
    const caixa = f && t > 0.4 + c.dur * 0.3 ? `<div style="position:absolute;left:${f[0] * 100}%;top:${f[1] * 100}%;width:${f[2] * 100}%;height:${f[3] * 100}%;
      border:8px solid var(--cor);border-radius:18px;box-shadow:0 0 0 2000px #0007,0 0 40px var(--cor);opacity:${0.75 + 0.25 * Math.sin(G * 8)}"></div>` : "";
    return `<div class="card foto" ${tr}><div style="position:relative;width:100%;height:100%;overflow:hidden;border-radius:24px">
      <div style="position:absolute;inset:0;transform:scale(${z});transform-origin:${org}"><img src="${v.src}" style="object-position:top">${caixa}</div></div></div>`;
  }
  if (v.tipo === "cta") {
    const q = Math.round(ease((t - 0.3) / 0.8) * KW.length);
    return `<div class="card cmt" ${tr}><div class="h">Comentários</div>
      <div class="in"><img src="${AV}">${esc(KW.slice(0, q))}<span class="car"></span></div>
      ${p > 0.5 ? `<div class="dm" style="opacity:${ease((p - 0.5) / 0.1)}">Te mandei ${esc(v.premio || "o link")} no direct</div>` : ""}</div>`;
  }
  return "";
}
function vivo(g) {
  // fundo vivo: 2 luzes passeando, grade em perspectiva correndo e partículas subindo
  const bl = [[0.11, 0.17, 0, ""], [0.08, 0.13, 2.1, "b2"]].map(([a, b, o, k]) =>
    `<div class="bl ${k}" style="left:${90 + 380 * Math.sin(g * a * 6.28 + o) - 450 + 450}px;top:${250 + 520 * Math.cos(g * b * 6.28 + o)}px"></div>`).join("");
  let pts = "";
  for (let n = 0; n < 28; n++) {
    const r = ((n * 9301 + 49297) % 233280) / 233280, r2 = ((n * 7919) % 1000) / 1000;
    const y = 1960 - ((g * (50 + r * 110) + r2 * 2000) % 2040), x = 30 + r * 1020 + 30 * Math.sin(g * 0.9 + n);
    pts += `<div class="pt" style="left:${x}px;top:${y}px;opacity:${0.15 + 0.55 * r2};transform:scale(${0.4 + r})"></div>`;
  }
  return bl + `<div id="chao" style="background-position:0 ${g * 110}px"></div>` + pts;
}
function camada(c, i, t, p, g) {
  // transição de entrada (zoom, lateral ou de baixo, com desfoque) + empurrão lento da câmera
  const TR = 0.42, k = ease(t / TR), tipo = i % 3, entra = i > 0 && t < TR;
  const tf = !entra ? "" : tipo === 0 ? `scale(${1.3 - 0.3 * k})` : tipo === 1 ? `translateX(${(1 - k) * 420}px) rotate(${(1 - k) * 4}deg)` : `translateY(${(1 - k) * 320}px)`;
  const sacode = t < 0.3 ? `translate(${8 * Math.sin(t * 90) * (1 - t / 0.3)}px, ${6 * Math.cos(t * 70) * (1 - t / 0.3)}px)` : "";
  $("cena").style.transform = `${tf} ${sacode} scale(${1 + 0.05 * p})`;
  $("cena").style.filter = entra ? `blur(${(1 - k) * 16}px)` : "none";
  const w = $("wipe");
  if (i > 0 && tipo === 1 && t < 0.3) { w.style.display = "block"; w.style.transform = `skewX(-14deg) translateX(${-150 + 260 * ease(t / 0.3)}%)`; }
  else w.style.display = "none";
  const a = $("anel"), ka = t / 0.7;
  if (ka < 1) { const s = 40 + 1300 * ease(ka); Object.assign(a.style, {width: s + "px", height: s + "px", opacity: 0.55 * (1 - ka)}); }
  else a.style.opacity = 0;
}
function quadro(c, i, t, tot, g) {
  G = g ?? t; $("vivo").innerHTML = vivo(G);
  camada(c, i, t, Math.min(1, t / c.dur), G);
  const p = Math.min(1, t / c.dur), v = c.visual || {};
  $("barra").firstChild.style.width = (100 * tot) + "%";
  const fl = v.tipo === "flash";
  $("flash").style.display = fl ? "flex" : "none";
  if (fl) { const k = back(t / 0.35); $("flash").innerHTML = `<div style="position:absolute;inset:-60%;background:repeating-conic-gradient(#0000 0 7deg,#ffffff1f 7deg 14deg);transform:rotate(${G * 22}deg)"></div>
    <div style="position:relative;transform:scale(${(0.7 + 0.3 * k) * (1 + 0.04 * Math.sin(G * 5))})">${esc(c.titulo.replace(/==/g, ""))}</div>`; return; }
  $("kw").style.display = KW && i > 0 && v.tipo !== "cta" && v.tipo !== "perfil" ? "block" : "none";
  const pa = $("passo"); pa.style.display = c.num ? "flex" : "none";
  pa.innerHTML = c.num ? `<b>${String(c.num).padStart(2, "0")}/${String(c.total).padStart(2, "0")}</b>${esc(c.rotulo || "")}` : "";
  const feito = c.num ? c.num - 1 + p : (i === 0 ? 0 : c.total);
  $("guia").innerHTML = `<div class="lb"><span>GUIA RÁPIDO</span><span>${Math.min(c.total, Math.floor(feito + (c.num ? 1 : 0)))}/${c.total}</span></div><div class="sg">${Array.from({length: c.total}, (_, k) => `<i><u style="width:${Math.max(0, Math.min(1, feito - k)) * 100}%"></u></i>`).join("")}</div>`;
  $("kw").textContent = `Comenta "${KW}" 👇`;
  $("tit").className = i === 0 ? "g" : "";
  $("tit").innerHTML = titulo(c, t);
  const rx = 5 * Math.cos(G * 0.55), ry = 7 * Math.sin(G * 0.7), sh = -100 + 220 * ease((t - 0.45) / 0.9);
  $("palco").innerHTML = `<div id="cam" style="--sh:${sh}%;transform:rotateX(${rx}deg) rotateY(${ry}deg) translateY(${12 * Math.sin(G * 1.3)}px)">${palco(c, t, p)}${selo(v, p)}</div>`;
  $("leg").innerHTML = legenda(c, t);
}
</script>"""


HTML = HTML.replace("<script>", "<script>" + chr(10) + (ROOT / "reels_ilustra.js").read_text(encoding="utf-8"), 1)


def renderizar(trechos: list, pasta: str, dados: dict, duracao: float):
    """Igual ao reels_motion.renderizar, com o HTML do motion graphics."""
    with sync_playwright() as p:
        navegador = p.chromium.launch(args=rm.CFG["args"])
        pagina = navegador.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=rm.ESCALA)
        pagina.set_content(HTML, wait_until="networkidle")
        pagina.evaluate("document.fonts.ready")
        pagina.evaluate("d => preparar(d)", dados)
        cdp = pagina.context.new_cdp_session(pagina)
        for i, c, q0, q1, inicio in trechos:
            enc = subprocess.Popen(
                [rm.FFMPEG, "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(rm.FPS), "-i", "-",
                 "-vf", "scale=out_range=tv,format=yuv420p", *rm.ENCODER,
                 "-r", str(rm.FPS), str(Path(pasta) / f"c{i}.mp4")], stdin=subprocess.PIPE)
            for n in range(q0, q1):
                pagina.evaluate("([c, i, t, tot, g]) => quadro(c, i, t, tot, g)", [c, i, n / rm.FPS - inicio, n / rm.FPS / duracao, n / rm.FPS])
                img = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 88, "optimizeForSpeed": True})
                enc.stdin.write(base64.b64decode(img["data"]))
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError(f"ffmpeg falhou na cena {i}")
        navegador.close()


def capturar(url: str, destino: Path) -> Path:
    """Print real da página (site oficial ou GitHub), tema escuro, guardado em saida/<id>/ pra não repetir."""
    if destino.is_file():
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        nav = p.chromium.launch()
        # layout de celular: cabeçalho e README em letra grande (legível no Reels)
        pg = nav.new_page(viewport={"width": 412, "height": 460}, device_scale_factor=2.6, is_mobile=True,
                          has_touch=True, color_scheme="dark", locale="pt-BR")
        pg.goto(url, wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(1500)
        # tira banner de cookies, barra fixa e pop-up; rola até a manchete (h1)
        pg.evaluate("""() => {
          for (const e of document.querySelectorAll('body *')) {
            const s = getComputedStyle(e);
            if (s.position === 'fixed' || s.position === 'sticky' || e.getAttribute('role') === 'dialog') e.remove();
          }
          document.documentElement.style.overflow = document.body.style.overflow = 'auto';
          const h = document.querySelector('h1'); if (h) window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 40);
        }""")
        pg.wait_for_timeout(600)
        pg.screenshot(path=str(destino))
        nav.close()
    return destino


def preparar_cenas(item: dict) -> list:
    cenas = []
    total = sum(1 for x in item["cenas"][1:] if (x.get("visual") or {}).get("tipo") not in ("cta", "perfil", "flash", "site"))
    for k, c in enumerate(item["cenas"]):
        v = dict(c.get("visual") or {})
        if v.get("tipo") == "foto":
            arq = capturar(v["url"], ROOT / "saida" / item["id"] / f"print{k}.png") if v.get("url") else ROOT / v["src"]
            v["src"] = rm.imagem_data(arq)
        conta = k > 0 and v.get("tipo") not in ("cta", "perfil", "flash", "site")
        num = sum(1 for x in item["cenas"][1:k + 1] if (x.get("visual") or {}).get("tipo") not in ("cta", "perfil", "flash", "site")) if conta else 0
        cenas.append({"tipo": "gancho" if k == 0 else "item", "titulo": c["titulo"], "fala": c["fala"],
                      "rotulo": c.get("rotulo", ""), "num": num, "total": total,
                      "visual": v, "print": {"tipo": SOM.get(v.get("tipo"), "nada")}})
    return cenas


def tema(item: dict) -> str:
    return item.get("tema") or TEMAS[sum(map(ord, item["id"])) % len(TEMAS)]


def quadros(item: dict):
    """1 PNG por cena (meio da cena), sem voz, pra conferir o visual rápido."""
    cenas = preparar_cenas(item)
    pasta = ROOT / "saida" / item["id"] / "quadros"
    pasta.mkdir(parents=True, exist_ok=True)
    dados = {"avatar": rm.imagem_data(ROOT / "assets/avatar.jpg"), "kw": "" if item.get("cta") else item["palavra_chave"], "tema": tema(item)}
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=0.5)
        pg.set_content(HTML, wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.evaluate("d => preparar(d)", dados)
        for i, c in enumerate(cenas):
            c["dur"] = 4.0
            c["palavras"] = [(k * 0.3, w) for k, w in enumerate(c["fala"].split())]
            pg.evaluate("([c, i, t, tot, g]) => quadro(c, i, t, tot, g)", [c, i, 2.6, (i + 0.6) / len(cenas), i * 4 + 2.6])
            pg.screenshot(path=str(pasta / f"{i}.png"))
        nav.close()
    print("Quadros em", pasta)


def gerar(item: dict) -> Path:
    cenas = preparar_cenas(item)
    destino = ROOT / "saida" / item["id"] / f"reels{item.get('_sufixo', '')}.mp4"
    destino.parent.mkdir(parents=True, exist_ok=True)
    dados = {"avatar": rm.imagem_data(ROOT / "assets/avatar.jpg"), "kw": "" if item.get("cta") else item["palavra_chave"], "tema": tema(item)}
    musica = ROOT / "assets" / "musica.mp3"
    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d)
        wavs = rm.narrar_clone(cenas, pasta) or [rm.narrar(c, pasta, i) for i, c in enumerate(cenas)]
        (pasta / "lista.txt").write_text("".join(f"file '{w.as_posix()}'\n" for w in wavs), encoding="utf-8")
        voz, audio = pasta / "voz.wav", pasta / "audio.wav"
        subprocess.run([rm.FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                        str(pasta / "lista.txt"), "-c", "copy", str(voz)], check=True)
        rm.mixar(voz, cenas, audio)
        duracao = sum(c["dur"] for c in cenas)
        trechos, t = [], 0.0
        for i, c in enumerate(cenas):
            trechos.append((i, c, math.ceil(t * rm.FPS), math.ceil((t + c["dur"]) * rm.FPS), t))
            t += c["dur"]
        nucleos = min(len(trechos), rm._nucleos())
        grupos = [trechos[k::nucleos] for k in range(nucleos)]
        with cf.ProcessPoolExecutor(nucleos) as ex:
            list(ex.map(renderizar, grupos, [str(pasta)] * nucleos, [dados] * nucleos, [duracao] * nucleos))
        (pasta / "videos.txt").write_text("".join(f"file '{(pasta / f'c{i}.mp4').as_posix()}'\n"
                                                  for i in range(len(cenas))), encoding="utf-8")
        entradas = ["-f", "concat", "-safe", "0", "-i", str(pasta / "videos.txt"), "-i", str(audio)]
        mapa = ["-map", "0:v", "-map", "1:a"]
        if musica.is_file():
            entradas += ["-stream_loop", "-1", "-i", str(musica)]
            mapa = ["-filter_complex", "[2:a]volume=0.07[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]"]
        subprocess.run([rm.FFMPEG, "-v", "error", "-y", *entradas, *mapa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", "-shortest", str(destino)], check=True)
    # só a versão TikTok/Shorts (--site) vai pra pasta de vídeos; o texto pronto pra colar sai do redes.py
    if item.get("_sufixo"):
        pasta_pc = Path.home() / "Videos" / "Reels Dann Tech"
        pasta_pc.mkdir(parents=True, exist_ok=True)
        nome = f"{item['id']} - {item['palavra_chave']}{item.get('_nome', '')}"
        (pasta_pc / f"{nome}.mp4").write_bytes(destino.read_bytes())
        import redes
        redes.atualizar()
    print(f"Reels pronto: {destino} ({duracao:.0f}s, tema {dados['tema']})")
    return destino


def previa(item: dict):
    """Vídeo mudo com 3,5 s por cena, pra conferir o movimento sem voz: saida/<id>/previa.mp4."""
    cenas = preparar_cenas(item)
    pasta = ROOT / "saida" / item["id"] / "previa"
    pasta.mkdir(parents=True, exist_ok=True)
    dados = {"avatar": rm.imagem_data(ROOT / "assets/avatar.jpg"), "kw": "" if item.get("cta") else item["palavra_chave"], "tema": tema(item)}
    trechos, ini = [], 0.0
    for i, c in enumerate(cenas):
        c["dur"] = 3.5
        c["palavras"] = [(k * 0.3, w) for k, w in enumerate(c["fala"].split())]
        q0 = round(ini * rm.FPS)
        trechos.append((i, c, q0, round((ini + c["dur"]) * rm.FPS), ini))
        ini += c["dur"]
    renderizar(trechos, str(pasta), dados, ini)
    lista = pasta / "lista.txt"
    lista.write_text("".join(f"file 'c{i}.mp4'\n" for i in range(len(cenas))), encoding="utf-8")
    saida = ROOT / "saida" / item["id"] / "previa.mp4"
    subprocess.run([rm.FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(saida)], check=True)
    print("Prévia em", saida)


SITE = "danntechbr.vercel.app"


def variante_site(item: dict) -> dict:
    """Versão TikTok/Shorts: sem "Comenta X" (lá não tem bot); o fim manda pro site com o guia e a captura de contato."""
    import re
    kw = item["palavra_chave"].lower()
    x = json.loads(json.dumps(item))
    x["cta"] = "site"
    x["_sufixo"], x["_nome"] = "-site", " (TikTok e Shorts)"
    x["cenas"] = [c for c in x["cenas"] if (c.get("visual") or {}).get("tipo") not in ("perfil", "cta")]
    x["cenas"].append({"titulo": f"Guia completo: ==/{kw}==", "fala": f"O guia completo, com os links, tá no site: dann tech b r, ponto vercel, ponto app, barra {kw}. Link na bio. E segue o perfil pra mais.",
                       "visual": {"tipo": "site", "url": f"{SITE}/{kw}", "titulo": re.sub(r"==", "", item["cenas"][0]["titulo"])}})
    leg = item.get("legenda", "").split("\n\n")
    corpo = [b for b in leg[1:] if not b.startswith("Comenta") and "dtboost" not in b]
    x["legenda"] = "\n\n".join([leg[0], f"Guia completo grátis: {SITE}/{kw} (link na bio)", *corpo])
    return x


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    reels = json.loads((ROOT / "reels.json").read_text(encoding="utf-8"))
    item = next((r for r in reels if r["id"] == sys.argv[1]), None)
    if not item or item.get("fonte") != "roteiro":
        sys.exit(f"{sys.argv[1]} não é um Reels com roteiro próprio no reels.json")
    if "--site" in sys.argv:
        item = variante_site(item)
    if "--quadros" in sys.argv:
        quadros(item)
    elif "--previa" in sys.argv:
        previa(item)
    else:
        gerar(item)


if __name__ == "__main__":
    main()

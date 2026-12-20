// Ilustrações animadas dos Reels (reels_roteiro.py injeta este arquivo no HTML).
// Cada visual desenha em SVG/HTML a partir de v (dados da cena), t (segundos na cena), p (0-1) e c (cena).
function num(a, b, k) { return Math.round(a + (b - a) * Math.min(1, Math.max(0, k))); }
function pente(y, k, rot, vazio) {
  if (vazio) return `<rect x="40" y="${y}" width="820" height="200" rx="16" fill="none" stroke="#8886" stroke-width="5" stroke-dasharray="18 14"/>
    <text x="450" y="${y + 115}" text-anchor="middle" font-size="44" font-weight="800" fill="#8889">slot vazio</text>`;
  const pinos = Array.from({length: 38}, (_, i) => `<rect x="${60 + i * 21}" y="${y + 196}" width="13" height="34" rx="2" fill="#e0b336"/>`).join("");
  return `<g transform="translate(${(1 - k) * -1000} 0)" opacity="${Math.min(1, k * 1.5)}">
    <rect x="40" y="${y}" width="820" height="200" rx="16" fill="#151b26" stroke="var(--cor)" stroke-width="5"/>
    <path d="M40 ${y + 60} L330 ${y + 60} L380 ${y + 20} L860 ${y + 20}" stroke="var(--cor)" stroke-width="8" fill="none" opacity=".8"/>
    <text x="450" y="${y + 135}" text-anchor="middle" font-size="58" font-weight="900" fill="#fff">${esc(rot || "DDR4")}</text>
    ${pinos}<rect x="470" y="${y + 190}" width="18" height="44" fill="var(--bg)"/></g>`;
}
function ilustra(v, t, p, c) {
  const k = ease(t / 0.5);
  if (v.tipo === "ram") {
    const dois = v.pentes === 2;
    let svg = pente(40, k, v.rotulo) + (v.pentes ? pente(300, ease((t - 0.35) / 0.5), dois ? v.rotulo : "", !dois) : "");
    if (v.pentes) svg += `<text x="880" y="30" text-anchor="end" font-size="32" font-weight="800" fill="var(--cor)">CANAL A</text>` +
      `<text x="880" y="290" text-anchor="end" font-size="32" font-weight="800" fill="${dois ? "var(--cor)" : "#8888"}">CANAL B</text>`;
    const vel = v.de ? `<div class="velo">${milhar(num(v.de, v.para, (t - c.dur * 0.35) / (c.dur * 0.35)))} <small>MT/s</small></div>` : "";
    return `<div class="ilu"><svg viewBox="0 0 900 ${v.pentes ? 540 : 280}" width="100%">${svg}</svg>${vel}</div>`;
  }
  if (v.tipo === "bios") {
    const vira = p > 0.55, tabs = ["Principal", "Overclock", "Avançado", "Boot", "Sair"];
    return `<div class="bios" style="opacity:${k};transform:scale(${0.9 + 0.1 * k})"><div class="bh">UEFI BIOS · Modo Avançado</div>
      <div class="bt">${tabs.map(x => `<span class="${x === (v.aba || "Overclock") ? "on" : ""}">${x}</span>`).join("")}</div>
      ${v.linhas.map(([l, a, d], i) => { const on = i === (v.destaque || 0);
        const val = vira && d ? d : a, fl = on && vira && d && p < 0.65 ? " fl" : "";
        return `<div class="br${on ? " sel" : ""}${fl}">${esc(l)}<span>[${esc(val)}]</span></div>`; }).join("")}
      <div class="bf">F10: Salvar e sair · Esc: Voltar</div></div>`;
  }
  if (v.tipo === "cpuz") {
    // Janela do CPU-Z na aba Memory; "para" troca o valor do campo em destaque no meio da cena.
    const vira = v.para && p > 0.55, tabs = ["CPU", "Caches", "Mainboard", "Memory", "SPD", "Graphics"];
    return `<div class="cpuz" style="opacity:${k};transform:scale(${0.9 + 0.1 * k})"><div class="zh">CPU-Z</div>
      <div class="zt">${tabs.map(x => `<span class="${x === "Memory" ? "on" : ""}">${x}</span>`).join("")}</div>
      <div class="zg">General</div>
      ${v.campos.map(([l, x], i) => { const on = i === v.destaque && p > 0.25, val = on && vira ? v.para : x;
        return `<div class="zr${on ? " sel" : ""}${on && vira && p < 0.68 ? " fl" : ""}"><small>${esc(l)}</small><span>${esc(val)}</span></div>`; }).join("")}</div>`;
  }
  if (v.tipo === "slots") {
    // Placa-mãe com 4 slots (A1 A2 B1 B2); "usados" = índices com pente; "certo" marca ✓ ou ✗.
    const nomes = ["A1", "A2", "B1", "B2"], kk = ease((t - 0.3) / 0.6);
    const slot = (n, i) => { const x = 330 + i * 130, tem = (v.usados || []).includes(i);
      return `<rect x="${x}" y="60" width="70" height="560" rx="10" fill="#0b0f14" stroke="${tem ? "var(--cor)" : "#8886"}" stroke-width="5"/>
        ${tem ? `<rect x="${x + 8}" y="${70 - (1 - kk) * 700}" width="54" height="540" rx="6" fill="var(--cor)" opacity=".85"/>` : ""}
        <text x="${x + 35}" y="680" text-anchor="middle" font-size="44" font-weight="900" fill="${tem ? "var(--cor)" : "#888b"}">${n}</text>`; };
    const marca = v.certo === undefined || p < 0.45 ? "" : v.certo
      ? `<text x="450" y="820" text-anchor="middle" font-size="90" font-weight="900" fill="#22c55e">✓ DUAL</text>`
      : `<text x="450" y="820" text-anchor="middle" font-size="90" font-weight="900" fill="#ef4444">✗ SINGLE</text>`;
    return `<div class="ilu" style="opacity:${k}"><svg viewBox="0 0 900 860" width="100%">
      <rect x="20" y="20" width="860" height="700" rx="24" fill="#16301f" stroke="#2f5d3d" stroke-width="4"/>
      <rect x="60" y="220" width="210" height="210" rx="14" fill="#9ca3af"/><text x="165" y="340" text-anchor="middle" font-size="46" font-weight="900" fill="#1f2937">CPU</text>
      ${nomes.map(slot).join("")}${marca}</svg></div>`;
  }
  if (v.tipo === "gerenciador") {
    const pts = Array.from({length: 30}, (_, i) => `${i * 22},${120 - 50 * Math.abs(Math.sin(i * 0.7 + t))}`).join(" ");
    return `<div class="card ger" style="opacity:${k}"><div class="gt">Gerenciador de Tarefas</div><div class="gc">
      <div class="gl">${["CPU", "Memória", "Disco", "GPU"].map(x => `<div class="${x === (v.aba || "Memória") ? "on" : ""}">${x}</div>`).join("")}</div>
      <div class="gr"><div class="gh">${esc(v.aba || "Memória")}<b>${esc(v.total || "")}</b></div>
      <svg viewBox="0 0 640 140" width="100%"><polyline points="${pts}" fill="none" stroke="var(--cor)" stroke-width="4"/></svg>
      <div class="gg">${v.campos.map(([l, x], i) => `<div class="${i === v.destaque && p > 0.3 ? "on" : ""}"><small>${esc(l)}</small>${esc(x)}</div>`).join("")}</div></div></div></div>`;
  }
  if (v.tipo === "gpu") {
    const giro = t * 540, uso = num(0, v.uso || 0, (t - 0.4) / (c.dur * 0.5));
    const ventoinha = cx => `<g transform="rotate(${giro} ${cx} 150)"><circle cx="${cx}" cy="150" r="105" fill="#0b0f14" stroke="#ffffff22" stroke-width="4"/>
      ${Array.from({length: 7}, (_, i) => `<path d="M${cx} 150 Q${cx + 40} 110 ${cx + 92} 130" stroke="#4b5563" stroke-width="22" fill="none" transform="rotate(${i * 51} ${cx} 150)"/>`).join("")}
      <circle cx="${cx}" cy="150" r="26" fill="var(--cor)"/></g>`;
    const tp = (t - 0.4) / (c.dur * 0.5);
    return `<div class="ilu" style="opacity:${k}"><svg viewBox="0 0 900 320" width="100%"><rect x="60" y="30" width="800" height="240" rx="22" fill="#1b2230" stroke="var(--cor)" stroke-width="5"/>
      ${ventoinha(260)}${ventoinha(640)}<rect x="20" y="30" width="40" height="280" rx="6" fill="#9ca3af"/>
      ${Array.from({length: 26}, (_, i) => `<rect x="${300 + i * 16}" y="272" width="10" height="34" fill="#e0b336"/>`).join("")}</svg>
      ${v.uso !== undefined ? `<div class="barra"><span>Uso da placa</span><i style="width:${uso}%"></i><b>${uso}%</b></div>` : ""}
      ${v.temp ? `<div class="barra"><span>Temperatura</span><i style="width:${num(0, v.temp, tp)}%"></i><b>${num(30, v.temp, tp)}°C</b></div>` : ""}</div>`;
  }
  if (v.tipo === "fps") {
    const n = 60, vis = Math.floor(ease((t - 0.2) / (c.dur * 0.7)) * n);
    const ys = Array.from({length: n}, (_, i) => (v.picos && [14, 31, 47].includes(i)) ? 60 : 300 + 18 * Math.sin(i * 1.3));
    const pts = ys.slice(0, vis).map((y, i) => `${i * 15},${y}`).join(" ");
    const picos = ys.slice(0, vis).map((y, i) => y < 100 ? `<circle cx="${i * 15}" cy="${y}" r="14" fill="#ef4444"/>` : "").join("");
    return `<div class="ilu" style="opacity:${k}"><div class="fpsl"><span class="pill">FPS médio ${esc(v.media || "")}</span><span class="pill on">1% low ${esc(v.low || "")}</span></div>
      <svg viewBox="0 0 900 380" width="100%"><text x="0" y="30" font-size="28" fill="#8889">tempo de cada quadro</text>
      <line x1="0" y1="330" x2="900" y2="330" stroke="#8884" stroke-width="3"/><polyline points="${pts}" fill="none" stroke="var(--cor)" stroke-width="6"/>${picos}</svg></div>`;
  }
  if (v.tipo === "dispositivos") {
    const ida = v.sentido !== "cel>pc";
    const dots = Array.from({length: 5}, (_, i) => { const f = ((t * 0.8 + i / 5) % 1); const x = ida ? 560 + f * 150 : 710 - f * 150;
      return `<circle cx="${x}" cy="260" r="12" fill="var(--cor)" opacity="${1 - Math.abs(f - 0.5)}"/>`; }).join("");
    const tela = v.espelho ? `<rect x="230" y="100" width="110" height="210" rx="16" fill="#0b0f14" stroke="var(--cor)" stroke-width="4"/>
      <rect x="245" y="125" width="80" height="20" rx="5" fill="var(--cor)"/><rect x="245" y="160" width="80" height="60" rx="8" fill="#ffffff22"/>` : "";
    const rot = v.rotulos || ["PC", "Celular"];
    return `<div class="ilu" style="opacity:${k}"><svg viewBox="0 0 900 480" width="100%">
      <rect x="20" y="60" width="520" height="320" rx="20" fill="#111827" stroke="#ffffff33" stroke-width="5"/>${tela}
      <rect x="250" y="380" width="60" height="45" fill="#374151"/><rect x="170" y="420" width="220" height="16" rx="8" fill="#374151"/>
      ${dots}<rect x="720" y="90" width="170" height="330" rx="30" fill="#111827" stroke="var(--cor)" stroke-width="6"/>
      <rect x="745" y="130" width="120" height="240" rx="12" fill="#ffffff14"/>
      <text x="280" y="475" text-anchor="middle" font-size="34" font-weight="800" fill="currentColor">${esc(rot[0])}</text>
      <text x="805" y="475" text-anchor="middle" font-size="34" font-weight="800" fill="currentColor">${esc(rot[1])}</text></svg></div>`;
  }
  if (v.tipo === "ssd") {
    const s = num(100, v.saude || 100, (t - 0.4) / (c.dur * 0.5));
    return `<div class="ilu" style="opacity:${k}"><svg viewBox="0 0 900 230" width="100%"><rect x="40" y="40" width="800" height="140" rx="10" fill="#14281d" stroke="var(--cor)" stroke-width="4"/>
      ${[120, 330, 540].map(x => `<rect x="${x}" y="65" width="170" height="90" rx="6" fill="#0b0f14"/>`).join("")}
      ${Array.from({length: 7}, (_, i) => `<rect x="800" y="${55 + i * 17}" width="40" height="10" fill="#e0b336"/>`).join("")}
      <circle cx="70" cy="110" r="14" fill="var(--bg)"/><text x="440" y="220" text-anchor="middle" font-size="30" fill="#8889">SSD M.2</text></svg>
      <div class="barra"><span>Saúde do SSD</span><i style="width:${s}%"></i><b>${s}%</b></div></div>`;
  }
  if (v.tipo === "gargalo") {
    const cpu = num(0, v.cpu, (t - 0.3) / (c.dur * 0.5)), gpu = num(0, v.gpu, (t - 0.3) / (c.dur * 0.5));
    const col = (nome, val, alerta) => `<div class="col"><div class="tubo"><i style="height:${val}%;background:${alerta ? "#ef4444" : "var(--cor)"}"></i></div><b>${val}%</b><span>${nome}</span></div>`;
    return `<div class="garg" style="opacity:${k}">${col("Processador", cpu, v.cpu >= 95)}${col("Placa de vídeo", gpu, false)}</div>`;
  }
  if (v.tipo === "whatsapp") {
    // conversa animada: sua mensagem pula, a IA aparece "digitando…" e responde em balão
    const ms = v.msgs || [], passo = (c.dur * 0.85) / Math.max(1, ms.length);
    let html = "", dig = false;
    ms.forEach(([quem, txt], i) => {
      const t0 = i * passo + (quem === "ia" ? 0.6 : 0), kb = back((t - t0) / 0.35);
      if (quem === "ia" && t >= i * passo && t < t0) dig = true;
      if (t < t0) return;
      const eu = quem !== "ia";
      html += `<div style="align-self:${eu ? "flex-end" : "flex-start"};max-width:78%;background:${eu ? "#d9fdd3" : "#fff"};color:#111b21;
        border-radius:${eu ? "26px 26px 6px 26px" : "26px 26px 26px 6px"};padding:18px 26px;font-size:38px;font-weight:600;line-height:1.25;
        box-shadow:0 6px 16px #0002;transform:scale(${Math.min(1.05, kb)});transform-origin:${eu ? "100% 100%" : "0 100%"};opacity:${Math.min(1, kb * 2)}">${esc(txt)}
        <span style="font-size:22px;color:#667781;margin-left:12px">${eu ? "✓✓" : ""}</span></div>`;
    });
    if (dig) html += `<div style="align-self:flex-start;background:#fff;border-radius:26px;padding:22px 30px;display:flex;gap:10px">${[0, 1, 2].map(n =>
      `<i style="width:16px;height:16px;border-radius:50%;background:#8696a0;transform:translateY(${-8 * Math.max(0, Math.sin(G * 9 - n * 0.9))}px)"></i>`).join("")}</div>`;
    return `<div class="card" style="padding:0;background:#efeae2;border-color:#25d366;transform:translateY(${(1 - back(t / 0.45)) * 200}px)">
      <div style="background:#008069;color:#fff;display:flex;align-items:center;gap:20px;padding:20px 30px">
        <div style="width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,#0866ff,#a855f7)"></div>
        <div><div style="font-size:38px;font-weight:800">${esc(v.nome || "Muse")}</div><div style="font-size:26px;opacity:.85">${dig ? "digitando…" : "online"}</div></div></div>
      <div style="display:flex;flex-direction:column;justify-content:flex-end;gap:16px;padding:24px;height:calc(100% - 104px)">${html}</div></div>`;
  }
  if (v.tipo === "precos") {
    // comparador: lojas entram, preço sobe contando, o mais barato acende com selo
    const ls = v.lojas || [], passo = (c.dur * 0.5) / Math.max(1, ls.length), min = Math.min(...ls.map(l => l[1]));
    const fim = ls.length * passo + 0.4, kf = back((t - fim) / 0.4);
    const brl = x => "R$ " + x.toFixed(2).replace(".", ",");
    return `<div class="ilu" style="justify-content:flex-start;gap:20px">
      <div style="font-size:40px;font-weight:800;opacity:.8">🔎 ${esc(v.produto || "")}</div>${ls.map(([nome, preco], i) => {
        const k = back((t - i * passo) / 0.4), kc = ease((t - i * passo - 0.15) / 0.7), on = t >= fim && preco === min;
        return `<div style="display:flex;align-items:center;justify-content:space-between;padding:26px 36px;border-radius:26px;background:var(--card);
          border:4px solid ${on ? "var(--cor)" : "var(--borda)"};box-shadow:${on ? "0 0 40px var(--glow)" : "0 10px 30px #0003"};position:relative;
          transform:translateX(${(1 - k) * 900}px) scale(${on ? 1 + 0.04 * kf : 1});opacity:${on || t < fim ? 1 : 0.55}">
          <b style="font-size:46px">${esc(nome)}</b><b style="font-size:58px;font-family:'JetBrains Mono',monospace;color:${on ? "var(--cor)" : "inherit"}">${brl(preco * kc)}</b>
          ${on ? `<span style="position:absolute;top:-26px;right:30px;background:var(--cor);color:var(--tx);font-size:28px;font-weight:900;padding:8px 20px;border-radius:20px;transform:scale(${Math.min(1.1, kf)})">MAIS BARATO</span>` : ""}</div>`;
      }).join("")}${v.nota ? `<div style="font-size:26px;opacity:.6;text-align:right">${esc(v.nota)}</div>` : ""}</div>`;
  }
  return null;
}

// ---- Visuais "guia" (estilo tutorial com janela real do Windows recriada) ----
// janela   {titulo, abas, aba, itens: [{t, k: radio|check|botao|texto|grupo, on, vira}], foco, botoes}
//          o item "foco" ganha caixa vermelha; com "vira" ele troca de estado no clique (55%) e a caixa fica verde
// executar {texto}  · teclas {teclas: ["⊞", "R"]} · vs {esq: [rótulo, selo], dir: [rótulo, selo]}
// perfil   {bio: [linhas]}  (mockup do perfil: toca em Seguir e vira Seguindo)
// selo em qualquer visual: ["TEXTO", "ok"|"x"] ou [[antes, "x"], [depois, "ok"]] (troca no clique)
const CLIQUE = 0.55;
const WCSS = `position:absolute;inset:0;margin:auto;background:#f3f3f3;color:#1b1b1b;border-radius:16px;border:2px solid #c8c8c8;
  box-shadow:0 40px 90px #000a;font-family:'Segoe UI',Inter,sans-serif;overflow:hidden`;
function wbarra(tit) {
  return `<div style="display:flex;align-items:center;justify-content:space-between;background:#fff;padding:18px 26px;font-size:32px;border-bottom:2px solid #e2e2e2">
    <span>${esc(tit)}</span><span style="font-size:30px;opacity:.6">✕</span></div>`;
}
function cursor(x, y, clique) {
  return `<svg style="position:absolute;left:${x}px;top:${y}px;width:70px;filter:drop-shadow(0 6px 10px #0008);z-index:5" viewBox="0 0 24 24">
    <path d="M3 2l7 19 2.6-7.4L20 11z" fill="#fff" stroke="#000" stroke-width="1.4"/></svg>` +
    (clique > 0 && clique < 1 ? `<div style="position:absolute;left:${x - 50 + 10}px;top:${y - 50 + 6}px;width:100px;height:100px;border-radius:50%;
      border:6px solid var(--cor);opacity:${1 - clique};transform:scale(${0.4 + clique})"></div>` : "");
}
function controle(it, on) {
  if (it.k === "radio") return `<span style="flex:none;width:40px;height:40px;border-radius:50%;border:3px solid ${on ? "#0067c0" : "#777"};display:flex;align-items:center;justify-content:center">${on ? '<i style="width:20px;height:20px;border-radius:50%;background:#0067c0"></i>' : ""}</span>`;
  if (it.k === "check") return `<span style="flex:none;width:40px;height:40px;border-radius:8px;border:3px solid ${on ? "#0067c0" : "#777"};background:${on ? "#0067c0" : "#fff"};color:#fff;font-size:30px;display:flex;align-items:center;justify-content:center">${on ? "✓" : ""}</span>`;
  return "";
}
function ilustra2(v, t, p, c) {
  if (v.tipo === "site") return ilustraSite(v, t, p);
  const k = back(t / 0.5), ent = `opacity:${Math.min(1, t / 0.25)};transform:translateY(${(1 - k) * 160}px) scale(${0.88 + 0.12 * k})`;
  if (v.tipo === "janela") {
    const clk = (p - CLIQUE) / 0.12, foco = v.foco ?? -1, km = ease((p - 0.25) / 0.28);
    let alvo = null;
    const linhas = (v.itens || []).map((it, i) => {
      const on = it.vira && p >= CLIQUE ? !it.on : !!it.on, f = i === foco && p > 0.22;
      const cor = it.vira && p >= CLIQUE ? "#16a34a" : "#dc2626";
      const caixa = f ? `outline:6px solid ${cor};outline-offset:6px;border-radius:10px;box-shadow:0 0 30px ${cor}88;` : "";
      const cur = i === foco && p > 0.2 ? `<span style="position:absolute;right:${40 + 160 * (1 - km)}px;top:${14 + 220 * (1 - km)}px;width:0;height:0">${cursor(0, 0, clk)}</span>` : "";
      if (i === foco) alvo = i;
      if (it.k === "grupo") return `<div style="font-size:30px;font-weight:700;color:#0067c0;margin:22px 0 8px">${esc(it.t)}</div>`;
      if (it.k === "texto") return `<div style="font-size:30px;line-height:1.35;color:#444;margin:8px 0">${esc(it.t)}</div>`;
      if (it.k === "campo") return `<div style="display:flex;align-items:center;gap:18px;margin:10px 0;font-size:30px"><span style="flex:none;width:250px;text-align:right;color:#555">${esc(it.t)}</span>
        <span style="${caixa}position:relative;flex:1;padding:14px 18px;background:#fff;border:2px solid #bbb;border-radius:6px;font-family:'JetBrains Mono',monospace;font-size:31px;font-weight:700">${esc(it.vira && p >= CLIQUE ? it.v2 : it.v)}${cur}</span></div>`;
      if (it.k === "botao") return `<div data-i="${i}" style="display:flex;justify-content:flex-end;margin:12px 0"><span style="${caixa}position:relative;padding:14px 36px;font-size:32px;background:#fff;border:2px solid #aaa;border-radius:8px">${esc(it.t)}${cur}</span></div>`;
      return `<div style="${caixa}position:relative;display:flex;align-items:center;gap:22px;padding:14px 12px;font-size:34px;margin:4px 0;${on ? "font-weight:700" : ""}">${controle(it, on)}<span>${esc(it.t)}</span>${cur}</div>`;
    }).join("");
    const abas = (v.abas || []).map(a => `<span style="padding:14px 18px;font-size:27px;${a === v.aba ? "background:#fff;border:2px solid #c8c8c8;border-bottom:none;border-radius:10px 10px 0 0;font-weight:700" : "opacity:.65"}">${esc(a)}</span>`).join("");
    const bts = (v.botoes || []).map(b => `<span style="padding:14px 34px;font-size:30px;background:${b === "OK" ? "#0067c0" : "#fff"};color:${b === "OK" ? "#fff" : "#111"};border:2px solid #aaa;border-radius:8px">${esc(b)}</span>`).join("");
    // cursor vai do canto até o item em foco e clica
    return `<div style="${WCSS};right:auto;width:800px;height:fit-content;min-height:420px;padding-bottom:${bts ? 90 : 10}px;zoom:1.2;${ent}">${wbarra(v.titulo || "")}
      ${abas ? `<div style="display:flex;gap:4px;padding:16px 18px 0;border-bottom:2px solid #c8c8c8;flex-wrap:wrap">${abas}</div>` : ""}
      <div style="padding:20px 34px">${linhas}</div>
      ${bts ? `<div style="position:absolute;bottom:24px;right:28px;display:flex;gap:16px">${bts}</div>` : ""}</div>`;
  }
  if (v.tipo === "executar") {
    const txt = v.texto || "", q = Math.round(ease((t - 0.35) / Math.max(0.5, c.dur * 0.45)) * txt.length), ok = p > 0.82;
    return `<div style="${WCSS};height:560px;top:100px;bottom:auto;${ent}">${wbarra("Executar")}
      <div style="display:flex;gap:28px;padding:34px 36px 10px"><div style="flex:none;width:90px;height:90px;border-radius:16px;background:#0067c0;color:#fff;font-size:54px;display:flex;align-items:center;justify-content:center">▶</div>
      <div style="font-size:30px;line-height:1.4;color:#333">Digite o nome de um programa, pasta, documento ou recurso da Internet, e o Windows o abrirá para você.</div></div>
      <div style="display:flex;align-items:center;gap:22px;padding:20px 36px"><span style="font-size:34px">Abrir:</span>
      <div style="flex:1;height:84px;border:3px solid var(--cor);border-radius:8px;background:#fff;display:flex;align-items:center;padding:0 22px;font-size:46px;font-family:'JetBrains Mono',monospace;font-weight:700">${esc(txt.slice(0, q))}<span class="car"></span></div></div>
      <div style="position:absolute;bottom:30px;right:34px;display:flex;gap:16px">
      <span style="padding:16px 50px;font-size:32px;border-radius:8px;background:#0067c0;color:#fff;transform:scale(${ok ? 0.94 : 1});box-shadow:${ok ? "0 0 0 8px var(--cor)" : "none"}">OK</span>
      <span style="padding:16px 34px;font-size:32px;border-radius:8px;background:#fff;border:2px solid #aaa">Cancelar</span></div></div>`;
  }
  if (v.tipo === "teclas") {
    const tk = v.teclas || ["⊞", "R"], passo = 0.35;
    const cap = (x, i) => { const kk = back((t - 0.15 - i * passo) / 0.4), aperta = t > 0.15 + i * passo + 0.35 && t < 0.15 + tk.length * passo + 0.9;
      return `<div style="width:250px;height:250px;border-radius:44px;background:linear-gradient(#2a2f3a,#151922);border:5px solid ${aperta ? "var(--cor)" : "#3b4252"};
        box-shadow:0 ${aperta ? 8 : 28}px 0 #0a0d13,0 0 ${aperta ? 60 : 0}px var(--glow);display:flex;align-items:center;justify-content:center;color:#fff;
        font-size:${x.length > 2 ? 70 : 130}px;font-weight:900;opacity:${Math.min(1, kk)};transform:translateY(${aperta ? 20 : 0}px) scale(${0.6 + 0.4 * kk})">${esc(x)}</div>`; };
    return `<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:40px">${tk.map((x, i) =>
      (i ? `<div style="font-size:${v.sep ? 80 : 110}px;font-weight:900;color:var(--cor);opacity:${Math.min(1, t / 0.4)}">${esc(v.sep || "+")}</div>` : "") + cap(x, i)).join("")}</div>`;
  }
  if (v.tipo === "vs") {
    const lado = (r, bom, i) => {
      const kk = back((t - 0.1 - i * 0.35) / 0.45), cor = bom ? "#22c55e" : "#ef4444";
      // gráfico de tempo de quadro: liso (bom) ou com picos (ruim)
      let d = "M0 90"; for (let x = 0; x <= 360; x += 12) { const pico = !bom && (x % 84 === 36 || x % 132 === 60); d += ` L${x} ${pico ? 18 + 20 * Math.sin(x + G) : 90 + (bom ? 3 : 10) * Math.sin(x * 0.3 + G * 6)}`; }
      const ab = bom ? ease((p - 0.15) / 0.15) : Math.min(1, Math.floor(ease((p - 0.15) / 0.75) * 4) / 4);
      return `<div style="width:420px;opacity:${Math.min(1, kk)};transform:translateY(${(1 - kk) * 120}px)">
        <div style="font-size:40px;font-weight:900;text-align:center;margin-bottom:18px">${esc(r[0])}</div>
        <div style="height:300px;border-radius:24px;background:var(--card);border:4px solid ${cor};position:relative;overflow:hidden;box-shadow:0 0 40px ${cor}44">
          <div style="position:absolute;left:40px;right:40px;top:40px;height:200px;border-radius:14px;background:#e9e9e9;transform-origin:50% 100%;transform:scale(${0.2 + 0.8 * ab});opacity:${ab}">
            <div style="height:36px;background:#fff;border-radius:14px 14px 0 0"></div></div></div>
        <svg viewBox="0 0 360 110" width="420" style="margin-top:16px"><path d="${d}" fill="none" stroke="${cor}" stroke-width="7" stroke-linejoin="round"/></svg>
        ${r[1] ? `<div style="margin:14px auto 0;width:fit-content;padding:12px 30px;border-radius:14px;border:4px solid ${cor};color:${cor};font-size:38px;font-weight:900;transform:rotate(-4deg) scale(${p > 0.5 ? 1 : 0})">${esc(r[1])} ${bom ? "✓" : "✗"}</div>` : ""}</div>`;
    };
    return `<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:24px">${lado(v.esq, false, 0)}
      <div style="font-size:80px;font-weight:900;font-style:italic;color:var(--cor)">VS</div>${lado(v.dir, true, 1)}</div>`;
  }
  if (v.tipo === "perfil") {
    const seg = p > 0.5, clk = (p - 0.5) / 0.12, km = ease((p - 0.2) / 0.3);
    return `<div style="position:absolute;inset:0;margin:auto;width:700px;border-radius:60px;background:#0b0b0f;border:6px solid #333;box-shadow:0 40px 90px #000a;height:fit-content;padding:46px 42px;color:#fff;font-family:Inter,sans-serif;${ent}">
      <div style="display:flex;align-items:center;gap:30px"><img src="${AV}" style="width:170px;height:170px;border-radius:50%;border:6px solid var(--cor)">
        <div><div style="font-size:46px;font-weight:900">dann.tech</div><div style="font-size:30px;opacity:.7;margin-top:6px">Dann Tech</div></div></div>
      ${(v.bio || ["Windows, PC e IA sem enrolação"]).map(b => `<div style="font-size:32px;margin-top:22px;opacity:.9">${esc(b)}</div>`).join("")}
      <div style="display:flex;gap:18px;margin-top:40px">
        <div style="flex:1;text-align:center;padding:24px;border-radius:18px;font-size:36px;font-weight:900;background:${seg ? "#2a2a30" : "#0095f6"};transform:scale(${seg && clk < 1 ? 0.95 : 1})">${seg ? "Seguindo ✓" : "Seguir"}</div>
        <div style="flex:1;text-align:center;padding:24px;border-radius:18px;font-size:36px;font-weight:900;background:#2a2a30">Mensagem</div></div>
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:30px">${Array.from({length: 3}, (_, i) =>
        `<div style="height:150px;border-radius:10px;background:linear-gradient(${120 + i * 40}deg,var(--cor),#1f2937);opacity:.75"></div>`).join("")}</div>
      ${p > 0.15 && p < 0.7 ? cursor(150 + 60 * (1 - km), 470 + 300 * (1 - km), clk) : ""}
      ${KW ? `<div style="margin-top:34px;padding:24px;border-radius:24px;background:var(--cor);color:var(--tx);font-size:42px;font-weight:900;text-align:center;opacity:${ease((p - 0.55) / 0.15)}">Comenta "${esc(KW)}" 👇</div>` : ""}</div>`;
  }
  return null;
}
function selo(v, p) {
  const s = v.selo; if (!s) return "";
  const par = Array.isArray(s[0]) ? (p >= CLIQUE ? s[1] : s[0]) : s, ok = par[1] === "ok";
  const ini = Array.isArray(s[0]) ? (p >= CLIQUE ? CLIQUE : 0.2) : 0.45, k = back((p - ini) / 0.08);
  if (p < ini) return "";
  const cor = ok ? "#16a34a" : "#dc2626";
  return `<div style="position:absolute;left:0;right:0;bottom:20px;display:flex;justify-content:center;z-index:6">
    <div style="padding:18px 40px;border-radius:16px;background:${cor};color:#fff;font-size:46px;font-weight:900;letter-spacing:1px;
      box-shadow:0 16px 40px ${cor}88;transform:rotate(-3deg) scale(${Math.max(0, 1.6 - 0.6 * k)});opacity:${Math.min(1, k)}">${esc(par[0])} ${ok ? "✓" : "✗"}</div></div>`;
}
// site {url, titulo}: navegador com o endereço sendo digitado e o botão do guia (versão TikTok/Shorts)
function ilustraSite(v, t, p) {
  const u = v.url || "", q = Math.round(ease((t - 0.2) / 1.4) * u.length), ok = p > 0.6, k = back(t / 0.5);
  return `<div style="position:absolute;inset:0;margin:auto;width:900px;height:fit-content;border-radius:34px;background:#f4f6fa;color:#0b1220;overflow:hidden;
    box-shadow:0 40px 90px #000a;font-family:Inter,sans-serif;opacity:${Math.min(1, t / 0.25)};transform:translateY(${(1 - k) * 160}px) scale(${0.88 + 0.12 * k})">
    <div style="background:#dfe3ea;padding:22px"><div style="background:#fff;border-radius:40px;padding:22px 30px;font-size:46px;font-weight:800;font-family:'JetBrains Mono',monospace;border:4px solid var(--cor)">🔒 ${esc(u.slice(0, q))}<span class="car"></span></div></div>
    <div style="padding:40px"><div style="font-size:52px;font-weight:900;line-height:1.1">${esc(v.titulo || "")}</div>
    <div style="margin-top:20px;font-size:32px;opacity:.7">Passo a passo + links, grátis</div>
    <div style="margin-top:34px;padding:30px;border-radius:22px;text-align:center;font-size:44px;font-weight:900;background:var(--cor);color:var(--tx);transform:scale(${ok ? 1.04 : 1});box-shadow:${ok ? "0 0 0 10px var(--glow)" : "none"}">Quero o guia completo</div></div></div>`;
}

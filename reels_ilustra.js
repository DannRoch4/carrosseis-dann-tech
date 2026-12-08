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

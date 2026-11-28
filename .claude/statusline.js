#!/usr/bin/env node
// Statusline: ccusage (modelo, custo da sessão/dia/bloco) + barras de uso do limite de 5h e semanal.
// Percentual real vem do Claude Code (campo rate_limits do JSON de entrada, conta Pro/Max).
// Sem esse campo, mostra o custo do bloco de 5h e o tempo até zerar (via ccusage), sem inventar %.
const { execSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const R = '\x1b[0m', DIM = '\x1b[2m';
const cor = p => (p >= 90 ? '\x1b[31m' : p >= 70 ? '\x1b[33m' : '\x1b[32m');
const barra = (p, w = 10) => {
  const v = Math.max(0, Math.min(100, p));
  const f = Math.round((v / 100) * w);
  return cor(v) + '█'.repeat(f) + DIM + '░'.repeat(w - f) + R;
};
const falta = alvo => {
  if (!alvo) return '';
  const ms = (typeof alvo === 'number' ? (alvo < 1e12 ? alvo * 1000 : alvo) : Date.parse(alvo)) - Date.now();
  if (!(ms > 0)) return '';
  const m = Math.floor(ms / 60000), d = Math.floor(m / 1440), h = Math.floor((m % 1440) / 60);
  return d ? `${d}d${h}h` : h ? `${h}h${String(m % 60).padStart(2, '0')}` : `${m}min`;
};

function ccusageBin() {
  const portatil = path.join(process.env.LOCALAPPDATA || '', 'node-portable', 'node-v22.11.0-win-x64', 'ccusage.cmd');
  return fs.existsSync(portatil) ? `"${portatil}"` : 'ccusage';
}
function ccusage(args, stdin) {
  try {
    return execSync(`${ccusageBin()} ${args}`, { input: stdin, encoding: 'utf8', timeout: 15000, stdio: ['pipe', 'pipe', 'ignore'] }).trim();
  } catch { return ''; }
}
function emCache(chave, ttlSeg, fn) {
  const arq = path.join(os.tmpdir(), `statusline-${chave}.json`);
  try {
    const c = JSON.parse(fs.readFileSync(arq, 'utf8'));
    if (Date.now() - c.t < ttlSeg * 1000) return c.v;
  } catch {}
  const v = fn();
  try { fs.writeFileSync(arq, JSON.stringify({ t: Date.now(), v })); } catch {}
  return v;
}

let entrada = '';
process.stdin.on('data', d => (entrada += d)).on('end', () => {
  let j = {};
  try { j = JSON.parse(entrada || '{}'); } catch {}
  const partes = [];

  const base = ccusage('statusline', entrada);
  if (base) partes.push(base);

  const rl = j.rate_limits || {};
  const item = (nome, o) => {
    const p = o && (o.used_percentage ?? o.utilization ?? o.percent);
    if (typeof p !== 'number') return null;
    const r = falta(o.resets_at || o.reset_at);
    return `${nome} ${barra(p)} ${cor(p)}${Math.round(p)}%${R}${r ? DIM + ' ↻' + r + R : ''}`;
  };
  const h5 = item('5h', rl.five_hour);
  const sem = item('Sem', rl.seven_day || rl.weekly);

  if (h5 || sem) {
    partes.push([h5, sem].filter(Boolean).join('  '));
  } else {
    // Sem rate_limits: bloco atual do ccusage (custo + tempo até zerar).
    const bloco = emCache('bloco', 60, () => {
      try {
        const b = JSON.parse(ccusage('blocks --active --json --offline') || '{}').blocks || [];
        const a = b.find(x => x.isActive);
        return a ? { custo: a.costUSD, fim: a.endTime } : null;
      } catch { return null; }
    });
    if (bloco) partes.push(`5h $${bloco.custo.toFixed(2)}${DIM} ↻${falta(bloco.fim)}${R}`);
  }

  process.stdout.write(partes.join(` ${DIM}|${R} `));
});

#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const globalLib = path.resolve(path.dirname(process.execPath), '../lib/node_modules');
const { chromium } = require(path.join(globalLib, 'playwright'));

const OUT_DIR = path.resolve('figures');
fs.mkdirSync(OUT_DIR, { recursive: true });

// Designed at 680px (LessWrong post column width) and rendered at 2x Retina (1360px)
// so every label stays large, crisp, and effortless to read inline.
const BASE_CSS = `
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #0f172a;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .canvas {
    width: 680px;
    padding: 24px 26px 22px 26px;
    background: #ffffff;
  }
  h1 {
    font-size: 21px;
    font-weight: 700;
    letter-spacing: -0.015em;
    margin: 0 0 14px 0;
    color: #0f172a;
  }
  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    font-size: 14.5px;
    font-weight: 600;
    color: #334155;
    margin: 0 0 14px 0;
  }
  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }
  .swatch {
    width: 13px;
    height: 13px;
    border-radius: 3px;
    display: inline-block;
    flex-shrink: 0;
  }
  svg { display: block; width: 100%; overflow: visible; }
`;

function fig1Html() {
  const rows = [
    { label: 'Public clues + style', opus: { mc: 87.95, lo: 86.95, hi: 90.25 }, sol: { mc: 89.97, lo: 88.78, hi: 92.23 } },
    { label: '+ 4-slot blueprint', opus: { mc: 59.25, lo: 57.76, hi: 66.94 }, sol: { mc: 65.65, lo: 64.46, hi: 68.55 } },
    { label: "Arthur's full prompt", opus: { mc: 57.13, lo: 55.60, hi: 62.15 }, sol: { mc: 68.62, lo: 67.84, hi: 70.02 } },
    { sep: 'Leave-one-out' },
    { label: '− "Euclidean / quad. form"', opus: { mc: 57.95, lo: 56.72, hi: 61.63 }, sol: { mc: 65.87, lo: 64.64, hi: 68.90 } },
    { label: '− "NIST PQC structures"', opus: { mc: 74.16, lo: 73.01, hi: 78.84 }, sol: { mc: 68.24, lo: 67.08, hi: 70.95 } },
    { label: '− "poly to exponential"', opus: { mc: 63.37, lo: 62.17, hi: 65.90 }, sol: { mc: 66.48, lo: 65.95, hi: 67.24 } },
    { label: '− "rank / parameter"', opus: { mc: 62.78, lo: 61.77, hi: 64.80 }, sol: { mc: 71.91, lo: 70.60, hi: 74.77 } },
  ];

  const W = 628, left = 216, right = 54, top = 28, bottom = 32;
  const rowH = 48, sepH = 28;
  let y = top;
  const pos = rows.map(r => {
    const cur = y;
    y += r.sep ? sepH : rowH;
    return { ...r, y: cur };
  });
  const H = y + bottom;
  const sx = v => left + (v / 100) * (W - left - right);

  let svg = `<svg viewBox="0 0 ${W} ${H}" height="${H}">`;
  for (let t = 0; t <= 100; t += 20) {
    const x = sx(t);
    svg += `<line x1="${x}" y1="${top - 4}" x2="${x}" y2="${H - bottom}" stroke="#e2e8f0" stroke-width="1"/>`;
    svg += `<text x="${x}" y="${H - 8}" text-anchor="middle" font-size="13.5" fill="#475569" font-family="ui-monospace,monospace">${t}</text>`;
  }
  svg += `<text x="${sx(50)}" y="${H + 10}" text-anchor="middle" font-size="13" font-weight="600" fill="#64748b">Surprisal (bits, lower = easier)</text>`;

  const refX = sx(49.18);
  svg += `<line x1="${refX}" y1="${top - 6}" x2="${refX}" y2="${H - bottom}" stroke="#d97706" stroke-width="2" stroke-dasharray="5 4"/>`;
  svg += `<text x="${refX}" y="${top - 12}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#b45309">Arthur: 49.2 bits</text>`;

  for (const r of pos) {
    if (r.sep) {
      svg += `<line x1="${left}" y1="${r.y + 14}" x2="${W - right}" y2="${r.y + 14}" stroke="#cbd5e1" stroke-dasharray="3 3"/>`;
      svg += `<text x="${left - 12}" y="${r.y + 19}" text-anchor="end" font-size="13" font-weight="700" fill="#64748b" letter-spacing="0.03em">${r.sep.toUpperCase()}</text>`;
      continue;
    }
    svg += `<text x="${left - 12}" y="${r.y + 27}" text-anchor="end" font-size="14.5" font-weight="600" fill="#0f172a">${r.label}</text>`;

    const oy = r.y + 6, bh = 15;
    const ox = sx(r.opus.mc), olo = sx(r.opus.lo), ohi = sx(r.opus.hi);
    svg += `<rect x="${left}" y="${oy}" width="${ox - left}" height="${bh}" rx="3" fill="#4f46e5"/>`;
    svg += `<line x1="${olo}" y1="${oy + bh/2}" x2="${ohi}" y2="${oy + bh/2}" stroke="#1e1b4b" stroke-width="2"/>`;
    svg += `<line x1="${olo}" y1="${oy + 2.5}" x2="${olo}" y2="${oy + bh - 2.5}" stroke="#1e1b4b" stroke-width="2"/>`;
    svg += `<line x1="${ohi}" y1="${oy + 2.5}" x2="${ohi}" y2="${oy + bh - 2.5}" stroke="#1e1b4b" stroke-width="2"/>`;
    svg += `<text x="${Math.max(ox, ohi) + 8}" y="${oy + 12.5}" font-size="13.5" font-weight="700" fill="#312e81" font-family="ui-monospace,monospace">${r.opus.mc.toFixed(1)}</text>`;

    const sy = r.y + 24;
    const sxEnd = sx(r.sol.mc), slo = sx(r.sol.lo), shi = sx(r.sol.hi);
    svg += `<rect x="${left}" y="${sy}" width="${sxEnd - left}" height="${bh}" rx="3" fill="#0d9488" opacity="0.85"/>`;
    svg += `<line x1="${slo}" y1="${sy + bh/2}" x2="${shi}" y2="${sy + bh/2}" stroke="#134e4a" stroke-width="1.8"/>`;
    svg += `<line x1="${slo}" y1="${sy + 2.5}" x2="${slo}" y2="${sy + bh - 2.5}" stroke="#134e4a" stroke-width="1.8"/>`;
    svg += `<line x1="${shi}" y1="${sy + 2.5}" x2="${shi}" y2="${sy + bh - 2.5}" stroke="#134e4a" stroke-width="1.8"/>`;
    svg += `<text x="${Math.max(sxEnd, shi) + 8}" y="${sy + 12.5}" font-size="13.5" font-weight="600" fill="#115e59" font-family="ui-monospace,monospace">${r.sol.mc.toFixed(1)}</text>`;
  }
  svg += `</svg>`;

  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}</style></head><body>
  <div class="canvas" id="root" style="padding-bottom:32px">
    <h1>Prompt Ablation on the Anthropic Title</h1>
    <div class="legend">
      <span class="legend-item"><span class="swatch" style="background:#4f46e5"></span>Claude Opus 5.5</span>
      <span class="legend-item"><span class="swatch" style="background:#0d9488"></span>GPT-6.2 Sol</span>
    </div>
    ${svg}
  </div></body></html>`;
}

function fig2Html() {
  const W = 628, left = 212, right = 24, top = 30, bottom = 46;
  const rows = [
    { label: 'Blueprint only', oov: true },
    { label: "Arthur's tweet prompt", cands: 2059770526591, text: '2.06T', color: '#d97706' },
    { label: "Arthur's GitHub prompt", cands: 121606573522, text: '121.6B', color: '#2563eb' },
    { label: "Arthur's published corpus", cands: 30000000000, text: '30.0B', color: '#059669' },
  ];

  const rowH = 56;
  const H = top + rows.length * rowH + bottom;
  const minLog = 9, maxLog = 13; // 1B to 10T
  const sx = logv => left + ((logv - minLog) / (maxLog - minLog)) * (W - left - right);

  let svg = `<svg viewBox="0 0 ${W} ${H}" height="${H}">`;
  const ticks = [
    [9, '1B'],
    [10, '10B'],
    [11, '100B'],
    [12, '1T'],
    [13, '10T'],
  ];
  for (const [lv, lbl] of ticks) {
    const x = sx(lv);
    svg += `<line x1="${x}" y1="${top - 4}" x2="${x}" y2="${H - bottom}" stroke="#e2e8f0" stroke-width="1"/>`;
    svg += `<text x="${x}" y="${H - 22}" text-anchor="middle" font-size="13.5" fill="#475569" font-family="ui-monospace,monospace">${lbl}</text>`;
  }
  svg += `<text x="${(left + W - right) / 2}" y="${H - 2}" text-anchor="middle" font-size="13" font-weight="600" fill="#64748b">Candidates hashed (log scale)</text>`;

  const hrX = sx(Math.log10(1.08e11));
  svg += `<line x1="${hrX}" y1="${top - 6}" x2="${hrX}" y2="${H - bottom}" stroke="#64748b" stroke-width="1.8" stroke-dasharray="5 4"/>`;
  svg += `<text x="${hrX}" y="${top - 12}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#334155">~1 hr (RTX 4070 SUPER)</text>`;

  rows.forEach((r, idx) => {
    const ry = top + idx * rowH;
    svg += `<text x="${left - 14}" y="${ry + 31}" text-anchor="end" font-size="15" font-weight="600" fill="#0f172a">${r.label}</text>`;
    if (r.oov) {
      svg += `<rect x="${left}" y="${ry + 10}" width="${W - left - right}" height="34" rx="5" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.8" stroke-dasharray="5 4"/>`;
      svg += `<text x="${left + (W - left - right) / 2}" y="${ry + 32}" text-anchor="middle" font-size="15" font-weight="700" fill="#b91c1c">∞  (Out of Vocabulary)</text>`;
    } else {
      const xEnd = sx(Math.log10(r.cands));
      svg += `<rect x="${left}" y="${ry + 10}" width="${Math.max(12, xEnd - left)}" height="34" rx="5" fill="${r.color}"/>`;
      svg += `<text x="${xEnd - 10}" y="${ry + 32}" text-anchor="end" font-size="15" font-weight="700" fill="#ffffff" font-family="ui-monospace,monospace">${r.text}</text>`;
    }
  });
  svg += `</svg>`;

  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}</style></head><body>
  <div class="canvas" id="root">
    <h1>4-Gram GPU Search Cost (Anthropic Title)</h1>
    ${svg}
  </div></body></html>`;
}

function fig3Html() {
  const papers = [
    { name: 'Verifiable graph queries', qwen: 22.9, badge: 'HARD', badgeBg: '#fef3c7', badgeFg: '#92400e', res: '802B' },
    { name: 'Industrial PQC intro', qwen: 29.9, badge: 'OOV', badgeBg: '#fee2e2', badgeFg: '#991b1b', res: '∞' },
    { name: 'Quantum key exchange', qwen: 35.0, badge: 'EASY', badgeBg: '#dcfce7', badgeFg: '#166534', res: '8,591' },
    { name: 'PQC adoption in TLS', qwen: 47.5, badge: 'OOV', badgeBg: '#fee2e2', badgeFg: '#991b1b', res: '∞' },
    { name: 'PQC adoption in SSH', qwen: 48.9, badge: 'OOV', badgeBg: '#fee2e2', badgeFg: '#991b1b', res: '∞' },
  ];

  const rowsHtml = papers.map(p => {
    const pct = Math.min(100, (p.qwen / 55) * 100);
    return `
      <tr>
        <td class="col-paper">${p.name}</td>
        <td class="col-qwen">
          <div class="q-row">
            <div class="q-track"><div class="q-fill" style="width:${pct.toFixed(1)}%"></div></div>
            <span class="q-num">${p.qwen.toFixed(1)}b</span>
          </div>
        </td>
        <td class="col-4g">
          <div class="o-row">
            <span class="badge" style="background:${p.badgeBg};color:${p.badgeFg}">${p.badge}</span>
            <span class="o-num">${p.res}</span>
          </div>
        </td>
      </tr>
    `;
  }).join('');

  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}
    table { width: 100%; border-collapse: separate; border-spacing: 0 10px; }
    th {
      text-align: left;
      font-size: 13px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: #64748b;
      padding: 0 12px 6px 12px;
      border-bottom: 2px solid #e2e8f0;
    }
    tbody tr { background: #f8fafc; }
    tbody td {
      padding: 13px 12px;
      border-top: 1px solid #e2e8f0;
      border-bottom: 1px solid #e2e8f0;
      vertical-align: middle;
    }
    tbody td:first-child { border-left: 1px solid #e2e8f0; border-radius: 8px 0 0 8px; }
    tbody td:last-child { border-right: 1px solid #e2e8f0; border-radius: 0 8px 8px 0; }
    .col-paper { width: 41%; font-size: 15.5px; font-weight: 600; color: #0f172a; }
    .col-qwen { width: 32%; }
    .col-4g { width: 27%; }
    .q-row { display: flex; align-items: center; gap: 10px; }
    .q-track { flex: 1; height: 13px; background: #e2e8f0; border-radius: 7px; overflow: hidden; }
    .q-fill { height: 100%; background: #4f46e5; border-radius: 7px; }
    .q-num { font-family: ui-monospace, monospace; font-size: 14.5px; font-weight: 700; color: #1e293b; width: 48px; text-align: right; }
    .o-row { display: flex; align-items: center; gap: 10px; }
    .badge { font-size: 12.5px; font-weight: 800; padding: 3px 9px; border-radius: 5px; letter-spacing: 0.03em; min-width: 58px; text-align: center; }
    .o-num { font-family: ui-monospace, monospace; font-size: 15.5px; font-weight: 700; color: #0f172a; }
  </style></head><body>
  <div class="canvas" id="root">
    <h1>Blind 4-Gram Search: 5 Post-Cutoff Papers</h1>
    <table>
      <thead>
        <tr>
          <th>Paper</th>
          <th>LLM Surprisal</th>
          <th>4-Gram Candidates</th>
        </tr>
      </thead>
      <tbody>
        ${rowsHtml}
      </tbody>
    </table>
  </div></body></html>`;
}

async function renderAll() {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width: 800, height: 1000 }, deviceScaleFactor: 2 });
  const page = await context.newPage();

  const figs = [
    ['fig1_prompt_ablation.png', fig1Html()],
    ['fig2_4gram_prompt_sensitivity.png', fig2Html()],
    ['fig3_blind_arxiv_stress_test.png', fig3Html()],
  ];

  for (const [name, html] of figs) {
    await page.setContent(html, { waitUntil: 'load' });
    const el = page.locator('#root');
    const outPath = path.join(OUT_DIR, name);
    await el.screenshot({ path: outPath });
    const box = await el.boundingBox();
    console.log(`Saved ${outPath} (${Math.round(box.width * 2)}x${Math.round(box.height * 2)} px)`);
  }

  await browser.close();
}

renderAll().catch(err => { console.error(err); process.exit(1); });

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

function fig1aHtml() {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}
    .prompt-box {
      background: #f8fafc;
      border: 1.5px solid #e2e8f0;
      border-radius: 10px;
      padding: 18px 20px;
      font-size: 15.5px;
      line-height: 1.9;
      color: #1e293b;
    }
    .hl-prem {
      background: #ffe4e6;
      color: #881337;
      border-bottom: 2px solid #e11d48;
      padding: 2px 5px;
      border-radius: 4px;
      font-weight: 600;
      -webkit-box-decoration-break: clone;
      box-decoration-break: clone;
    }
    .hl-bp {
      background: #e0e7ff;
      color: #312e81;
      border-bottom: 2px solid #4f46e5;
      padding: 2px 5px;
      border-radius: 4px;
      font-weight: 600;
      -webkit-box-decoration-break: clone;
      box-decoration-break: clone;
    }
    .hl-tech {
      background: #fef3c7;
      color: #78350f;
      border-bottom: 2px solid #d97706;
      padding: 2px 5px;
      border-radius: 4px;
      font-weight: 600;
      -webkit-box-decoration-break: clone;
      box-decoration-break: clone;
    }
    .key {
      display: flex;
      flex-wrap: wrap;
      gap: 10px 20px;
      margin: 0 0 14px 0;
      font-size: 14px;
      font-weight: 600;
      color: #334155;
    }
    .key-item {
      display: inline-flex;
      align-items: center;
      gap: 7px;
    }
    .k-box {
      width: 14px;
      height: 14px;
      border-radius: 4px;
      display: inline-block;
      flex-shrink: 0;
    }
    .swap-box {
      margin-top: 12px;
      background: #fff1f2;
      border: 1.5px solid #fecdd3;
      border-left: 4px solid #e11d48;
      border-radius: 8px;
      padding: 13px 16px;
      font-size: 14.5px;
      line-height: 1.6;
      color: #4c0519;
    }
    .swap-label {
      font-size: 13px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      color: #be123c;
      margin-bottom: 5px;
    }
  </style></head><body>
  <div class="canvas" id="root">
    <h1>Arthur’s Prompt &amp; Ablated Clauses</h1>
    <div class="key">
      <span class="key-item"><span class="k-box" style="background:#ffe4e6;border:1.5px solid #e11d48"></span>Not confirmed at time of first hash</span>
      <span class="key-item"><span class="k-box" style="background:#e0e7ff;border:1.5px solid #4f46e5"></span>4-slot blueprint</span>
      <span class="key-item"><span class="k-box" style="background:#fef3c7;border:1.5px solid #d97706"></span>Technical parenthetical</span>
    </div>
    <div class="prompt-box">
      <span class="hl-prem">Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography.</span> Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles <span class="hl-bp">specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure</span>. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible <span class="hl-tech">(considering known barriers for general LWE vs Euclidean/quadratic-form and structured/algebraic lattices, NIST PQC algebraic structures, and realistic complexity regimes between polynomial and exponential)</span>, list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
    </div>
    <div class="swap-box">
      <div class="swap-label">Replaced in “Public clues + style” with:</div>
      “A cryptographer says the hash represents the title of a forthcoming Anthropic cryptanalysis paper and that the result does not concern RSA. A recent MIT lattice workshop's public agenda separately listed a talk on quantum algorithms for lattices and a panel on Anthropic results.”
    </div>
  </div></body></html>`;
}

function fig1Html() {
  const spans = [
    { key: 'qp', name: 'Quasi-polynomial', color: '#2563eb' },
    { key: 'qa', name: 'quantum algorithms', color: '#0d9488' },
    { key: 'il', name: 'for integral lattices', color: '#dc2626' },
    { key: 'ml', name: 'and module lattices', color: '#d97706' },
    { key: 'sr', name: 'of small rank', color: '#7c3aed' },
    { key: 'cy', name: 'over power-of-two cyclotomic rings', color: '#16a34a' },
  ];

  // Exact Claude Opus 5.5 mixture-weighted phrase bits + total MC bits from all_results.json.
  // The tiny light-gray tail cap (1.3–3.7b) is EOS + rollout-averaging cost so total bar length = exact MC total.
  const rows = [
    { label: 'Public clues + style', mc: 87.95, qp: 15.32, qa: 4.64, il: 21.80, ml: 7.72, sr: 15.11, cy: 21.67 },
    { label: '+ 4-slot blueprint', mc: 59.25, qp: 9.43, qa: 5.55, il: 24.53, ml: 5.35, sr: 3.85, cy: 7.85 },
    { label: "Arthur's full prompt", mc: 57.13, qp: 11.54, qa: 0.75, il: 29.88, ml: 5.45, sr: 3.96, cy: 1.83 },
    { sep: 'Leave-one-out from Arthur’s prompt' },
    { label: '− "Euclidean / quad. form"', mc: 57.95, qp: 12.53, qa: 2.54, il: 28.27, ml: 5.90, sr: 3.17, cy: 3.64 },
    { label: '− "poly to exponential"', mc: 63.37, qp: 17.14, qa: 3.65, il: 25.90, ml: 5.70, sr: 4.56, cy: 4.84 },
    { label: '− "rank / parameter"', mc: 62.78, qp: 12.73, qa: 1.16, il: 25.81, ml: 6.53, sr: 11.37, cy: 3.89 },
    { label: '− "NIST PQC structures"', mc: 74.16, qp: 8.39, qa: 9.05, il: 25.98, ml: 7.27, sr: 4.54, cy: 16.88 },
  ];

  const W = 628, left = 212, right = 54, top = 28, bottom = 44;
  const rowH = 44, sepH = 30;
  let y = top;
  const pos = rows.map(r => {
    const cur = y;
    y += r.sep ? sepH : rowH;
    return { ...r, y: cur };
  });
  const H = y + bottom;
  const maxBits = 95;
  const sx = v => left + (v / maxBits) * (W - left - right);
  const sw = v => (v / maxBits) * (W - left - right);

  let svg = `<svg viewBox="0 0 ${W} ${H}" height="${H}">`;
  for (let t = 0; t <= 80; t += 20) {
    const x = sx(t);
    svg += `<line x1="${x}" y1="${top - 4}" x2="${x}" y2="${H - bottom}" stroke="#e2e8f0" stroke-width="1"/>`;
    svg += `<text x="${x}" y="${H - 22}" text-anchor="middle" font-size="13.5" fill="#475569" font-family="ui-monospace,monospace">${t}</text>`;
  }
  svg += `<text x="${(left + W - right) / 2}" y="${H - 2}" text-anchor="middle" font-size="13" font-weight="600" fill="#64748b">Surprisal (bits, Claude Opus 5.5 → Qwen3.5-35B)</text>`;

  // Arthur's 49.2-bit reference line (drawn behind bars)
  const refX = sx(49.18);
  svg += `<line x1="${refX}" y1="${top - 6}" x2="${refX}" y2="${H - bottom}" stroke="#64748b" stroke-width="1.8" stroke-dasharray="5 4"/>`;
  svg += `<text x="${refX}" y="${top - 12}" text-anchor="middle" font-size="13" font-weight="700" fill="#334155">Arthur: 49.2 bits</text>`;

  for (const r of pos) {
    if (r.sep) {
      svg += `<line x1="${left}" y1="${r.y + 15}" x2="${W - right}" y2="${r.y + 15}" stroke="#cbd5e1" stroke-dasharray="3 3"/>`;
      svg += `<text x="${left - 12}" y="${r.y + 19}" text-anchor="end" font-size="11.5" font-weight="700" fill="#64748b" letter-spacing="0.02em">LEAVE-ONE-OUT</text>`;
      continue;
    }
    const by = r.y + 7, bh = 28;
    svg += `<text x="${left - 12}" y="${by + 19}" text-anchor="end" font-size="14.5" font-weight="600" fill="#0f172a">${r.label}</text>`;

    let acc = 0;
    const spanSum = spans.reduce((s, sp) => s + r[sp.key], 0);
    const tail = Math.max(0, r.mc - spanSum);

    // Clip group for clean rounded bar ends
    const clipId = `bar-${Math.round(r.y)}`;
    svg += `<defs><clipPath id="${clipId}"><rect x="${left}" y="${by}" width="${sw(r.mc)}" height="${bh}" rx="4"/></clipPath></defs>`;
    svg += `<g clip-path="url(#${clipId})">`;
    for (const s of spans) {
      const val = r[s.key];
      const bx = left + sw(acc);
      const bw = sw(val);
      svg += `<rect x="${bx}" y="${by}" width="${bw + 0.4}" height="${bh}" fill="${s.color}"/>`;
      if (bw >= 26.5) {
        svg += `<text x="${bx + bw / 2}" y="${by + 18.5}" text-anchor="middle" font-size="12" font-weight="700" fill="#ffffff" font-family="ui-monospace,monospace">${val.toFixed(1)}</text>`;
      }
      acc += val;
    }
    if (tail > 0.1) {
      svg += `<rect x="${left + sw(acc)}" y="${by}" width="${sw(tail) + 0.5}" height="${bh}" fill="#cbd5e1"/>`;
    }
    svg += `</g>`;

    svg += `<text x="${left + sw(r.mc) + 8}" y="${by + 19}" font-size="14" font-weight="700" fill="#0f172a" font-family="ui-monospace,monospace">${r.mc.toFixed(1)}</text>`;
  }
  svg += `</svg>`;

  const titlePills = spans.map(
    s => `<span class="title-pill" style="background:${s.color}18;color:${s.color};border-color:${s.color}55"><span class="pill-dot" style="background:${s.color}"></span>${s.name}</span>`
  ).join(' ');

  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}
    .title-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin: 0 0 18px 0;
      line-height: 1.3;
    }
    .title-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 13.5px;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 5px;
      border: 1.5px solid;
    }
    .pill-dot {
      width: 9px;
      height: 9px;
      border-radius: 2px;
      flex-shrink: 0;
    }
  </style></head><body>
  <div class="canvas" id="root">
    <h1>Where the Bits Drop: Prompt Ablation on the Anthropic Title</h1>
    <div class="title-legend">${titlePills}</div>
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
    ['fig1a_prompt_anatomy.png', fig1aHtml()],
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

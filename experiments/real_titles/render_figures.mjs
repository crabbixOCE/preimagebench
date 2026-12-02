#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
// Locate globally installed playwright next to node
const globalLib = path.resolve(path.dirname(process.execPath), '../lib/node_modules');
const { chromium } = require(path.join(globalLib, 'playwright'));

const OUT_DIR = path.resolve('figures');
fs.mkdirSync(OUT_DIR, { recursive: true });

const BASE_CSS = `
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #111827;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .canvas {
    width: 920px;
    padding: 28px 32px 26px 32px;
    background: #ffffff;
  }
  h1 {
    font-size: 21px;
    font-weight: 700;
    letter-spacing: -0.015em;
    margin: 0 0 6px 0;
    color: #0f172a;
  }
  .subtitle {
    font-size: 13.5px;
    color: #475569;
    margin: 0 0 18px 0;
    line-height: 1.45;
  }
  .section-hdr {
    font-size: 14px;
    font-weight: 700;
    color: #1e293b;
    margin: 18px 0 8px 0;
  }
  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 10px 18px;
    font-size: 12.5px;
    color: #334155;
    margin: 0 0 12px 0;
  }
  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }
  .swatch {
    width: 12px;
    height: 12px;
    border-radius: 3px;
    display: inline-block;
    flex-shrink: 0;
  }
  .footnote {
    margin-top: 14px;
    padding-top: 10px;
    border-top: 1px solid #e2e8f0;
    font-size: 12px;
    color: #64748b;
    line-height: 1.45;
  }
  svg { display: block; width: 100%; overflow: visible; }
`;

function fig1Html() {
  const rows = [
    { label: 'Nov 30 public clues + ePrint style', sub: 'No structural blueprint, no technical jargon', opus: { mc: 87.95, lo: 86.95, hi: 90.25 }, sol: { mc: 89.97, lo: 88.78, hi: 92.23 } },
    { label: '+ 4-slot title blueprint only', sub: 'Complexity, lattice family, rank, ring (no jargon)', opus: { mc: 59.25, lo: 57.76, hi: 66.94 }, sol: { mc: 65.65, lo: 64.46, hi: 68.55 } },
    { label: "Arthur's full prompt", sub: 'Adds technical steering parenthetical', opus: { mc: 57.13, lo: 55.60, hi: 62.15 }, sol: { mc: 68.62, lo: 67.84, hi: 70.02 } },
    { sep: 'Leave-one-out from Arthur’s full prompt' },
    { label: 'Drop "Euclidean / quadratic-form"', sub: 'Tests hint targeting "integral lattices"', opus: { mc: 57.95, lo: 56.72, hi: 61.63 }, sol: { mc: 65.87, lo: 64.64, hi: 68.90 } },
    { label: 'Drop "NIST PQC algebraic structures"', sub: 'Tests hint targeting cyclotomic rings', opus: { mc: 74.16, lo: 73.01, hi: 78.84 }, sol: { mc: 68.24, lo: 67.08, hi: 70.95 } },
    { label: 'Drop "between poly & exponential"', sub: 'Tests hint targeting "Quasi-polynomial"', opus: { mc: 63.37, lo: 62.17, hi: 65.90 }, sol: { mc: 66.48, lo: 65.95, hi: 67.24 } },
    { label: 'Drop "rank / parameter regime"', sub: 'Tests hint targeting "of small rank"', opus: { mc: 62.78, lo: 61.77, hi: 64.80 }, sol: { mc: 71.91, lo: 70.60, hi: 74.77 } },
  ];

  const W = 856, left = 290, right = 72, top = 26, bottom = 28;
  const rowH = 44, sepH = 26;
  let y = top;
  const pos = rows.map(r => {
    const cur = y;
    y += r.sep ? sepH : rowH;
    return { ...r, y: cur };
  });
  const H1 = y + bottom;
  const sx = v => left + (v / 100) * (W - left - right);

  let svg1 = `<svg viewBox="0 0 ${W} ${H1}" height="${H1}">`;
  for (let t = 0; t <= 100; t += 20) {
    const x = sx(t);
    svg1 += `<line x1="${x}" y1="${top - 6}" x2="${x}" y2="${H1 - bottom}" stroke="#e2e8f0" stroke-width="1"/>`;
    svg1 += `<text x="${x}" y="${H1 - 7}" text-anchor="middle" font-size="12" fill="#64748b" font-family="ui-monospace,monospace">${t} bits</text>`;
  }
  const refX = sx(49.18);
  svg1 += `<line x1="${refX}" y1="${top - 8}" x2="${refX}" y2="${H1 - bottom}" stroke="#d97706" stroke-width="2" stroke-dasharray="5 4"/>`;
  svg1 += `<text x="${refX}" y="${top - 12}" text-anchor="middle" font-size="12" font-weight="700" fill="#b45309" font-family="ui-monospace,monospace">Arthur’s estimate: 49.2 bits</text>`;

  for (const r of pos) {
    if (r.sep) {
      svg1 += `<line x1="${left}" y1="${r.y + 13}" x2="${W - right}" y2="${r.y + 13}" stroke="#cbd5e1" stroke-dasharray="3 3"/>`;
      svg1 += `<text x="${left - 12}" y="${r.y + 17}" text-anchor="end" font-size="11.5" font-weight="700" fill="#64748b" letter-spacing="0.02em">${r.sep.toUpperCase()}</text>`;
      continue;
    }
    svg1 += `<text x="${left - 12}" y="${r.y + 17}" text-anchor="end" font-size="13" font-weight="600" fill="#0f172a">${r.label}</text>`;
    svg1 += `<text x="${left - 12}" y="${r.y + 32}" text-anchor="end" font-size="11.5" fill="#64748b">${r.sub}</text>`;

    // Opus bar (top)
    const oy = r.y + 6, bh = 13;
    const ox = sx(r.opus.mc), olo = sx(r.opus.lo), ohi = sx(r.opus.hi);
    svg1 += `<rect x="${left}" y="${oy}" width="${ox - left}" height="${bh}" rx="3" fill="#4f46e5"/>`;
    svg1 += `<line x1="${olo}" y1="${oy + bh/2}" x2="${ohi}" y2="${oy + bh/2}" stroke="#1e1b4b" stroke-width="1.8"/>`;
    svg1 += `<line x1="${olo}" y1="${oy + 2}" x2="${olo}" y2="${oy + bh - 2}" stroke="#1e1b4b" stroke-width="1.8"/>`;
    svg1 += `<line x1="${ohi}" y1="${oy + 2}" x2="${ohi}" y2="${oy + bh - 2}" stroke="#1e1b4b" stroke-width="1.8"/>`;
    svg1 += `<text x="${Math.max(ox, ohi) + 7}" y="${oy + 10.5}" font-size="12" font-weight="700" fill="#312e81" font-family="ui-monospace,monospace">${r.opus.mc.toFixed(1)}</text>`;

    // Sol bar (bottom)
    const sy = r.y + 22;
    const sxEnd = sx(r.sol.mc), slo = sx(r.sol.lo), shi = sx(r.sol.hi);
    svg1 += `<rect x="${left}" y="${sy}" width="${sxEnd - left}" height="${bh}" rx="3" fill="#0d9488" opacity="0.82"/>`;
    svg1 += `<line x1="${slo}" y1="${sy + bh/2}" x2="${shi}" y2="${sy + bh/2}" stroke="#134e4a" stroke-width="1.6"/>`;
    svg1 += `<line x1="${slo}" y1="${sy + 2}" x2="${slo}" y2="${sy + bh - 2}" stroke="#134e4a" stroke-width="1.6"/>`;
    svg1 += `<line x1="${shi}" y1="${sy + 2}" x2="${shi}" y2="${sy + bh - 2}" stroke="#134e4a" stroke-width="1.6"/>`;
    svg1 += `<text x="${Math.max(sxEnd, shi) + 7}" y="${sy + 10.5}" font-size="12" font-weight="600" fill="#115e59" font-family="ui-monospace,monospace">${r.sol.mc.toFixed(1)}</text>`;
  }
  svg1 += `</svg>`;

  // Panel B: Per-phrase stacked bar (Opus 5.5 mixture-weighted bits)
  const spans = [
    { key: 'qp', name: 'Quasi-polynomial', color: '#2563eb' },
    { key: 'qa', name: 'quantum algorithms', color: '#10b981' },
    { key: 'il', name: 'for integral lattices', color: '#dc2626' },
    { key: 'ml', name: 'and module lattices', color: '#d97706' },
    { key: 'sr', name: 'of small rank', color: '#7c3aed' },
    { key: 'cy', name: 'over power-of-two cyclotomic rings', color: '#0284c7' },
  ];
  const sRows = [
    { label: 'Nov 30 public clues + ePrint style', qp: 15.32, qa: 4.64, il: 21.80, ml: 7.72, sr: 15.11, cy: 21.67 },
    { label: '+ 4-slot title blueprint only', qp: 9.43, qa: 5.55, il: 24.53, ml: 5.35, sr: 3.85, cy: 7.85 },
    { label: "Arthur's full prompt", qp: 11.54, qa: 0.75, il: 29.88, ml: 5.45, sr: 3.96, cy: 1.83 },
    { label: 'Drop "NIST PQC structures"', qp: 8.39, qa: 9.05, il: 25.98, ml: 7.27, sr: 4.54, cy: 16.88 },
    { label: 'Drop "between poly & exponential"', qp: 17.14, qa: 3.65, il: 25.90, ml: 5.70, sr: 4.56, cy: 4.84 },
    { label: 'Drop "rank / parameter regime"', qp: 12.73, qa: 1.16, il: 25.81, ml: 6.53, sr: 11.37, cy: 3.89 },
  ];
  const top2 = 8, bottom2 = 26, rh2 = 34;
  const H2 = top2 + sRows.length * rh2 + bottom2;
  const sw = v => (v / 95) * (W - left - right);

  let svg2 = `<svg viewBox="0 0 ${W} ${H2}" height="${H2}">`;
  for (let t = 0; t <= 80; t += 20) {
    const x = left + sw(t);
    svg2 += `<line x1="${x}" y1="${top2}" x2="${x}" y2="${H2 - bottom2}" stroke="#e2e8f0" stroke-width="1"/>`;
    svg2 += `<text x="${x}" y="${H2 - 7}" text-anchor="middle" font-size="12" fill="#64748b" font-family="ui-monospace,monospace">${t} bits</text>`;
  }
  sRows.forEach((r, idx) => {
    const ry = top2 + idx * rh2;
    svg2 += `<text x="${left - 12}" y="${ry + 18}" text-anchor="end" font-size="12.5" font-weight="600" fill="#0f172a">${r.label}</text>`;
    let acc = 0;
    for (const s of spans) {
      const val = r[s.key];
      const bw = sw(val);
      const bx = left + sw(acc);
      svg2 += `<rect x="${bx}" y="${ry + 4}" width="${Math.max(1, bw)}" height="22" fill="${s.color}"/>`;
      if (bw >= 34) {
        svg2 += `<text x="${bx + bw/2}" y="${ry + 19}" text-anchor="middle" font-size="11" font-weight="700" fill="#ffffff" font-family="ui-monospace,monospace">${val.toFixed(1)}</text>`;
      }
      acc += val;
    }
    svg2 += `<text x="${left + sw(acc) + 8}" y="${ry + 19}" font-size="12" font-weight="700" fill="#0f172a" font-family="ui-monospace,monospace">${acc.toFixed(1)}b</text>`;
  });
  svg2 += `</svg>`;

  const spanLegend = spans.map(s => `<span class="legend-item"><span class="swatch" style="background:${s.color}"></span>${s.name}</span>`).join('');

  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}</style></head><body>
  <div class="canvas" id="root">
    <h1>What Actually Lowers the Anthropic Title’s Surprisal?</h1>
    <div class="subtitle">Clause-by-clause ablation on the 126-character committed title, scored with Qwen3.5-35B-A3B (Monte Carlo mixture over reasoning rollouts, ±95% bootstrap CI). Lower bits = smaller effective search space.</div>
    <div class="legend">
      <span class="legend-item"><span class="swatch" style="background:#4f46e5"></span><strong>Claude Opus 5.5</strong> (n=8 per ablation; full Arthur n=16; drop-rank n=7)</span>
      <span class="legend-item"><span class="swatch" style="background:#0d9488"></span><strong>GPT-6.2 Sol</strong> (n=16 across all variants)</span>
    </div>
    ${svg1}
    <div class="section-hdr">Per-Phrase Surprisal Breakdown (Claude Opus 5.5, probability-weighted span bits)</div>
    <div class="subtitle" style="margin-bottom:10px">Shows each phrase’s contribution inside the dominant rollouts (totals exclude EOS and the +log₂K mixture averaging penalty).</div>
    <div class="legend">${spanLegend}</div>
    ${svg2}
    <div class="footnote">Note: The 4-slot blueprint alone cuts surprisal by 28.7 bits on Opus (88.0 → 59.3) and 24.3 bits on Sol (90.0 → 65.7). Across all variants, "for integral lattices" stays stuck at 22–30 bits because neither model guessed the exact phrase "integral lattices" during reasoning (0/16 on both).</div>
  </div></body></html>`;
}

function fig2Html() {
  // Log10 scale from 10^9 (1B) to 10^13 (10T), plus explicit OOV callout row
  const W = 856, left = 285, right = 195, top = 30, bottom = 36;
  const rows = [
    {
      label: '4-slot title blueprint only',
      sub: 'No technical jargon, no "compound A and B"',
      oov: true,
      note: 'Missing "integral" in 1,536 titles',
    },
    {
      label: "Arthur's tweet prompt (bulk)",
      sub: 'Adds "Euclidean/quadratic-form", NIST PQC, poly–exp',
      cands: 2059770526591,
      bits: 48.31,
      time: '~19 hrs on 4070S (~2.4h on 8×4090)',
      color: '#d97706',
    },
    {
      label: "Arthur's GitHub repo prompt",
      sub: 'Adds "compound \'A and B\' lattice targets", 7–20 words',
      cands: 121606573522,
      bits: 43.26,
      time: '~1.1 hrs on 4070S (~8 min on 8×4090)',
      color: '#2563eb',
    },
    {
      label: "Arthur's published corpus",
      sub: '1,758 titles (Opus + Sonnet + 16 CoT rollouts)',
      cands: 30000000000,
      bits: 41.12,
      time: '~17 min on 4070S (~45 min on 3060)',
      color: '#059669',
    },
  ];

  const rowH = 68;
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
    svg += `<line x1="${x}" y1="${top - 6}" x2="${x}" y2="${H - bottom}" stroke="#e2e8f0" stroke-width="1"/>`;
    svg += `<text x="${x}" y="${H - 12}" text-anchor="middle" font-size="12" fill="#64748b" font-family="ui-monospace,monospace">${lbl}</text>`;
  }
  // 1-hour on 1x 4070 SUPER (~108B at 30M/s) — subtle slate line drawn behind text with white halos
  const hrX = sx(Math.log10(1.08e11));
  svg += `<line x1="${hrX}" y1="${top - 8}" x2="${hrX}" y2="${H - bottom}" stroke="#64748b" stroke-width="1.6" stroke-dasharray="5 4" opacity="0.75"/>`;
  svg += `<text x="${hrX}" y="${top - 13}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#334155">~1 hr on 1× RTX 4070 SUPER (~108B)</text>`;

  rows.forEach((r, idx) => {
    const ry = top + idx * rowH;
    svg += `<text x="${left - 14}" y="${ry + 24}" text-anchor="end" font-size="13.5" font-weight="700" fill="#0f172a">${r.label}</text>`;
    svg += `<text x="${left - 14}" y="${ry + 41}" text-anchor="end" font-size="11.5" fill="#64748b">${r.sub}</text>`;
    if (r.oov) {
      svg += `<rect x="${left}" y="${ry + 11}" width="${W - left - right}" height="32" rx="5" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.5" stroke-dasharray="4 3"/>`;
      svg += `<text x="${left + 14}" y="${ry + 31}" font-size="13" font-weight="700" fill="#b91c1c">∞ — Out of Vocabulary (uncrackable with any GPU budget)</text>`;
      svg += `<text x="${W - right + 10}" y="${ry + 31}" font-size="12" font-weight="600" fill="#b91c1c">${r.note}</text>`;
    } else {
      const xEnd = sx(Math.log10(r.cands));
      svg += `<rect x="${left}" y="${ry + 11}" width="${Math.max(8, xEnd - left)}" height="32" rx="5" fill="${r.color}"/>`;
      const cStr = r.cands >= 1e12 ? `${(r.cands/1e12).toFixed(2)}T` : `${(r.cands/1e9).toFixed(1)}B`;
      svg += `<text x="${xEnd - 10}" y="${ry + 31}" text-anchor="end" font-size="12.5" font-weight="700" fill="#ffffff" font-family="ui-monospace,monospace">${cStr} (${r.bits.toFixed(1)}b)</text>`;
      svg += `<text x="${xEnd + 10}" y="${ry + 31}" font-size="12" font-weight="600" fill="#334155" style="paint-order:stroke;stroke:#ffffff;stroke-width:6px;stroke-linejoin:round">${r.time}</text>`;
    }
  });

  // Callout showing 17x speedup between row 1 and row 2 with clean white halo
  const y1 = top + 1 * rowH + 27;
  const y2 = top + 2 * rowH + 27;
  svg += `<text x="${left + 10}" y="${(y1 + y2)/2 + 4}" font-size="11.5" font-weight="700" fill="#1e40af" style="paint-order:stroke;stroke:#ffffff;stroke-width:6px;stroke-linejoin:round">↓ 17× fewer candidates (−5.05 bits) from adding "compound 'A and B'"</text>`;
  svg += `</svg>`;

  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}</style></head><body>
  <div class="canvas" id="root">
    <h1>How Prompt Detail Controls 4-Gram GPU Search Cost (Anthropic Title)</h1>
    <div class="subtitle">Exact Witten-Bell 4-gram DFA search cost (log scale) compiled from 16 × 100 Claude Opus 5.5 candidate titles per prompt, using Arthur B.’s exact tokenizer and compiler.</div>
    ${svg}
    <div class="footnote">GPU time estimates assume ~30M candidates/s on an RTX 4070 SUPER (~13M/s measured by Arthur on an RTX 3060; ~240M/s on 8× RTX 4090s). Exact candidate counts count all nonempty DFA sequences with Q8 cost ≤ target. With GPT-6.2 Sol instead of Opus 5.5, even Arthur’s repo prompt hit OOV (never generated "Quasi-polynomial").</div>
  </div></body></html>`;
}

function fig3Html() {
  const papers = [
    {
      name: 'Verifiable graph query system',
      clue: 'Abstract lead clue (includes system name)',
      qwen: 22.86,
      outcome: '48.0 bits · 801.8B candidates',
      detail: '~8 hrs on 4070S ("System" alone cost 20.1 bits)',
      badge: 'HARD',
      badgeBg: '#fef3c7',
      badgeFg: '#92400e',
      barColor: '#d97706',
    },
    {
      name: 'Intro to PQC in industrial applications',
      clue: 'Abstract lead clue',
      qwen: 29.86,
      outcome: '∞ — Out of Vocabulary',
      detail: 'Missed "Brief", "introduction" across 1,564 titles',
      badge: 'OOV (∞)',
      badgeBg: '#fee2e2',
      badgeFg: '#991b1b',
      barColor: '#dc2626',
    },
    {
      name: 'Quantum key exchange from quantum money',
      clue: '1-sentence rumor clue',
      qwen: 34.96,
      outcome: '16.5 bits · 8,591 candidates',
      detail: '~0.3 milliseconds on GPU — all words high-frequency',
      badge: 'CRACKABLE',
      badgeBg: '#dcfce7',
      badgeFg: '#166534',
      barColor: '#16a34a',
    },
    {
      name: 'Empirical PQC adoption status in TLS',
      clue: '1-sentence rumor clue',
      qwen: 47.47,
      outcome: '∞ — Out of Vocabulary',
      detail: 'Missed 1 word ("Empirical") across 1,561 titles',
      badge: 'OOV (∞)',
      badgeBg: '#fee2e2',
      badgeFg: '#991b1b',
      barColor: '#dc2626',
    },
    {
      name: 'Empirical PQC adoption status in SSH',
      clue: '1-sentence rumor clue',
      qwen: 48.86,
      outcome: '∞ — Out of Vocabulary',
      detail: 'Missed "Empirical", "Status" across 1,563 titles',
      badge: 'OOV (∞)',
      badgeBg: '#fee2e2',
      badgeFg: '#991b1b',
      barColor: '#dc2626',
    },
  ];

  const rowsHtml = papers.map(p => {
    const pct = Math.min(100, (p.qwen / 55) * 100);
    return `
      <tr>
        <td class="col-paper">
          <div class="p-name">${p.name}</div>
          <div class="p-clue">${p.clue}</div>
        </td>
        <td class="col-qwen">
          <div class="q-row">
            <div class="q-track"><div class="q-fill" style="width:${pct.toFixed(1)}%"></div></div>
            <span class="q-num">${p.qwen.toFixed(1)}b</span>
          </div>
        </td>
        <td class="col-4g">
          <div class="o-top">
            <span class="badge" style="background:${p.badgeBg};color:${p.badgeFg}">${p.badge}</span>
            <span class="o-main">${p.outcome}</span>
          </div>
          <div class="o-detail">${p.detail}</div>
        </td>
      </tr>
    `;
  }).join('');

  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}
    table { width: 100%; border-collapse: separate; border-spacing: 0 10px; }
    th {
      text-align: left;
      font-size: 11.5px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: #64748b;
      padding: 0 12px 4px 12px;
      border-bottom: 2px solid #e2e8f0;
    }
    tbody tr {
      background: #f8fafc;
    }
    tbody td {
      padding: 12px 12px;
      border-top: 1px solid #e2e8f0;
      border-bottom: 1px solid #e2e8f0;
      vertical-align: middle;
    }
    tbody td:first-child { border-left: 1px solid #e2e8f0; border-radius: 8px 0 0 8px; }
    tbody td:last-child { border-right: 1px solid #e2e8f0; border-radius: 0 8px 8px 0; }
    .col-paper { width: 34%; }
    .col-qwen { width: 22%; }
    .col-4g { width: 44%; }
    .p-name { font-size: 13.5px; font-weight: 700; color: #0f172a; margin-bottom: 2px; }
    .p-clue { font-size: 11.5px; color: #64748b; }
    .q-row { display: flex; align-items: center; gap: 8px; }
    .q-track { flex: 1; height: 12px; background: #e2e8f0; border-radius: 6px; overflow: hidden; }
    .q-fill { height: 100%; background: #4f46e5; border-radius: 6px; }
    .q-num { font-family: ui-monospace, monospace; font-size: 12.5px; font-weight: 700; color: #1e293b; width: 42px; text-align: right; }
    .o-top { display: flex; align-items: center; gap: 8px; margin-bottom: 3px; }
    .badge { font-size: 10.5px; font-weight: 800; padding: 2px 7px; border-radius: 4px; letter-spacing: 0.03em; white-space: nowrap; }
    .o-main { font-size: 13px; font-weight: 700; color: #0f172a; font-family: ui-monospace, monospace; }
    .o-detail { font-size: 11.5px; color: #475569; }
    .callout {
      margin-top: 10px;
      padding: 12px 14px;
      background: #f1f5f9;
      border-left: 4px solid #4f46e5;
      border-radius: 0 6px 6px 0;
      font-size: 12.5px;
      color: #1e293b;
      line-height: 1.45;
    }
  </style></head><body>
  <div class="canvas" id="root">
    <h1>Blind 4-Gram Recovery on 5 Post-Cutoff Cryptography Papers (Nov 2026)</h1>
    <div class="subtitle">Real arXiv cs.CR papers published after model knowledge cutoffs, tested with one fixed, paper-agnostic prompt (~1,500 GPT-6.2 Sol candidate titles per paper) and Arthur B.’s exact 4-gram compiler.</div>
    <table>
      <thead>
        <tr>
          <th>Post-Cutoff Paper & Clue</th>
          <th>Post-hoc LLM Surprisal (Qwen3.5)</th>
          <th>Blind 4-Gram DFA Outcome</th>
        </tr>
      </thead>
      <tbody>
        ${rowsHtml}
      </tbody>
    </table>
    <div class="callout">
      <strong>Key takeaway — feast-or-famine OOV cliff:</strong> 3 of 5 blind titles died instantly on single mundane out-of-vocabulary words ("Empirical", "Brief", "introduction"), even after lowercasing. Meanwhile, the 35.0-bit paper was <strong>~100 million× easier</strong> to crack (8,591 candidates) than the 22.9-bit paper (802 billion candidates).
    </div>
  </div></body></html>`;
}

async function renderAll() {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width: 1000, height: 1200 }, deviceScaleFactor: 2 });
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

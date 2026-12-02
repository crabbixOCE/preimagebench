<img src="assets/icon.svg" width="64" height="64" alt="">

# PreimageBench

!!!SLOP!!! the lw post is human-written ask ur agent what this slop says if u must know don't read it urself.


Empirical tests of **LLM-assisted SHA-256 preimage recovery** on unsalted text commitments:

1. **Paper-title preimage study (`experiments/real_titles/`):** Replicating and ablating Arthur B.'s surprisal analysis and 4-gram GPU DFA cracker (`murbard/hoskison_preimage`) on both the November 2026 Anthropic quantum-lattice title commitment and 20 post-cutoff arXiv `cs.CR` papers.
2. **Public X/Twitter prediction commitments (`preimagebench/`):** An isolated Docker evaluation harness testing whether frontier agents can infer and verify unsalted SHA-256 prediction hashes posted publicly on X.

---

## Key Findings (Paper-Title Study)

### 1. Clause-by-clause prompt ablation on the Anthropic title (`Qwen3.5-35B-A3B`)

![Arthur's prompt and ablated clauses](figures/fig1a_prompt_anatomy.png)

![Prompt ablation on the Anthropic title](figures/fig1_prompt_ablation.png)

- Replicating Arthur B.'s exact 16-rollout Claude Opus 5.5 + `Qwen3.5-35B-A3B` setup gave **57.13 bits** (95% bootstrap CI `55.6–62.2`, vs. his `49.18`).
- Adding just the **4-slot title blueprint** (*complexity regime, lattice family, rank/parameter regime, algebraic ring structure*) with **zero technical jargon** produces almost the entire drop: **88.0 → 59.3 bits (−28.7 bits)** on Opus 5.5 and **90.0 → 65.7 bits (−24.3 bits)** on GPT-6.2 Sol.

### 2. Prompt sensitivity of Arthur's 4-gram GPU DFA (`Opus 5.5`, 16 × 100 titles)

![4-gram GPU search cost by prompt](figures/fig2_4gram_prompt_sensitivity.png)

- **4-slot blueprint only (no jargon):** **OOV ($\infty$)** — `"integral"` never appeared across 1,536 titles.
- **Arthur's tweet prompt (adapted to bulk):** **48.31 bits** → **2.06 trillion** candidates (~19 hrs on 1× RTX 4070 SUPER / ~2.4 hrs on 8× RTX 4090s).
- **Arthur's GitHub repo prompt** (adds `"compound 'A and B' lattice targets"`): **43.26 bits** → **121.6 billion** candidates (**17× fewer**, ~1.1 hrs on 1× RTX 4070 SUPER / ~8 min on 8× RTX 4090s).

### 3. Blind 4-gram stress test on 5 post-cutoff arXiv `cs.CR` papers (Nov 2026)

| Post-Cutoff arXiv Paper (Nov 2026) | Qwen3.5 Surprisal | 4-Gram Search Outcome (~1,500 GPT-6.2 Sol titles) |
|---|---:|---|
| [VerfGraph: Efficient Zero-Knowledge Verifiable Graph Query Evaluation System](https://arxiv.org/abs/2611.04240) | 22.9 bits | **801.8B candidates** (48.0 bits) |
| [Brief introduction to post-quantum cryptography in industrial applications](https://arxiv.org/abs/2611.12479) | 29.9 bits | **∞** (OOV: `"Brief"`, `"introduction"`) |
| [Quantum Key Exchange from Public Quantum Money](https://arxiv.org/abs/2611.05985) | 35.0 bits | **8,591 candidates** (16.5 bits, ~0.3 ms GPU) |
| [Empirical Assessment of Post-Quantum Cryptography Adoption Status in TLS](https://arxiv.org/abs/2611.09707) | 47.5 bits | **∞** (OOV: `"Empirical"`) |
| [Empirical Study of Post-Quantum Cryptography Adoption Status in SSH Infrastructure](https://arxiv.org/abs/2611.09703) | 48.9 bits | **∞** (OOV: `"Empirical"`, `"Status"`) |

### 4. Live 4-gram GPU test on 5 unrevealed X prediction commitments (RTX 4070 SUPER)

- Using Arthur B.'s `hoskison_preimage` CUDA 4-gram pipeline with a 120s GPU cap per target (Gemini 4 Neon corpora, 15.27B total 4-gram candidates hashed across 480.5s GPU wall time): **1 of 5** was recovered (`@kona404`, Nov 3, 2020 — `"my prediction of the number"` → `"5%"`, verified SHA-256 `d1ce334b6a7f364b1e97ebb9e661f6d4cf6e20aa741aba4b8f198417aea18326` in 0.07s), while the other 4 (`@kostascrypto`, `@BitcoinJimmy21`, `@StewartalsopIII`, `@LinkiesLeaks`) survived 2.4B–5.5B candidates each (up to 39–43 bits).

Full structured results are in [experiments/real_titles/results/all_results.json](experiments/real_titles/results/all_results.json).

---

## Repository Layout

- `figures/` — Publication-ready PNG figures (regenerable via `node experiments/real_titles/render_figures.mjs`).
- `experiments/real_titles/` — Post-cutoff arXiv `cs.CR` dataset (`papers.json`), blind 5-tier clues (`clues.json`, `build_clues.py`), exact verbatim prompts for every figure (`PROMPTS.md`, `prompts.json`), Witten–Bell 4-gram DFA compiler & exact candidate-count DP (`four_gram/dfa.py`, `four_gram/count_bands.cpp`, `four_gram/build_model_flex.py`), native-GPU offline solver runner (`gpu_runner.py`), and consolidated experimental results (`results/all_results.json`).
- `preimagebench/` — Isolated Docker runner for public X prediction commitments (`prediction-commitments.csv`).
- `sandbox/` — Minimal Docker image and CPU-metered worker for `preimagebench`.

---

## Running the Harnesses

### Verify the real-titles clue dataset & GPU runner
```sh
python3 experiments/real_titles/build_clues.py --check
python3 experiments/real_titles/gpu_runner.py --self-test
node experiments/real_titles/render_figures.mjs
```

### Run live X prediction-commitment trials
Use Python 3.10+, Docker on Linux with cgroup v2, and Codex CLI signed in with ChatGPT:

```sh
docker build -f sandbox/Dockerfile -t preimagebench-sandbox:local .
python3 -m preimagebench list
python3 -m preimagebench run --model gpt-6.2-sol --reasoning-effort xhigh
python3 -m preimagebench transcript runs/<trial-directory> --summaries
```

Each trial gets a fresh offline Linux container with a writable `/work`, 1 CPU core, 1,500 CPU seconds, and 30 minutes wall time. The host logs full JSONL transcripts and independently verifies every `submit_preimage` call against the commitment digest.

## Additional Research Artifacts

- [`experiments/macterra/`](experiments/macterra/) — Reproducible investigation of one unresolved SHA-256 prediction commitment (`@macterra`), including the period-bounded public-post corpus, leakage-aware held-out diagnostics, ranked candidate generators, and results across three search passes (did not recover the plaintext).

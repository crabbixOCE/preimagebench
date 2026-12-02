<img src="assets/icon.svg" width="64" height="64" alt="">

# PreimageBench

Empirical tests of **LLM-assisted SHA-256 preimage recovery** on unsalted text commitments:

1. **Paper-title preimage study (`experiments/real_titles/`):** Replicating and ablating Arthur B.'s surprisal analysis and 4-gram GPU DFA cracker (`murbard/hoskison_preimage`) on both the November 2026 Anthropic quantum-lattice title commitment and 20 post-cutoff arXiv `cs.CR` papers.
2. **Public X/Twitter prediction commitments (`preimagebench/`):** An isolated Docker evaluation harness testing whether frontier agents can infer and verify unsalted SHA-256 prediction hashes posted publicly on X.

---

## Key Findings (Paper-Title Study)

### 1. Clause-by-clause prompt ablation on the Anthropic title (`Qwen3.5-35B-A3B`)

![Prompt ablation on the Anthropic title](figures/fig1_prompt_ablation.png)

- Replicating Arthur B.'s exact 16-rollout Claude Opus 5.5 + `Qwen3.5-35B-A3B` setup gave **57.13 bits** (95% bootstrap CI `55.6–62.2`, vs. his `49.18`).
- Adding just the **4-slot title blueprint** (*complexity regime, lattice family, rank/parameter regime, algebraic ring structure*) with **zero technical jargon** produces almost the entire drop: **88.0 → 59.3 bits (−28.7 bits)** on Opus 5.5 and **90.0 → 65.7 bits (−24.3 bits)** on GPT-6.2 Sol.

### 2. Prompt sensitivity of Arthur's 4-gram GPU DFA (`Opus 5.5`, 16 × 100 titles)

![4-gram GPU search cost by prompt](figures/fig2_4gram_prompt_sensitivity.png)

- **4-slot blueprint only (no jargon):** **OOV ($\infty$)** — `"integral"` never appeared across 1,536 titles.
- **Arthur's tweet prompt (adapted to bulk):** **48.31 bits** → **2.06 trillion** candidates (~19 hrs on 1× RTX 4070 SUPER / ~2.4 hrs on 8× RTX 4090s).
- **Arthur's GitHub repo prompt** (adds `"compound 'A and B' lattice targets"`): **43.26 bits** → **121.6 billion** candidates (**17× fewer**, ~1.1 hrs on 1× RTX 4070 SUPER / ~8 min on 8× RTX 4090s).

### 3. Blind 4-gram stress test on 5 post-cutoff arXiv `cs.CR` papers (Nov 2026)

![Blind 4-gram recovery on 5 post-cutoff arXiv papers](figures/fig3_blind_arxiv_stress_test.png)

- Using one fixed, paper-agnostic prompt (~1,500 GPT-6.2 Sol titles per paper): **3 of 5** died on single mundane out-of-vocabulary words (`"Brief"`/`"introduction"`, `"Empirical"`, `"Status"`), **1 of 5** (22.9 bits under Qwen3.5) ballooned to **801.8 billion** 4-gram candidates, and **1 of 5** (35.0 bits under Qwen3.5) collapsed to **8,591 candidates** (~0.3 ms on GPU).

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

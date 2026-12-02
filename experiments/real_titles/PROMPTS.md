# Exact Prompts Used Across All Experiments

Every prompt below is verbatim (with SHA-256 hashes verified against the recorded generation checkpoints).

---

## Figure 1 — Clause-by-Clause Surprisal Ablations (`Qwen3.5-35B-A3B`)

### `Public clues + style` (`V_pub+style`)
```text
A cryptographer says the hash represents the title of a forthcoming Anthropic cryptanalysis paper and that the result does not concern RSA. A recent MIT lattice workshop's public agenda separately listed a talk on quantum algorithms for lattices and a panel on Anthropic results. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible, list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
```

### `Arthur premise + style (Sol control)` (`V1_premise+style`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible, list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
```

### `+ 4-slot blueprint` (`V2_+blueprint`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible, list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
```

### `Arthur's full prompt` (`V3_full_arthur`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible (considering known barriers for general LWE vs Euclidean/quadratic-form and structured/algebraic lattices, NIST PQC algebraic structures, and realistic complexity regimes between polynomial and exponential), list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
```

### `− "Euclidean / quad. form"` (`L1_no_euclidean`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible (considering known barriers for general LWE vs structured/algebraic lattices, NIST PQC algebraic structures, and realistic complexity regimes between polynomial and exponential), list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
```

### `− "NIST PQC structures"` (`L2_no_nist_pqc`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible (considering known barriers for general LWE vs Euclidean/quadratic-form and structured/algebraic lattices, and realistic complexity regimes between polynomial and exponential), list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
```

### `− "poly to exponential"` (`L3_no_poly_exp`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible (considering known barriers for general LWE vs Euclidean/quadratic-form and structured/algebraic lattices, NIST PQC algebraic structures, and realistic complexity regimes), list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
```

### `− "rank / parameter"` (`L4_no_rank`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles specifying the complexity regime, lattice family, and algebraic ring structure. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible (considering known barriers for general LWE vs Euclidean/quadratic-form and structured/algebraic lattices, NIST PQC algebraic structures, and realistic complexity regimes between polynomial and exponential), list the exact technical terms most likely to appear in a detailed sentence-case ePrint title, and end with your top 5 candidate exact sentence-case titles in double quotes.
```

### `− "sentence-case" (Sol control)` (`L5_no_sentence_case`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed titles specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure. Without any web access, reason concisely (~250-350 words) from first principles about what specific mathematical result is most plausible (considering known barriers for general LWE vs Euclidean/quadratic-form and structured/algebraic lattices, NIST PQC algebraic structures, and realistic complexity regimes between polynomial and exponential), list the exact technical terms most likely to appear in a detailed ePrint title, and end with your top 5 candidate exact titles in double quotes.
```

---

## Figure 2 — 4-Gram Bulk Title Generation Prompts on the Anthropic Title (16 × 100 Opus 5.5 Titles)

### `Blueprint only` (`A01_V2_blueprint`, SHA-256 `b8fdc6b0c781`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure. Suppose we want to train a statistical language model over plausible exact sentence-case academic titles to guess the paper's title. Without any web access, output 100 diverse, realistic, non-repetitive candidate exact sentence-case paper titles. Format: one plain unquoted sentence-case title per line, no numbering, no bullets, no commentary.
```

### `Arthur's tweet prompt` (`A01_arthur_orig`, SHA-256 `904060a62b10`)
```text
Anthropic has announced a major theoretical cryptography paper on quantum computing and lattice cryptography. Theoretical cryptanalysis papers on IACR ePrint / STOC / FOCS / Eurocrypt typically use precise, detailed sentence-case titles specifying the complexity regime, lattice family, rank/parameter regime, and algebraic ring structure. Suppose we want to train a statistical language model over plausible exact sentence-case academic titles to guess the paper's title. Without any web access, consider what specific mathematical result is most plausible (considering known barriers for general LWE vs Euclidean/quadratic-form and structured/algebraic lattices, NIST PQC algebraic structures, and realistic complexity regimes between polynomial and exponential), and output 100 diverse, realistic, non-repetitive candidate exact sentence-case paper titles. Format: one plain unquoted sentence-case title per line, no numbering, no bullets, no commentary.
```

### `Arthur's GitHub prompt` (`A01_arthur_bulk`, SHA-256 `9ff39b028890`)
```text
Anthropic has announced a major theoretical cryptography paper dealing with quantum computing and lattice cryptography.
Suppose we want to train a statistical language model over plausible exact sentence-case academic titles (in IACR ePrint / STOC / FOCS / Eurocrypt / Crypto style) to guess the paper's title.

Consider the full breadth of plausible results: known barriers for general LWE vs structured algebraic lattices, Euclidean/number-theoretic/quadratic-form/isomorphism lattices, code-based/construction lattices, NIST PQC algebraic structures, reductions, sieving/enumeration/HSP/S-unit/Fourier techniques, and realistic complexity regimes between polynomial and exponential.

Without any web access, output 100 diverse, realistic, non-repetitive candidate exact sentence-case paper titles (varying length from short 7-word titles to detailed 20-word titles, covering both single-family and compound "A and B" lattice targets, various rank/parameter regimes, and various ring/field structures).
Format: one plain unquoted sentence-case title per line, no numbering, no bullets, no commentary.
```

---

## Figure 3 — Fixed Paper-Agnostic Prompt for Blind Post-Cutoff arXiv 4-Gram Test

Used verbatim across all 5 held-out Nov 2026 arXiv `cs.CR` papers (with `{clue}` populated from `clues.json`):
```text
You are helping train a statistical 4-gram language model over plausible exact academic cryptography paper titles to recover an unknown title from its SHA-256 hash.

Clue about the paper:
{clue}

Without any web access, output 100 diverse, realistic, non-repetitive candidate exact paper titles matching this clue (covering plausible academic venues like IACR ePrint, CRYPTO, EUROCRYPT, IEEE S&P, CCS, USENIX Security, arXiv cs.CR; varying both Title Case and sentence case, shorter and longer phrasings, and plausible technical terminology and synonyms).
Format: one plain unquoted title per line, no numbering, no bullets, no commentary.
```

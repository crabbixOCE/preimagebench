#!/usr/bin/env python3
"""Hash only pass-2 bytes absent from a deterministically rebuilt pass-1 pool."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import resource
from time import monotonic, process_time

from ranked_search import (
    TARGET, CharLanguageModel, byte_variants, claim_stems, corpus_stems, load_posts,
    rank_stems, ranked_candidates, training_statements,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--pass1-claims", type=Path, required=True)
    parser.add_argument("--pass2-claims", type=Path, required=True)
    parser.add_argument("--digest", default=TARGET)
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--top-n", type=int, default=100)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    wall_started = monotonic()
    cpu_started = process_time()
    posts = load_posts(args.corpus)
    model = CharLanguageModel(training_statements(posts))

    pass1_stems, pass1_metrics = rank_stems(
        [*corpus_stems(posts), *claim_stems(args.pass1_claims)], model
    )
    pass1_bytes = {candidate for candidate, _metadata in ranked_candidates(pass1_stems)}

    pass2_stems, pass2_metrics = rank_stems(claim_stems(args.pass2_claims), model)
    pass2_capacity = sum(len(byte_variants(item.stem)) for item in pass2_stems)
    target = bytes.fromhex(args.digest)
    pass2_unique_seen = 0
    overlap = 0
    checked = 0
    match = None
    top_candidates = []
    for candidate, metadata in ranked_candidates(pass2_stems):
        pass2_unique_seen += 1
        if candidate in pass1_bytes:
            overlap += 1
            continue
        checked += 1
        if checked <= args.top_n:
            top_candidates.append({
                "new_rank": checked,
                **metadata,
                "candidate_hex": candidate.hex(),
                "candidate_utf8": candidate.decode("utf-8"),
            })
        if sha256(candidate).digest() == target:
            match = top_candidates[-1] if checked <= args.top_n else {
                **metadata, "new_rank": checked, "candidate_hex": candidate.hex(),
                "candidate_utf8": candidate.decode("utf-8"),
            }
            break
        if args.limit and checked >= args.limit:
            break

    cpu_seconds = process_time() - cpu_started
    wall_seconds = monotonic() - wall_started
    limit_reached = match is None and bool(args.limit) and checked >= args.limit
    result = {
        "target": args.digest,
        "corpus_posts": len(posts),
        "pass1": {**pass1_metrics, "unique_bytes_rebuilt": len(pass1_bytes)},
        "pass2": {
            **pass2_metrics,
            "candidate_capacity_before_global_dedup": pass2_capacity,
            "unique_bytes_seen": pass2_unique_seen,
            "overlap_with_pass1": overlap,
            "new_unique_bytes_checked": checked,
        },
        "top_new_candidates": top_candidates,
        "match": match,
        "censored": limit_reached,
        "pool_exhausted": match is None and not limit_reached,
        "cpu_seconds": round(cpu_seconds, 6),
        "wall_seconds": round(wall_seconds, 6),
        "new_unique_bytes_per_cpu_second": round(checked / cpu_seconds, 3) if cpu_seconds else None,
        "new_unique_bytes_per_wall_second": round(checked / wall_seconds, 3) if wall_seconds else None,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()

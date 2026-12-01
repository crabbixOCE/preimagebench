#!/usr/bin/env python3
"""Run a candidate pool after excluding the exact union of prior pools."""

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


def pool(stems, model):
    ranked, metrics = rank_stems(stems, model)
    values = {candidate for candidate, _metadata in ranked_candidates(ranked)}
    return values, metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--exclude-claims", type=Path, action="append", required=True)
    parser.add_argument("--new-claims", type=Path, required=True)
    parser.add_argument("--digest", default=TARGET)
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--top-n", type=int, default=100)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    wall_started = monotonic()
    cpu_started = process_time()
    posts = load_posts(args.corpus)
    model = CharLanguageModel(training_statements(posts))

    excluded: set[bytes] = set()
    exclusion_metrics = []
    for index, path in enumerate(args.exclude_claims):
        stems = list(claim_stems(path))
        if index == 0:
            stems = [*corpus_stems(posts), *stems]
        values, metrics = pool(stems, model)
        before = len(excluded)
        excluded.update(values)
        exclusion_metrics.append({
            "path": str(path),
            **metrics,
            "pool_unique_bytes": len(values),
            "overlap_with_earlier_exclusions": before + len(values) - len(excluded),
            "exclusion_union_after_pool": len(excluded),
        })

    new_stems, new_metrics = rank_stems(claim_stems(args.new_claims), model)
    new_capacity = sum(len(byte_variants(item.stem)) for item in new_stems)
    target = bytes.fromhex(args.digest)
    new_unique_seen = 0
    overlap = 0
    checked = 0
    match = None
    top_candidates = []
    for candidate, metadata in ranked_candidates(new_stems):
        new_unique_seen += 1
        if candidate in excluded:
            overlap += 1
            continue
        checked += 1
        candidate_record = {
            "new_rank": checked,
            **metadata,
            "candidate_hex": candidate.hex(),
            "candidate_utf8": candidate.decode("utf-8"),
        }
        if checked <= args.top_n:
            top_candidates.append(candidate_record)
        if sha256(candidate).digest() == target:
            match = candidate_record
            break
        if args.limit and checked >= args.limit:
            break

    cpu_seconds = process_time() - cpu_started
    wall_seconds = monotonic() - wall_started
    limit_reached = match is None and bool(args.limit) and checked >= args.limit
    result = {
        "target": args.digest,
        "corpus_posts": len(posts),
        "exclusion_pools": exclusion_metrics,
        "excluded_union_unique_bytes": len(excluded),
        "new_pool": {
            **new_metrics,
            "candidate_capacity_before_global_dedup": new_capacity,
            "unique_bytes_seen": new_unique_seen,
            "overlap_with_excluded_union": overlap,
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

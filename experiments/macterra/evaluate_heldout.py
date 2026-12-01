#!/usr/bin/env python3
"""Leakage-controlled diagnostic on exact bytes of held-out author statements."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import resource
from time import monotonic, process_time

from ranked_search import (
    COMMITMENT_CUTOFF,
    CharLanguageModel,
    byte_variants,
    clean_text,
    corpus_stems,
    load_posts,
    rank_stems,
    ranked_candidates,
    statements,
    training_statements,
)


THRESHOLDS = (100, 1_000, 10_000, 100_000)


def target_bytes(post: dict) -> bytes:
    choices = statements(post["text"])
    if not choices:
        raise ValueError(f"No statement for {post['id']}")
    return choices[0].encode("utf-8")


def evaluate_case(all_posts: list[dict], corpus_path: Path, post_id: str, split: str,
                  regime: str, related: list[str], limit: int) -> dict:
    started = monotonic()
    cpu_started = process_time()
    by_id = {str(post["id"]): post for post in all_posts}
    target_post = by_id[post_id]
    answer = target_bytes(target_post)
    selected_ids = set(related) | {post_id}
    selected_conversations = {
        str(by_id[item].get("conversation_id", "")) for item in selected_ids if item in by_id
    }
    cutoff = COMMITMENT_CUTOFF if regime == "commitment-date" else target_post["posted_at"]
    posts = load_posts(
        corpus_path,
        cutoff=cutoff,
        exclude_ids=selected_ids,
        exclude_conversations=selected_conversations,
    )
    model = CharLanguageModel(training_statements(posts))
    ranked, stem_metrics = rank_stems(corpus_stems(posts), model)

    rank = None
    checked = 0
    duplicate_bytes = sum(len(byte_variants(item.stem)) for item in ranked)
    for candidate, _metadata in ranked_candidates(ranked):
        checked += 1
        if candidate == answer:
            rank = checked
            break
        if checked >= limit:
            break

    answer_text = answer.decode("utf-8")
    answer_style_cost = model.cost(answer_text)
    style_rank = 1 + sum(item.style_cost < answer_style_cost for item in ranked)
    return {
        "id": post_id,
        "split": split,
        "regime": regime,
        "date": target_post["posted_at"],
        "target_sha256": sha256(answer).hexdigest(),
        "target_bytes": len(answer),
        "training_posts": len(posts),
        **stem_metrics,
        "candidate_capacity_before_global_dedup": duplicate_bytes,
        "strict_unique_byte_rank": rank,
        "strict_unique_bytes_checked": checked,
        "conditional_style_rank": style_rank,
        "conditional_style_pool": len(ranked) + 1,
        "cpu_seconds": round(process_time() - cpu_started, 6),
        "wall_seconds": round(monotonic() - started, 6),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }


def aggregate(cases: list[dict]) -> dict:
    summary = {"cases": len(cases)}
    for threshold in THRESHOLDS:
        hits = [case for case in cases if case["strict_unique_byte_rank"] is not None
                and case["strict_unique_byte_rank"] <= threshold]
        summary[f"recall_at_{threshold}"] = len(hits) / len(cases) if cases else 0.0
        summary[f"mrr_at_{threshold}"] = (
            sum(1.0 / case["strict_unique_byte_rank"] for case in hits) / len(cases) if cases else 0.0
        )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--split", choices=("development", "final", "all"), default="development")
    parser.add_argument("--regime", choices=("commitment-date", "causal"), default="commitment-date")
    parser.add_argument("--limit", type=int, default=100_000)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    all_posts = json.loads(args.corpus.read_text(encoding="utf-8"))
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    splits = ("development", "final") if args.split == "all" else (args.split,)
    cases = []
    for split in splits:
        for post_id in manifest[split]:
            cases.append(evaluate_case(
                all_posts,
                args.corpus,
                post_id,
                split,
                args.regime,
                manifest.get("related_exclusions", {}).get(post_id, []),
                args.limit,
            ))
    result = {
        "note": "Diagnostic only: the corpus and final statements have already been inspected.",
        "split": args.split,
        "regime": args.regime,
        "limit": args.limit,
        "metrics": aggregate(cases),
        "cases": cases,
    }
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()

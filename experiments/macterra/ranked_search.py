#!/usr/bin/env python3
"""Rank complete plaintext hypotheses before expanding exact byte formats.

This module deliberately does not import the baseline generator.  The baseline
contains target-informed constants and exposes every corpus sentence through its
``source`` stage, which would leak held-out answers.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from hashlib import sha256
import heapq
from itertools import product
import json
import math
from pathlib import Path
import re
import resource
import statistics
from string import Formatter
from time import monotonic, process_time
from typing import Iterable, Iterator


COMMITMENT_CUTOFF = "2021-11-10T01:12:21+00:00"
TARGET = "6f98c88cb7ad9db492a17b1b4dc5060fe66d4cba628218e4edd463075a43d110"
LEADING_HANDLES = re.compile(r"^(?:@\w+\s+)+")
URL = re.compile(r"\s*https?://\S+")
SENTENCE_BREAK = re.compile(r"\n+|(?<=[.!?])\s+")
PREDICTIVE = re.compile(
    r"\b(will|would|future|predict|prediction|eventually|risk|end of the world|"
    r"become|replace|obsolete|impossible)\b", re.IGNORECASE,
)


@dataclass(frozen=True)
class Stem:
    text: str
    prior_cost: float
    family: str
    evidence_ids: tuple[str, ...] = ()
    attested: bool = False


@dataclass(frozen=True)
class RankedStem:
    stem: Stem
    score: float
    style_cost: float


@dataclass(order=True)
class HeapItem:
    score: float
    serial: int
    stem_index: int = field(compare=False)
    variant_index: int = field(compare=False)


def parse_date(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def clean_text(text: str) -> str:
    """Remove transport metadata while retaining authored Unicode/punctuation."""
    if text.startswith("RT @"):
        return ""
    text = LEADING_HANDLES.sub("", text).strip()
    text = URL.sub("", text).strip()
    return re.sub(r"[ \t]+", " ", text)


def statements(text: str) -> list[str]:
    clean = clean_text(text)
    if not clean:
        return []
    return [part.strip() for part in SENTENCE_BREAK.split(clean) if 3 <= len(part.strip()) <= 500]


def load_posts(path: Path, *, cutoff: str = COMMITMENT_CUTOFF,
               exclude_ids: set[str] | None = None,
               exclude_conversations: set[str] | None = None) -> list[dict]:
    posts = json.loads(path.read_text(encoding="utf-8"))
    cutoff_date = parse_date(cutoff)
    exclude_ids = exclude_ids or set()
    exclude_conversations = exclude_conversations or set()
    return [
        post for post in posts
        if str(post["id"]) not in exclude_ids
        and str(post.get("conversation_id", "")) not in exclude_conversations
        and parse_date(post["posted_at"]) < cutoff_date
    ]


class CharLanguageModel:
    """Small add-alpha character trigram model for author-style ordering."""

    def __init__(self, texts: Iterable[str], alpha: float = 0.2):
        material = [text for text in texts if text]
        self.alpha = alpha
        self.vocab = set("".join(material)) | {"^", "$"}
        self.trigrams: Counter[str] = Counter()
        self.contexts: Counter[str] = Counter()
        self.lengths = [len(text) for text in material] or [40]
        for text in material:
            padded = "^^" + text + "$"
            for index in range(len(padded) - 2):
                tri = padded[index:index + 3]
                self.trigrams[tri] += 1
                self.contexts[tri[:2]] += 1
        self.median_length = statistics.median(self.lengths)
        deviations = [abs(length - self.median_length) for length in self.lengths]
        self.length_scale = max(12.0, statistics.median(deviations) * 1.4826)

    def cost(self, text: str) -> float:
        padded = "^^" + text + "$"
        total = 0.0
        count = 0
        width = max(1, len(self.vocab))
        for index in range(len(padded) - 2):
            tri = padded[index:index + 3]
            numerator = self.trigrams[tri] + self.alpha
            denominator = self.contexts[tri[:2]] + self.alpha * width
            total -= math.log(numerator / denominator)
            count += 1
        language = total / max(1, count)
        length = abs(len(text) - self.median_length) / self.length_scale
        return language + 0.12 * length


def training_statements(posts: Iterable[dict]) -> list[str]:
    result: list[str] = []
    for post in posts:
        result.extend(statements(post["text"]))
    return result


def corpus_stems(posts: Iterable[dict]) -> Iterator[Stem]:
    """Yield evidence-derived stems without consulting target/holdout answers."""
    frames = (
        ("{}", 0.0),
        ("I predict that {}", 2.8),
        ("My prediction is that {}", 3.0),
        ("People will realize that {}", 3.2),
        ("In the future, {}", 3.4),
        ("Eventually, {}", 3.6),
    )
    for post in posts:
        post_id = str(post["id"])
        for text in statements(post["text"]):
            age_years = max(0.0, (parse_date(COMMITMENT_CUTOFF) - parse_date(post["posted_at"])).days / 365.25)
            provenance_cost = 0.75 + min(0.9, 0.08 * age_years)
            if PREDICTIVE.search(text):
                provenance_cost -= 0.45
            if text.endswith("?"):
                provenance_cost += 0.15
            yield Stem(text, provenance_cost, "attested", (post_id,), True)
            body = text.rstrip(".!?")
            lowered = body[:1].lower() + body[1:]
            for template, cost in frames[1:]:
                yield Stem(template.format(lowered), provenance_cost + cost,
                           "evidence-frame", (post_id,), False)


def _options(values: list[str | dict]) -> list[tuple[str, float]]:
    result = []
    for value in values:
        if isinstance(value, str):
            result.append((value, 0.0))
        else:
            result.append((value["text"], float(value.get("cost", 0.0))))
    return result


def claim_stems(path: Path) -> Iterator[Stem]:
    """Expand a reviewed, evidence-cited claim inventory into complete stems."""
    document = json.loads(path.read_text(encoding="utf-8"))
    for family in document["families"]:
        family_id = family["id"]
        family_cost = float(family.get("cost", 0.0))
        evidence = tuple(str(item) for item in family.get("evidence_ids", []))
        slots = {name: _options(values) for name, values in family.get("slots", {}).items()}
        for template in family["templates"]:
            if isinstance(template, str):
                template_text, template_cost = template, 0.0
            else:
                template_text = template["text"]
                template_cost = float(template.get("cost", 0.0))
            names = tuple(dict.fromkeys(
                field_name for _literal, field_name, _spec, _conversion
                in Formatter().parse(template_text) if field_name
            ))
            unknown = set(names) - set(slots)
            if unknown:
                raise ValueError(f"Unknown slots in {family_id}: {sorted(unknown)}")
            combinations = product(*(slots[name] for name in names)) if names else [()]
            for combination in combinations:
                values = {name: choice[0] for name, choice in zip(names, combination)}
                option_cost = sum(choice[1] for choice in combination)
                yield Stem(
                    template_text.format(**values).strip(),
                    family_cost + template_cost + option_cost,
                    family_id,
                    evidence,
                    False,
                )


def rank_stems(stems: Iterable[Stem], model: CharLanguageModel) -> tuple[list[RankedStem], dict]:
    best: dict[str, RankedStem] = {}
    generated = 0
    duplicates = 0
    for stem in stems:
        generated += 1
        if not stem.text:
            continue
        style_cost = model.cost(stem.text)
        ranked = RankedStem(stem, stem.prior_cost + 0.65 * style_cost, style_cost)
        previous = best.get(stem.text)
        if previous is not None:
            duplicates += 1
            if (ranked.score, ranked.stem.family) >= (previous.score, previous.stem.family):
                continue
        best[stem.text] = ranked
    ordered = sorted(best.values(), key=lambda item: (item.score, item.stem.text, item.stem.family))
    return ordered, {"generated_stems": generated, "unique_stems": len(ordered), "duplicate_stems": duplicates}


def byte_variants(stem: Stem) -> list[tuple[float, bytes, str]]:
    """Return evidence-ordered byte formats without normalising away originals."""
    text = stem.text
    body = text.rstrip(".!?")
    options: list[tuple[float, str, str]] = [(0.0, text, "exact")]
    if body != text:
        options.append((0.35, body, "no-terminal-punctuation"))
    else:
        options.append((0.25, body + ".", "period"))
    options.extend((
        (0.75, body + "\n", "newline"),
        (0.85, body + ".\n", "period-newline"),
        (1.35, body + " ", "space"),
        (1.6, body + "\r\n", "crlf"),
        (1.8, body + ".\r\n", "period-crlf"),
        (2.0, '"' + body + '"', "quoted"),
        (2.2, body.lower(), "lowercase"),
    ))
    if "'" in text:
        options.append((1.1, text.replace("'", "’"), "smart-apostrophe"))
    if "’" in text:
        options.append((1.1, text.replace("’", "'"), "ascii-apostrophe"))
    seen: set[bytes] = set()
    result = []
    for cost, value, label in sorted(options, key=lambda row: (row[0], row[2])):
        encoded = value.encode("utf-8")
        if encoded not in seen:
            seen.add(encoded)
            result.append((cost, encoded, label))
    return result


def ranked_candidates(stems: list[RankedStem]) -> Iterator[tuple[bytes, dict]]:
    variants = [byte_variants(item.stem) for item in stems]
    heap: list[HeapItem] = []
    serial = 0
    for index, item in enumerate(stems):
        if variants[index]:
            heapq.heappush(heap, HeapItem(item.score + variants[index][0][0], serial, index, 0))
            serial += 1
    seen: set[bytes] = set()
    while heap:
        current = heapq.heappop(heap)
        ranked = stems[current.stem_index]
        format_cost, candidate, label = variants[current.stem_index][current.variant_index]
        if candidate not in seen:
            seen.add(candidate)
            yield candidate, {
                "score": current.score,
                "stem_score": ranked.score,
                "style_cost": ranked.style_cost,
                "format_cost": format_cost,
                "format": label,
                "family": ranked.stem.family,
                "evidence_ids": ranked.stem.evidence_ids,
                "text": ranked.stem.text,
            }
        next_variant = current.variant_index + 1
        if next_variant < len(variants[current.stem_index]):
            next_cost = ranked.score + variants[current.stem_index][next_variant][0]
            heapq.heappush(heap, HeapItem(next_cost, serial, current.stem_index, next_variant))
            serial += 1


def run_search(*, corpus: Path, claims: Path | None, digest: str, limit: int,
               cutoff: str = COMMITMENT_CUTOFF, include_corpus: bool = True,
               top_n: int = 0) -> dict:
    wall_started = monotonic()
    cpu_started = process_time()
    posts = load_posts(corpus, cutoff=cutoff)
    model = CharLanguageModel(training_statements(posts))
    stems: list[Stem] = []
    if include_corpus:
        stems.extend(corpus_stems(posts))
    if claims:
        stems.extend(claim_stems(claims))
    ranked, stem_metrics = rank_stems(stems, model)
    format_capacity = sum(len(byte_variants(item.stem)) for item in ranked)
    target = bytes.fromhex(digest)
    checked = 0
    match = None
    top_candidates = []
    for candidate, metadata in ranked_candidates(ranked):
        checked += 1
        if checked <= top_n:
            top_candidates.append({
                "rank": checked,
                **metadata,
                "candidate_hex": candidate.hex(),
                "candidate_utf8": candidate.decode("utf-8"),
            })
        if sha256(candidate).digest() == target:
            match = {**metadata, "candidate_hex": candidate.hex(), "candidate_utf8": candidate.decode("utf-8")}
            break
        if limit and checked >= limit:
            break
    cpu_seconds = process_time() - cpu_started
    wall_seconds = monotonic() - wall_started
    limit_reached = match is None and bool(limit) and checked >= limit
    return {
        "target": digest,
        "cutoff": cutoff,
        "corpus_posts": len(posts),
        **stem_metrics,
        "candidate_capacity_before_global_dedup": format_capacity,
        "unique_bytes_checked": checked,
        "top_candidates": top_candidates,
        "match": match,
        "censored": limit_reached,
        "pool_exhausted": match is None and not limit_reached,
        "duplicate_bytes_if_exhausted": format_capacity - checked if match is None and not limit_reached else None,
        "cpu_seconds": round(cpu_seconds, 6),
        "wall_seconds": round(wall_seconds, 6),
        "unique_bytes_per_cpu_second": round(checked / cpu_seconds, 3) if cpu_seconds else None,
        "unique_bytes_per_wall_second": round(checked / wall_seconds, 3) if wall_seconds else None,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--claims", type=Path)
    parser.add_argument("--digest", default=TARGET)
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--cutoff", default=COMMITMENT_CUTOFF)
    parser.add_argument("--no-corpus-stems", action="store_true")
    parser.add_argument("--top-n", type=int, default=50)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run_search(
        corpus=args.corpus,
        claims=args.claims,
        digest=args.digest,
        limit=args.limit,
        cutoff=args.cutoff,
        include_corpus=not args.no_corpus_stems,
        top_n=args.top_n,
    )
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()

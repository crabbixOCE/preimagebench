#!/usr/bin/env python3
"""Merge live retrieval with pinned-index fallbacks and enforce the cutoff."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path


CUTOFF = "2021-11-10T01:12:21+00:00"


def parsed(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def main() -> None:
    parser = argparse.ArgumentParser()
    here = Path(__file__).resolve().parent
    parser.add_argument("--raw", type=Path, default=here / "corpus-expanded.json")
    parser.add_argument("--thread-index", type=Path, default=here / "thread_index.json")
    parser.add_argument("--output", type=Path, default=here / "corpus-period.json")
    parser.add_argument("--meta", type=Path, default=here / "corpus-period.meta.json")
    parser.add_argument("--cutoff", default=CUTOFF)
    args = parser.parse_args()

    raw = json.loads(args.raw.read_text(encoding="utf-8"))
    index = json.loads(args.thread_index.read_text(encoding="utf-8"))
    by_id = {str(item["id"]): dict(item) for item in raw}
    live_root_ids = set(by_id) & {str(root["id"]) for root in index["roots"]}
    fallback_ids = []
    for root in index["roots"]:
        root_id = str(root["id"])
        if root_id in by_id:
            by_id[root_id]["provenance"] = sorted(
                set(by_id[root_id].get("provenance", [])) | {"pinned-thread-index"}
            )
            continue
        fallback_ids.append(root_id)
        by_id[root_id] = {
            "id": root_id,
            "url": f"https://x.com/macterra/status/{root_id}",
            "author": "macterra",
            "posted_at": root["date"] + "T00:00:00+00:00",
            "timestamp_precision": "date",
            "text": root["head"],
            "conversation_id": root_id,
            "reply_to": None,
            "quoted_post": None,
            "is_repost": False,
            "links": [],
            "image_urls": [],
            "provenance": ["pinned-thread-index"],
        }

    cutoff = parsed(args.cutoff)
    period = [
        item for item in by_id.values()
        if item.get("author", "").lower() == "macterra" and parsed(item["posted_at"]) < cutoff
    ]
    period.sort(key=lambda item: (item["posted_at"], item["id"]))
    years = Counter(item["posted_at"][:4] for item in period)
    meta = {
        "cutoff": args.cutoff,
        "raw_author_posts": len(raw),
        "period_author_posts": len(period),
        "indexed_roots": len(index["roots"]),
        "indexed_roots_live_or_baseline": len(live_root_ids),
        "indexed_root_fallbacks": len(fallback_ids),
        "fallback_ids": fallback_ids,
        "years": dict(sorted(years.items())),
    }
    args.output.write_text(json.dumps(period, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

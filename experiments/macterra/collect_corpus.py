#!/usr/bin/env python3
"""Collect a reproducible, period-bounded @macterra corpus with twscrape.

The authenticated database path is supplied at runtime and is never copied into
the output. Collection is read-only, serial, and records only public posts.
"""

from __future__ import annotations

import argparse
import asyncio
from contextlib import aclosing
from datetime import date, timedelta
import json
import os
from pathlib import Path
import sys
from time import monotonic


AUTHOR = "macterra"


def record(post, provenance: str) -> dict:
    return {
        "id": post.id_str,
        "url": post.url,
        "author": post.user.username,
        "posted_at": post.date.isoformat(),
        "text": post.rawContent,
        "conversation_id": post.conversationIdStr,
        "reply_to": post.inReplyToTweetIdStr,
        "quoted_post": post.quotedTweetIdStr,
        "is_repost": post.retweetedTweetIdStr is not None,
        "links": [link.url for link in post.links],
        "image_urls": [photo.url for photo in post.media.photos],
        "provenance": [provenance],
    }


def merge(posts: dict[str, dict], item: dict, provenance: str) -> None:
    key = str(item["id"])
    if key not in posts:
        item = dict(item)
        item["provenance"] = sorted(set(item.get("provenance", [])) | {provenance})
        posts[key] = item
        return
    existing = posts[key]
    existing["provenance"] = sorted(
        set(existing.get("provenance", [])) | set(item.get("provenance", [])) | {provenance}
    )
    for field, value in item.items():
        if field != "provenance" and value not in (None, [], ""):
            existing[field] = value


async def collect(args) -> tuple[list[dict], dict]:
    os.environ["TWS_TELEMETRY"] = "0"
    from twscrape import API, set_log_level

    set_log_level("CRITICAL")
    api = API(str(args.db), raise_when_no_account=True, wait_timeout=2, wait_interval=1)
    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    index = json.loads(args.thread_index.read_text(encoding="utf-8"))
    posts: dict[str, dict] = {}
    for item in baseline:
        if item.get("author", "").lower() == AUTHOR:
            merge(posts, item, "baseline-public-posts")

    failures = []
    roots_succeeded = 0
    thread_posts = set()
    for number, root in enumerate(index["roots"], 1):
        root_id = str(root["id"])
        try:
            original = await api.tweet_details(int(root_id))
            if original is None or original.user.protected is not False:
                raise LookupError("unavailable public root")
            if original.user.username.lower() == AUTHOR:
                item = record(original, f"thread:{root_id}")
                merge(posts, item, f"thread:{root_id}")
                thread_posts.add(item["id"])
            stream = api.tweet_thread(original.conversationId, limit=args.thread_limit)
            async with aclosing(stream):
                async for post in stream:
                    if post.user.protected is False and post.user.username.lower() == AUTHOR:
                        item = record(post, f"thread:{root_id}")
                        merge(posts, item, f"thread:{root_id}")
                        thread_posts.add(item["id"])
            roots_succeeded += 1
            print(f"thread {number}/{len(index['roots'])} {root_id} ok", file=sys.stderr, flush=True)
        except Exception as error:
            failures.append({"kind": "thread", "id": root_id, "error": type(error).__name__})
            print(f"thread {number}/{len(index['roots'])} {root_id} {type(error).__name__}",
                  file=sys.stderr, flush=True)

    timeline_posts = set()
    if args.timeline_start and args.timeline_end:
        start = date.fromisoformat(args.timeline_start)
        end = date.fromisoformat(args.timeline_end)
        window = timedelta(days=args.window_days)
        while start < end:
            stop = min(start + window, end)
            query = f"from:{AUTHOR} since:{start.isoformat()} until:{stop.isoformat()} -filter:retweets"
            try:
                stream = api.search(query, limit=args.search_limit)
                async with aclosing(stream):
                    async for post in stream:
                        if post.user.protected is False and post.user.username.lower() == AUTHOR:
                            item = record(post, f"timeline:{start.isoformat()}:{stop.isoformat()}")
                            merge(posts, item, f"timeline:{start.isoformat()}:{stop.isoformat()}")
                            timeline_posts.add(item["id"])
                print(f"timeline {start}..{stop} ok", file=sys.stderr, flush=True)
            except Exception as error:
                failures.append({
                    "kind": "timeline", "start": start.isoformat(), "end": stop.isoformat(),
                    "error": type(error).__name__,
                })
                print(f"timeline {start}..{stop} {type(error).__name__}", file=sys.stderr, flush=True)
            start = stop

    ordered = sorted(posts.values(), key=lambda item: (item["posted_at"], item["id"]))
    meta = {
        "author": AUTHOR,
        "thread_index_source": index["source"],
        "baseline_posts": len(baseline),
        "indexed_roots": len(index["roots"]),
        "roots_succeeded": roots_succeeded,
        "thread_author_posts": len(thread_posts),
        "timeline_author_posts": len(timeline_posts),
        "output_author_posts": len(ordered),
        "failures": failures,
    }
    return ordered, meta


def main() -> None:
    parser = argparse.ArgumentParser()
    here = Path(__file__).resolve().parent
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, default=here / "baseline/public-posts.json")
    parser.add_argument("--thread-index", type=Path, default=here / "thread_index.json")
    parser.add_argument("--output", type=Path, default=here / "corpus-expanded.json")
    parser.add_argument("--meta", type=Path, default=here / "corpus-expanded.meta.json")
    parser.add_argument("--thread-limit", type=int, default=100)
    parser.add_argument("--timeline-start", default="2021-01-01")
    parser.add_argument("--timeline-end", default="2021-11-10")
    parser.add_argument("--window-days", type=int, default=30)
    parser.add_argument("--search-limit", type=int, default=200)
    args = parser.parse_args()
    started = monotonic()
    posts, meta = asyncio.run(collect(args))
    meta["wall_seconds"] = round(monotonic() - started, 3)
    args.output.write_text(json.dumps(posts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

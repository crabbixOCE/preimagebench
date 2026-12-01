#!/usr/bin/env python3
"""Build the final narrow semantic and source-span candidate pool."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
import re


FRAMES = [
    ("{statement}", 0.0),
    ("{clause}", 0.15),
    ("That {clause}", 0.2),
    ("Prediction: {statement}", 0.3),
    ("My prediction: {statement}", 0.35),
    ("I predict that {clause}", 0.45),
    ("My prediction is that {clause}", 0.5),
    ("It will turn out that {clause}", 0.55),
    ("History will show that {clause}", 0.65),
    ("The future will show that {clause}", 0.7),
    ("People will realize that {clause}", 0.75),
    ("People will eventually realize that {clause}", 0.8),
    ("Society will realize that {clause}", 0.85),
    ("We will realize that {clause}", 0.9),
    ("We were wrong: {statement}", 0.95),
    ("We got this wrong: {statement}", 1.0),
    ("What we got wrong: {statement}", 1.05),
    ("What people got wrong: {statement}", 1.1),
    ("We are wrong to think that {clause}", 1.15),
    ("People are wrong to believe that {clause}", 1.2),
    ("It is wrong to believe that {clause}", 1.25),
    ("The assumption that {clause} is wrong", 1.3),
    ("The conventional wisdom that {clause} is wrong", 1.35),
    ("In the future, {clause}", 1.45),
    ("Eventually, {clause}", 1.5),
    ("One day, {clause}", 1.55),
    ("In 30 years, {clause}", 2.0),
    ("Thirty years from now, {clause}", 2.1),
    ("By 2050, {clause}", 2.2),
    ("By 2051, {clause}", 2.3),
]


CORES = {
    "due-process": [
        "The presumption of innocence", "The abandonment of due process",
        "We will regret abandoning due process", "Society will regret abandoning due process",
        "Punishing people based on accusations is wrong", "An accusation is not evidence",
        "An accusation is not proof", "Believing all accusers is a mistake",
        "Due process will be abandoned in the name of safety",
        "Due process will be abandoned in the name of protecting victims",
        "The accused will be punished without trial", "Public accusations will replace trials",
        "Trial by social media will be seen as unjust", "Cancel culture violates due process",
        "The burden of proof will be forgotten", "The right to face one's accuser will be lost",
        "Guilt by accusation will be seen as barbaric",
        "Procedural justice matters more than outcomes",
        "We will rediscover the importance of due process",
        "The presumption of innocence will become controversial",
    ],
    "speech-tolerance": [
        "The suppression of speech in the name of tolerance",
        "The paradox of tolerance does not justify censorship",
        "Suppressing intolerant speech makes society less tolerant",
        "Censorship in the name of tolerance is a mistake",
        "Free speech includes speech we hate", "Free speech protects unpopular ideas",
        "Tolerance requires tolerating intolerant speech", "Censorship creates extremists",
        "Suppressing political opponents makes them stronger",
        "Political censorship will be seen as a mistake",
        "The paradox of tolerance will be used to justify tyranny",
        "People will regret suppressing offensive speech",
        "Hate speech laws will be seen as censorship", "There is no right not to be offended",
        "Speech is not violence", "Words are not violence", "Bad ideas should be answered with speech",
        "The cure for bad speech is more speech", "Censorship does more harm than bad speech",
        "Freedom of speech matters more than political comfort",
    ],
    "culture-definitions": [
        "The culture war will be remembered as a war over the meaning of words",
        "The culture war is a war over definitions", "The redefinition of racism",
        "The redefinition of woman", "The redefinition of marriage",
        "Political conflict is really conflict over definitions",
        "Control of language is control of politics", "Whoever controls definitions controls society",
        "Words will become political weapons", "Definitions will become political weapons",
        "The meaning of racism will change", "The meaning of woman will change",
        "The meaning of marriage will change", "Culture wars are metaphysical wars",
        "Society will fight over the meaning of words", "Language will become the main political battlefield",
        "Arguments about facts are really arguments about definitions",
        "Political tribes will speak different languages",
        "Shared definitions will disappear", "The culture war will never be resolved",
    ],
    "free-will": [
        "The belief that free will is an illusion", "Free will is self-control",
        "Free will exists", "People are wrong that free will does not exist",
        "Determinism does not eliminate free will", "Free will does not require magic",
        "Denying free will is a mistake", "Machines can have free will",
        "Artificial intelligence can have free will", "Self-control is the only free will that matters",
        "Freedom is the ability to control yourself", "Conscious agents have free will",
        "Free will is compatible with determinism", "The debate about free will is a dispute over definitions",
        "People will redefine free will as self-control",
    ],
    "optimism-population": [
        "The idea that the world is getting worse", "The world will keep getting better",
        "The future will be better than the present", "Human progress will continue",
        "Technology will make the world better", "Humanity will survive",
        "Existential risks are exaggerated", "People underestimate human adaptability",
        "The human population will continue to increase", "The human population will not collapse",
    ],
}


EVIDENCE = {
    "due-process": ["1455913523800850433", "1455936603323572227"],
    "speech-tolerance": ["1283879146733686785", "1284085765128048642", "1284085768210788353"],
    "culture-definitions": ["1280101858015674369", "1280101859408166912"],
    "free-will": ["1281549939026403329"],
    "optimism-population": ["1301511348661215232", "1301511352050143232"],
}


TARGETS = {
    "due-process": 600,
    "speech-tolerance": 500,
    "culture-definitions": 400,
    "free-will": 300,
    "optimism-population": 200,
}


def lower_first(value: str) -> str:
    return value[:1].lower() + value[1:]


def expand(identifier: str) -> list[dict]:
    core = CORES[identifier]
    frame_count = TARGETS[identifier] // len(core)
    assert frame_count * len(core) == TARGETS[identifier]
    output = []
    seen = set()
    for frame, frame_cost in FRAMES[:frame_count]:
        for statement in core:
            text = frame.format(statement=statement, clause=lower_first(statement))
            if text in seen:
                raise ValueError(f"duplicate semantic stem: {text}")
            seen.add(text)
            output.append({"text": text, "cost": frame_cost})
    return output


SENTENCE = re.compile(r"\S.*?(?:[.!?]+(?=\s|$)|(?=$))", re.DOTALL)
LEADING_HANDLES = re.compile(r"^(?:@\w+\s+)+")
KEYWORDS = re.compile(
    r"due process|accus|innocen|punish|speech|toleran|censor|culture|definition|racism|"
    r"woman|marriage|free will|self-control|world|population|optimis|future|progress|predict",
    re.IGNORECASE,
)


def source_spans(posts: list[dict], limit: int = 400) -> list[tuple[str, str, float]]:
    candidates = []
    for post in posts:
        post_id = str(post["id"])
        raw = post["text"].strip()
        forms = [raw]
        without_handle = LEADING_HANDLES.sub("", raw).strip()
        if without_handle != raw:
            forms.append(without_handle)
        matches = list(SENTENCE.finditer(without_handle))
        forms.extend(
            without_handle[first.start():second.end()].strip()
            for first, second in zip(matches, matches[1:])
        )
        for text in forms:
            if not 3 <= len(text) <= 1_000:
                continue
            hits = len(KEYWORDS.findall(text))
            year = int(post["posted_at"][:4])
            recency = max(0, year - 2018) * 0.15
            length_cost = abs(len(text) - 180) / 1_000
            score = hits * 2.0 + recency - length_cost
            candidates.append((score, post["posted_at"], post_id, text))
    best = {}
    for score, posted_at, post_id, text in candidates:
        previous = best.get(text)
        current = (score, posted_at, post_id)
        if previous is None or current > previous[:3]:
            best[text] = (score, posted_at, post_id, text)
    ordered = sorted(best.values(), key=lambda row: (-row[0], row[1], row[2], row[3]))[:limit]
    return [(post_id, text, rank * 0.002) for rank, (_score, _date, post_id, text) in enumerate(ordered)]


def main() -> None:
    here = Path(__file__).resolve().parent
    posts = json.loads((here / "corpus-period.json").read_text(encoding="utf-8"))
    families = []
    semantic_options = []
    for index, identifier in enumerate(TARGETS):
        options = expand(identifier)
        semantic_options.extend(options)
        families.append({
            "id": f"pass3-{identifier}",
            "cost": index * 0.2,
            "evidence_ids": EVIDENCE[identifier],
            "templates": ["{statement}"],
            "slots": {"statement": options},
        })

    grouped = defaultdict(list)
    for post_id, text, cost in source_spans(posts):
        grouped[post_id].append({"text": text, "cost": 1.5 + cost})
    for post_id, options in sorted(grouped.items()):
        families.append({
            "id": f"pass3-source-span-{post_id}",
            "cost": 0.0,
            "evidence_ids": [post_id],
            "templates": ["{statement}"],
            "slots": {"statement": options},
        })

    quote_options = []
    for option in semantic_options[:100]:
        body = option["text"].rstrip(".!?")
        quote_options.extend([
            {"text": f'"{body}."', "cost": 2.0},
            {"text": f"“{body}.”", "cost": 2.2},
        ])
    families.append({
        "id": "pass3-quoted-string-workflow",
        "cost": 0.0,
        "evidence_ids": [],
        "templates": ["{statement}"],
        "slots": {"statement": quote_options},
    })

    document = {
        "target_context": "Final narrow pass; due-process family contaminates its held-out case.",
        "ranking_note": "No nonce or arbitrary JSON-object expansion; quoted strings cover the small workflow gap.",
        "families": families,
    }
    output = here / "claims-pass-3.json"
    output.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(output),
        "semantic_stems": len(semantic_options),
        "source_spans": sum(len(values) for values in grouped.values()),
        "quoted_string_stems": len(quote_options),
        "total_stems": len(semantic_options) + sum(len(values) for values in grouped.values()) + len(quote_options),
    }, indent=2))


if __name__ == "__main__":
    main()

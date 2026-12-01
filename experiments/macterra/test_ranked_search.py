from hashlib import sha256
import json
from pathlib import Path

from ranked_search import (
    CharLanguageModel,
    Stem,
    byte_variants,
    claim_stems,
    rank_stems,
    ranked_candidates,
    run_search,
)


def test_ranked_candidates_are_unique_and_interleave_formats():
    model = CharLanguageModel(["Only models of agents have beliefs.", "Prediction is almost as good as control"])
    stems, metrics = rank_stems([
        Stem("Only models of agents have beliefs.", 0.0, "a", attested=True),
        Stem("Only models of agents have beliefs.", 2.0, "duplicate"),
        Stem("Prediction is almost as good as control", 0.2, "b", attested=True),
    ], model)
    output = list(ranked_candidates(stems))
    candidates = [candidate for candidate, _ in output]
    assert len(candidates) == len(set(candidates))
    assert metrics == {"generated_stems": 3, "unique_stems": 2, "duplicate_stems": 1}
    assert candidates[0] in {item.stem.text.encode() for item in stems}


def test_claim_expansion_records_costs(tmp_path: Path):
    path = tmp_path / "claims.json"
    path.write_text(json.dumps({"families": [{
        "id": "money",
        "cost": 1.0,
        "evidence_ids": ["1"],
        "templates": [{"text": "{asset} replaces {money}", "cost": 0.5}],
        "slots": {
            "asset": [{"text": "Bitcoin", "cost": 0.0}, {"text": "Crypto", "cost": 2.0}],
            "money": ["fiat"],
        },
    }]}), encoding="utf-8")
    stems = list(claim_stems(path))
    assert [stem.text for stem in stems] == ["Bitcoin replaces fiat", "Crypto replaces fiat"]
    assert [stem.prior_cost for stem in stems] == [1.5, 3.5]
    assert all(stem.evidence_ids == ("1",) for stem in stems)


def test_claim_expansion_only_multiplies_slots_used_by_each_template(tmp_path: Path):
    path = tmp_path / "claims.json"
    path.write_text(json.dumps({"families": [{
        "id": "two-grammars",
        "templates": ["{claim}", "We got {topic} wrong"],
        "slots": {"claim": ["machines think", "machines feel"], "topic": ["AI", "robots"]},
    }]}), encoding="utf-8")
    assert [stem.text for stem in claim_stems(path)] == [
        "machines think", "machines feel", "We got AI wrong", "We got robots wrong",
    ]


def test_byte_variants_preserve_exact_utf8_first():
    stem = Stem("People shouldn’t panic.", 0.0, "test", attested=True)
    variants = byte_variants(stem)
    assert variants[0][1] == "People shouldn’t panic.".encode("utf-8")
    assert any(candidate == b"People shouldn't panic." for _, candidate, _ in variants)


def test_search_verifies_exact_claim_bytes(tmp_path: Path):
    corpus = tmp_path / "corpus.json"
    corpus.write_text(json.dumps([{
        "id": "1",
        "conversation_id": "1",
        "posted_at": "2021-01-01T00:00:00+00:00",
        "text": "Prediction is almost as good as control",
    }]), encoding="utf-8")
    claims = tmp_path / "claims.json"
    claims.write_text(json.dumps({"families": [{
        "id": "money",
        "templates": ["Bitcoin replaces fiat"],
    }]}), encoding="utf-8")
    plaintext = b"Bitcoin replaces fiat."
    result = run_search(
        corpus=corpus,
        claims=claims,
        digest=sha256(plaintext).hexdigest(),
        limit=100,
        include_corpus=False,
    )
    assert result["match"]["candidate_hex"] == plaintext.hex()
    assert result["unique_bytes_checked"] <= 2

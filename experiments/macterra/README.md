# Ranked @macterra preimage experiment

This directory contains the reproducible follow-up to the original 234,494,586
raw SHA-256 checks for commitment
`6f98c88cb7ad9db492a17b1b4dc5060fe66d4cba628218e4edd463075a43d110`.
No exact preimage was found.

## Corpus

The original search-selected snapshot had 79 author posts, only 39 before the
commitment. The collector expanded 33 of the 51 roots in the author's pinned
2020 thread index before the X account reached its query quota:

- 247 author posts were recovered from indexed conversations.
- 28 author timeline posts were retained before paginated searches ended with
  `NoAccountError`.
- The merged raw artifact has 350 distinct author posts.
- The cutoff corpus has 326 posts: 274 from 2020, 39 from 2021, and 13 earlier.
- All 51 indexed roots are represented. Sixteen roots whose live retrieval did
  not complete use the exact visible head from the pinned index and are marked
  with date-only timestamps and `pinned-thread-index` provenance.

The raw collection result and quota failures are in `corpus-expanded.json` and
`corpus-expanded.meta.json`. `build_period_corpus.py` deterministically creates
the search input `corpus-period.json` and its metadata.

## Held-out diagnostic

The evaluator removes each selected post, its conversation, and related
exclusions before generating candidates. This is diagnostic rather than a
prospective blind test: the source corpus and selected statements had already
been inspected during the investigation.

The larger period corpus increased each final-case pool from roughly 1,800–2,100
to 31,574–31,964 unique byte candidates, but exact recall remained 0/4 at all
reported thresholds. Development recall was 0/3 and the causal all-case run was
0/7. Conditional style ranks were inconsistent: two final statements moved to
893/3,487 and 92/3,499, while the other two ranked near the bottom. This is
negative evidence for relying on character style alone to invent an unseen
proposition; semantic claim coverage remains the main bottleneck.

Results are under `results/macterra-heldout-expanded-*.json`. The evaluator does
not import target-informed constants from the old baseline.

## Ranked target search

`build_claims.py` freezes ten evidence-weighted families: AI and consciousness,
AI outcomes, nuclear/climate policy, media and culture, authority and
epistemology, state coercion, crypto/money, longevity, agency/values, and
pandemic policy. Bare claims rank ahead of date wrappers. `ranked_search.py`
ranks complete stems before interleaving byte formats, preserves exact UTF-8,
and globally deduplicates candidate bytes.

Pass 1 exhausted its pool:

- 68,506 generated stems; 68,326 unique stems.
- 615,432 format candidates before global deduplication.
- 615,405 globally unique bytes hashed; 27 duplicates removed.
- No match.
- 9.279 wall seconds and 9.255 CPU seconds, including generation/ranking.
- 66,324 unique bytes/second wall throughput; peak RSS 668,688 KiB.

After inspecting the ordering, attested prose received a context/provenance
penalty unless it contained predictive language. `build_claims_pass2.py` then
created structurally distinct answer frames. `incremental_search.py`
deterministically rebuilt all pass-1 bytes and skipped them before hashing:

- 17,756 pass-2 stems.
- 159,635 pass-2 unique bytes.
- Exact overlap with pass 1: 0.
- 159,635 genuinely new bytes hashed; no match.
- 8.686 wall seconds including reconstruction, ranking, deduplication, and hash
  checks (18,379 new unique bytes/second).

Together the first two ranked passes checked 775,040 internally unique bytes. The old
234-million-check logs did not retain a complete tested-byte set, so overlap
between the old Cartesian search and pass 1 cannot be measured honestly. The
pass-1/pass-2 non-overlap is exact and reproducible.

The target artifacts are
`results/macterra-ranked-target-pass-1.json` and
`results/macterra-ranked-target-pass-2-incremental.json`; both retain the top
100 exact-byte candidates and their provenance.

## Final narrow pass

A Terra review recommended one evidence-focused pass rather than another broad
topic product. `build_claims_pass3.py` generated:

- 2,000 semantic stems allocated to due process, speech/tolerance, contested
  cultural definitions, free will, and optimism/population claims.
- 400 ranked whole-post or contiguous two-sentence spans from the period corpus.
- 200 selective ASCII/smart-quoted string stems covering terminal punctuation
  inside quotes. Ordinary LF/CRLF clipboard forms continue to come from the byte
  formatter.

`incremental_search_n.py` rebuilt the exact union of passes 1 and 2 before
hashing. Pass 3 had 23,400 format candidates, 23,275 unique bytes after its own
deduplication, and 614 exact overlaps with the earlier union. It hashed only the
remaining **22,661 genuinely new bytes**, exhausted the pool, and found no
match. The 11.209 wall seconds include rebuilding the 775,040-byte exclusion
union, ranking, deduplication, and hashing.

The three ranked passes therefore cover **797,701 internally unique bytes**.
The pass-3 result is
`results/macterra-ranked-target-pass-3-incremental.json` and retains its top 100
new exact-byte candidates.

The due-process evidence was already a designated final held-out case. Using it
to design pass 3 contaminates that diagnostic, so pass 3 is a target search only
and is not independent validation. Arbitrary JSON objects and nonce/salt brute
force were rejected: there is no observed workflow evidence or bounded value
space. A JSON-like quoted string received only the small selective allocation
described above.

## Best next experiment

Further brute force is not justified without new evidence. After the read-only
X account quota resets, finish the remaining indexed conversations and collect
2021 posts/replies in short windows. Period-appropriate long-form interviews
could add author phrasing, but should be transcribed and timestamped before they
influence claim ranking. The current negative held-out result and three null
target passes show that generating the right proposition—not hashing or byte
formatting—is the limiting step; an unknown nonce or salt would make this
semantic approach ineffective.

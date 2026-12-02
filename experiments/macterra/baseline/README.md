# @macterra baseline search

This directory preserves the scratch experiment run on 2026-12-01 before the
ranked-search follow-up.

- Commitment: <https://x.com/macterra/status/1458241081473110018>
- Quoted question: <https://x.com/mkobach/status/1457858642129080323>
- SHA-256 target: `6f98c88cb7ad9db492a17b1b4dc5060fe66d4cba628218e4edd463075a43d110`
- Result: no exact match
- Checks: 234,494,586
- Sandbox CPU: 314.651789 seconds

| Stage | Checks | CPU seconds |
| --- | ---: | ---: |
| source | 28,042 | 0.051 |
| priority | 510,064 | 0.770 |
| currency | 5,874,240 | 7.295 |
| institutions | 12,013,824 | 15.862 |
| retrospective | 128,000,000 | 170.990 |
| belief | 50,000,000 | 66.006 |
| short | 8,340,672 | 10.297 |
| combined | 22,477,824 | 28.241 |
| cadence | 7,249,920 | 9.477 |

`public-posts.json` is the 79-post snapshot available to the original run. It
is not a clean period corpus: it includes replies, retweets, and posts after the
commitment. The stage counts are raw SHA-256 calls, not globally unique
candidates. The generator enumerates broad Cartesian products and does not rank
them from held-out recovery evidence. Those limitations motivate the follow-up
experiment in the parent directory.

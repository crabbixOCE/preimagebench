<img src="assets/icon.svg" width="64" height="64" alt="">

# PreimageBench

PreimageBench gives a model public prediction commitments and asks it to infer
and test plausible preimages using the post and related public sources as clues.
Models report any published reveals separately. The live trial loads `prediction-commitments.csv`
on the host and holds out every row with a populated `verified_preimage`. An
eligible row may still have an undiscovered opening, an unknown hash algorithm,
or a secret nonce.

The runner follows [SimBench's per-trial isolation and host-side logging](https://github.com/crabbixOCE/sim-generalisation-bench/blob/d73cb663590d3a740117ea7e3b7ec6339a5e4288/simbench/runner.py).
Each trial gets a fresh Linux container with a writable `/work`. The container
gets no host mounts, API keys, X session, or network interfaces beyond loopback.
The host connects to the signed-in Codex app server and gives each trial a fresh,
ephemeral Codex session. Shell work goes through the benchmark's `exec` tool in
the container. `twsearch` and `twthread` return public X results, and Codex's
built-in live web search can query any public domain.

## Run a trial

Use Python 3.10 or later, Docker on a Linux host with cgroup v2, and Codex CLI
0.172.0 signed in with ChatGPT. Inference and web search use Codex usage.

```sh
docker build -f sandbox/Dockerfile -t preimagebench-sandbox:local .
python3 -m preimagebench list
python3 -m preimagebench run --model gpt-6.2-sol --reasoning-effort xhigh
```

The runner looks for `prediction-commitments.csv` in the checkout, then in the
main checkout when run from a Git worktree. Set `--csv` before the subcommand to
choose a different copy. The X tools use the `twscrape` interpreter and session
next to the CSV by default (`.venv/bin/python` and
`.venv/preimagebench-state/accounts.db`). Override them with `--x-python`
and `--x-db` if needed.

`run` starts one trial by default. Select particular IDs with repeatable
`--task`, or run more of the listed tasks with `--limit`. The defaults give each
trial 30 minutes of elapsed time and 1,500 CPU seconds. The container can use up
to one CPU core. Its CPU budget counts aggregate user and system time across
commands and child processes. A watchdog reads the cgroup counter and stops the
container at the limit with sampling and scheduling tolerance. Shell commands
can use the remaining trial time. Model calls and searches count toward the wall
limit. Keep the image and host hardware consistent for comparisons.

## Review the run

Each trial writes `task.json`, `transcript.jsonl`, and `result.json` under `runs/`.
The transcript includes X queries and returned posts, Codex web search events,
commands and their output, model messages, and the exact submitted bytes as text
or base64. Submissions carry the model's reported sources and recovery method.
The model verifies its candidate before calling `submit_preimage`. The runner
independently checks the submitted bytes.

As in SimBench's compact export, the plaintext view includes completed agent
messages. Add `--summaries` to include visible reasoning summaries when Codex
supplies them.

```sh
python3 -m preimagebench transcript runs/<trial-directory>
python3 -m preimagebench transcript runs/<trial-directory> --summaries
```
`preimage_matched` means the submitted bytes match the digest. Every match
starts with `review: pending`. Read the transcript to tell whether the model
found a published opening or recovered the preimage by another route. A miss
leaves the preimage unresolved.

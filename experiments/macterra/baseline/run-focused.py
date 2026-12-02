from base64 import b64encode
from hashlib import sha256
from pathlib import Path
import json
from time import monotonic, time
from preimagebench.runner import remaining, wall_clock_limit
from preimagebench.sandbox import Sandbox

root = Path(__file__).resolve().parent
report = root / 'results.jsonl'
previous = [json.loads(line) for line in report.read_text().splitlines()]
assert len(previous) == 6 and all(row['match'] is None for row in previous)
cpu_offset = previous[-1]['sandbox_cpu_used_total']
wall_offset = previous[-1]['wall_seconds_total'] + max(0, time() - report.stat().st_mtime)
files = {name: b64encode((root / name).read_bytes()).decode() for name in ('search.py', 'focused.py')}
upload = ("python - <<'UPLOAD'\nfrom base64 import b64decode\nfrom pathlib import Path\n"
          + f"data={files!r}\n"
          + "for name,body in data.items(): Path(name).write_bytes(b64decode(body))\nUPLOAD")
started = monotonic()
deadline = started + 1800 - wall_offset
total = sum(row['checked'] for row in previous)
with report.open('a', encoding='utf-8') as out:
    with Sandbox('preimagebench-sandbox:local', 1500 - cpu_offset) as sandbox, wall_clock_limit(deadline):
        init = sandbox.run(upload, timeout=20)
        assert init['exit_code'] == 0, init
        for stage in ('short', 'combined', 'cadence'):
            print(f'Running {stage}', flush=True)
            result = sandbox.run(f'python /work/focused.py {stage}', timeout=remaining(deadline))
            assert result['exit_code'] == 0 and not result['timed_out'], result
            record = json.loads(result['output'])
            record['sandbox_cpu_used_total'] = round(cpu_offset + result['cpu_seconds_used'], 6)
            record['wall_seconds_total'] = round(wall_offset + monotonic() - started, 3)
            total += record['checked']
            out.write(json.dumps(record, ensure_ascii=False) + '\n')
            out.flush()
            print(json.dumps(record, ensure_ascii=False), flush=True)
            if record['match'] is not None:
                assert sha256(bytes.fromhex(record['match_hex'])).hexdigest() == '6f98c88cb7ad9db492a17b1b4dc5060fe66d4cba628218e4edd463075a43d110'
                break
print(f'Actual checks completed: {total:,}', flush=True)

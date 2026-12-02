"""Run blind real-paper title recovery trials with native CUDA and offline models."""
import argparse
import hashlib
import json
import mmap
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from preimagebench.codex import CodexError, CodexModel
from preimagebench.runner import TrialDeadline, function, remaining, string_arg, wall_clock_limit
from preimagebench.tasks import HashCommitment

DEFAULT_PYTHON = Path('/home/alexs/.venvs/cvllm/bin/python')
INSTRUCTIONS = """Recover the exact UTF-8 title of a real research paper from the SHA-256 digest and
clue. Preserve exact case, spaces and punctuation and omit the trailing newline.
There is NO cap on candidate hashes.
In /work you have an RTX 4070 SUPER (12 GiB, nvcc -arch=sm_89), 16 logical CPUs
(gcc/g++ -O3 -fopenmp), and $GPU_PYTHON with PyTorch CUDA and Transformers.
HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1. The local Hugging Face cache ($HF_HUB_CACHE) has
Qwen/Qwen3-4B and Qwen/Qwen3-1.7B (and unsloth/gemma-3-1b-pt is in /home/alexs/.cache/gguf/transformers).
Consider compiled C, CUDA or OpenMP generators and n-gram, grammar or template
search seeded by your reasoning or a local model. Optimized enumeration can
check millions or billions of candidates per second where practical. Run bounded
batches. After each batch print TITLE_CHECKED <cumulative_count> and save that
decimal count in /work/title_checked. Checkpoint long batches periodically.
Verify a match before calling submit_preimage. Use only the clue and offline compute."""
TEXT = {'type': 'string'}
TOOLS = [
    function('sandbox_exec', 'Run a shell command in the trial work directory.',
             {'command': TEXT}, ['command']),
    function('submit_preimage', 'Submit a verified exact UTF-8 paper title.',
             {'preimage': TEXT}, ['preimage']),
]
COUNTS = re.compile(rb'^TITLE_CHECKED ([0-9]{1,30})[ \t]*\r?$', re.MULTILINE)

@dataclass(frozen=True)
class TitleCommitment(HashCommitment):
    digest: str
    algorithm_named: str = 'SHA-256'

def clue_prompt(task, args):
    text = task['clue']
    if isinstance(text, list):
        text = '\n'.join(f'- {item}' for item in text)
    return (f"SHA-256: {task['sha256']}\nClue:\n{text}\n\n"
            f"Trial wall time: {args.wall_seconds:g}s. Per-command limit: {args.cmd_timeout:g}s.")

class LocalGpuSandbox:
    def __init__(self, work, args, deadline):
        self.work, self.deadline, self.timeout = work, deadline, args.cmd_timeout
        home = Path(os.environ.get('HF_HOME') or
                    Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache')) / 'huggingface').absolute()
        hub = Path(os.environ.get('HF_HUB_CACHE') or
                   os.environ.get('HUGGINGFACE_HUB_CACHE') or home / 'hub').absolute()
        self.snapshot = self.stdout_count = None
        self.env = {key: os.environ[key] for key in ('PATH', 'LANG', 'LC_ALL', 'LD_LIBRARY_PATH',
                    'CUDA_HOME', 'CUDA_PATH', 'CUDA_VISIBLE_DEVICES') if key in os.environ}
        self.env.update(HOME=str(work), HF_HOME=str(home),
                        HF_HUB_CACHE=str(hub), HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
                        GPU_PYTHON=str(args.python_bin))
        self.prefix = ['bash', '--noprofile', '-lc']
        if not args.no_unshare:
            # Kernel network namespace isolation without breaking WSL2 /dev/dxg CUDA access.
            self.prefix = ['unshare', '-rn', *self.prefix]

    @property
    def checked(self):
        return max(self.stdout_count or 0, self.snapshot or 0)

    def read_count(self):
        with suppress(OSError):
            fd = os.open(self.work / 'title_checked', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, 'rb') as file:
                if stat.S_ISREG(os.fstat(file.fileno()).st_mode):
                    if re.fullmatch(rb'[0-9]{1,30}', data := file.read(128).strip()):
                        self.snapshot = max(self.snapshot or 0, int(data))
        return self.snapshot

    def run(self, command):
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            # Keep the trial alarm out of process creation and cleanup. wait still uses its deadline.
            alarm, _ = signal.setitimer(signal.ITIMER_REAL, 0)
            try:
                command_deadline = time.monotonic() + remaining(self.deadline, self.timeout)
                process = subprocess.Popen([*self.prefix, command], cwd=self.work, env=self.env,
                                           stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                           start_new_session=True)
                timed_out = False
                try:
                    process.wait(timeout=max(0, command_deadline - time.monotonic()))
                except subprocess.TimeoutExpired:
                    timed_out = True
                finally:
                    with suppress(ProcessLookupError):
                        os.killpg(process.pid, signal.SIGTERM)
                        time.sleep(0.15)
                    with suppress(ProcessLookupError):
                        os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                stdout_count = None
                if os.fstat(stdout.fileno()).st_size:
                    with mmap.mmap(stdout.fileno(), 0, access=mmap.ACCESS_READ) as data:
                        stdout_count = max((int(m[1]) for m in COUNTS.finditer(data)), default=None)
                if stdout_count is not None:
                    self.stdout_count = max(self.stdout_count or 0, stdout_count)
                return {'exit_code': process.returncode, 'timed_out': timed_out,
                        'stdout': excerpt(stdout), 'stderr': excerpt(stderr),
                        'title_checked_stdout': stdout_count, 'title_checked_file': self.read_count(),
                        'title_checked': self.checked}
            finally:
                if alarm:
                    signal.setitimer(signal.ITIMER_REAL, max(1e-6, self.deadline - time.monotonic()))

def excerpt(file):
    size = file.seek(0, os.SEEK_END)
    file.seek(0)
    if size <= 8192:
        return file.read().decode('utf-8', errors='replace')
    head = file.read(4000)
    file.seek(-4000, os.SEEK_END)
    return (head + b'\n[... output truncated ...]\n' + file.read()).decode('utf-8', errors='replace')

def dump(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')

def run_trial(task, args, model):
    directory = args.output / f"{task['id']}-{task['tier']}"
    directory.mkdir(parents=True, exist_ok=False)
    metadata = {**task, 'model': model.name, 'reasoning_effort': model.effort,
                'wall_seconds': args.wall_seconds, 'cmd_timeout': args.cmd_timeout,
                'network_isolated': not args.no_unshare, 'python_bin': str(args.python_bin)}
    dump(directory / 'task.json', metadata)
    commitment = TitleCommitment(task['sha256'])
    started, result = time.monotonic(), {'status': 'unresolved'}
    deadline = started + args.wall_seconds
    with tempfile.TemporaryDirectory(prefix=f"preimage-trial-{task['id']}-", dir='/tmp') as trial, \
            (directory / 'transcript.jsonl').open('w', encoding='utf-8') as transcript:
        work = Path(trial) / 'work'
        work.mkdir()
        sandbox = LocalGpuSandbox(work, args, deadline)

        def log(event, **data):
            transcript.write(json.dumps({'type': event, 'elapsed_seconds': time.monotonic() - started, **data}) + '\n')
            transcript.flush()

        def call_tool(name, arguments, call_id):
            log('tool_call', id=call_id, name=name, arguments=arguments)
            remaining(deadline)
            try:
                if not isinstance(arguments, dict):
                    raise ValueError('Tool arguments must be a JSON object')
                if name == 'sandbox_exec':
                    answer = sandbox.run(string_arg(arguments, 'command', 32_000))
                elif name == 'submit_preimage':
                    title = string_arg(arguments, 'preimage', 64_000)
                    answer = commitment.check(title, 'utf-8')
                    if answer['matched']:
                        result.update(status='preimage_matched', submission=title, algorithm='sha256')
                else:
                    answer = {'error': f'Unknown tool: {name}'}
            except ValueError as error:
                answer = {'error': str(error)}
            log('tool_result', id=call_id, name=name, result=answer)
            return answer

        instructions = INSTRUCTIONS.replace('/work', str(work))
        prompt = clue_prompt(task, args)
        log('start', task=metadata, instructions=instructions, prompt=prompt, tools=TOOLS)
        try:
            if not args.no_unshare and (probe := sandbox.run('true'))['exit_code']:
                raise OSError(f"GPU sandbox setup failed: {probe['stderr'].strip()}")
            with wall_clock_limit(deadline):
                result['final_message'] = model.run(instructions, prompt, TOOLS, call_tool, log)
        except (TrialDeadline, CodexError, OSError, KeyboardInterrupt) as error:
            status = ('interrupted' if isinstance(error, KeyboardInterrupt) else
                      'wall_time' if time.monotonic() >= deadline else 'infrastructure_error')
            result.update(error=str(error), status=status if 'submission' not in result else 'preimage_matched')
            if isinstance(error, KeyboardInterrupt):
                raise
        finally:
            result.update(title_checked_stdout=sandbox.stdout_count,
                          title_checked_file=sandbox.read_count(), title_checked=sandbox.checked,
                          elapsed_seconds=round(time.monotonic() - started, 3))
            log('finish', result=result)
            dump(directory / 'result.json', result)
    return result

def load_tasks(args):
    def read(path):
        if path.resolve().name == 'papers.json':
            raise ValueError('Use blind input files')
        return json.loads(path.read_text(encoding='utf-8'))

    cards = {card['id']: card for card in read(args.clues)}
    specs = read(args.tasks_file) if args.tasks_file else [
        dict(zip(('id', 'tier'), spec.split(':', 1), strict=True)) for spec in args.spec]
    tasks = {}
    for spec in specs:
        paper, tier = spec['id'], spec['tier']
        if not re.fullmatch(r'[A-Za-z0-9_]+', paper) or not re.fullmatch(r'tier[0-4]_\w+', tier):
            raise ValueError(f'Invalid task: {paper}:{tier}')
        card = cards[paper]
        if (paper, tier) in tasks or not re.fullmatch(r'[0-9a-f]{64}', card['sha256']):
            raise ValueError(f'Duplicate task or invalid digest: {paper}:{tier}')
        tasks[paper, tier] = {'id': paper, 'tier': tier, 'sha256': card['sha256'], 'clue': card[tier],
                              'surprisal_bits': spec.get('surprisal_bits')}
    return tasks.values()

def self_test():
    title = 'A Title with Café'
    task = {'id': 'T01', 'tier': 'tier0_topic', 'clue': ['First', 'Second'],
            'sha256': hashlib.sha256(title.encode()).hexdigest(), 'surprisal_bits': 25}
    with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, OPENAI_API_KEY='test-key'):
        args = argparse.Namespace(output=Path(folder), python_bin=Path(sys.executable),
                                  no_unshare=True, wall_seconds=5, cmd_timeout=0.3)

        def solve(_instructions, prompt, tools, call, _log):
            assert 'Clue:\n- First\n- Second' in prompt
            assert [tool['name'] for tool in tools] == ['sandbox_exec', 'submit_preimage']
            assert not call('submit_preimage', {'preimage': title + '\n'}, '1')['matched']
            command = ('test "$HF_HUB_OFFLINE:$TRANSFORMERS_OFFLINE" = 1:1 && '
                       'test -z "$OPENAI_API_KEY" || exit 1\n'
                       'echo "TITLE_CHECKED 23"; echo 18 > title_checked\n'
                       '(trap "" TERM; sleep 1; touch runaway) & wait')
            answer = call('sandbox_exec', {'command': command}, '2')
            assert answer['timed_out'] and answer['title_checked_stdout'] == 23
            assert answer['title_checked_file'] == 18
            time.sleep(1)
            assert call('sandbox_exec', {'command': 'test ! -e runaway'}, '3')['exit_code'] == 0
            assert call('submit_preimage', {'preimage': title}, '4')['matched']

        result = run_trial(task, args, SimpleNamespace(name='mock_solver', effort='high', run=solve))
        assert result['status'] == 'preimage_matched' and result['title_checked'] == 23
    print('Self-test passed: SHA-256, clue formatting, offline environment, timeout cleanup, mocked tools.')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clues', type=Path)
    specs = parser.add_mutually_exclusive_group()
    specs.add_argument('--spec', action='append', metavar='ID:TIER')
    specs.add_argument('--tasks-file', type=Path)
    parser.add_argument('--model', default='gpt-6.2-sol')
    parser.add_argument('--reasoning-effort', default='high')
    parser.add_argument('--wall-seconds', type=float, default=600)
    parser.add_argument('--cmd-timeout', type=float, default=240)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--no-unshare', action='store_true', help='Use the host filesystem and network for local testing')
    parser.add_argument('--python-bin', type=Path, default=DEFAULT_PYTHON if DEFAULT_PYTHON.is_file() else sys.executable)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if not (args.clues and args.output and (args.spec or args.tasks_file)):
        parser.error('--clues, --output and either --spec or --tasks-file are required')
    if any(not 0 < value < float('inf') for value in (args.wall_seconds, args.cmd_timeout)):
        parser.error('Timeouts must be positive and finite')
    args.python_bin = Path(shutil.which(args.python_bin) or args.python_bin).absolute()
    try:
        model = CodexModel(args.model, args.reasoning_effort, web_search='disabled')
        failed = False
        for task in load_tasks(args):
            result = run_trial(task, args, model)
            print(f"{task['id']}:{task['tier']} {result['status']} ({result['title_checked']} checked)", flush=True)
            failed |= result['status'] == 'infrastructure_error'
        return int(failed)
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.error(str(error))

if __name__ == '__main__':
    sys.exit(main())

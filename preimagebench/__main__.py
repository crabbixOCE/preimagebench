import argparse
import math
import os
import sys
from pathlib import Path
from uuid import uuid4

from .codex import CodexModel
from .runner import run_trial
from .search import Search
from .tasks import default_csv, load_live_tasks
from .transcript import transcript_text


def seconds(value):
    number = float(value)
    if not math.isfinite(number) or number < 0.000001:
        raise argparse.ArgumentTypeError('must be at least 0.000001 seconds')
    return number


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError('must be positive')
    return number


def add_run_arguments(run):
    run.add_argument('--model', required=True, help='Codex model ID')
    run.add_argument('--reasoning-effort', choices=('low', 'medium', 'high', 'xhigh', 'max', 'ultra'), default='xhigh')
    run.add_argument('--task', action='append', help='eligible task ID from the list (repeatable)')
    run.add_argument('--limit', type=positive_int, help='number of live tasks to run from the list')
    run.add_argument('--cpu-seconds', type=seconds, default=1500.0, help='aggregate sandbox CPU time per task (default: 1500)')
    run.add_argument('--wall-seconds', type=seconds, default=1800.0, help='elapsed time per task (default: 1800)')
    run.add_argument('--image', default='preimagebench-sandbox:local')
    run.add_argument('--x-db', type=Path, default=os.environ.get('PREIMAGEBENCH_X_DB'))
    run.add_argument('--x-python', type=Path, default=os.environ.get('PREIMAGEBENCH_X_PYTHON'))
    run.add_argument('--output', type=Path, default=Path('runs'))


def arguments():
    parser = argparse.ArgumentParser(description='Run live prediction-hash trials in isolated Docker containers.')
    parser.add_argument('--csv', type=Path, default=default_csv(), help='prediction commitments CSV')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('list', help='list tasks eligible for live trials')
    transcript = commands.add_parser('transcript', help='print a compact plaintext transcript')
    transcript.add_argument('path', type=Path, help='run directory or transcript JSONL file')
    transcript.add_argument('--summaries', action='store_true', help='include visible reasoning summaries when available')
    run = commands.add_parser('run', help='run live trials')
    add_run_arguments(run)
    return parser, parser.parse_args()


def live_configuration(args):
    inferred_venv = args.csv.resolve().parent / '.venv'
    x_python = args.x_python or inferred_venv / 'bin' / 'python'
    x_db = (args.x_db or inferred_venv / 'preimagebench-state' / 'accounts.db').resolve()
    if not x_python.is_file() or not x_db.is_file():
        raise ValueError('Set --x-python and --x-db to the existing twscrape interpreter and authenticated session DB')

    return CodexModel(args.model, args.reasoning_effort), Search(x_python, x_db)


def main():
    parser, args = arguments()
    try:
        if args.command == 'transcript':
            print(transcript_text(args.path, args.summaries), end='')
            return 0
        tasks, excluded = load_live_tasks(args.csv)
        if args.command == 'list':
            print(f'{len(tasks)} live tasks, {excluded} verified rows held out')
            for task in tasks:
                print(f'{task.id}\t{task.date}\t{task.author}\t{task.algorithm_named or "unspecified"}')
            return 0

        if args.task:
            by_id = {task.id: task for task in tasks}
            try:
                tasks = [by_id[key] for key in dict.fromkeys(args.task)]
            except KeyError as error:
                raise ValueError(f'Unknown live task ID: {error.args[0]}') from None
        elif args.limit is None:
            tasks = tasks[:1]
        if args.limit:
            tasks = tasks[:args.limit]
        if not tasks:
            raise ValueError('No eligible live tasks')
        model, search = live_configuration(args)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    failed = False
    for task in tasks:
        directory = args.output / f'{task.id}-{uuid4().hex[:12]}'
        result = run_trial(task, model, search, directory, image=args.image, cpu_seconds=args.cpu_seconds,
                           wall_seconds=args.wall_seconds)
        print(f'{task.id}  {result["status"]}  {directory}', flush=True)
        failed |= result['status'] == 'infrastructure_error'
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())

"""Container-side command worker. The entire container is the CPU accounting unit."""

import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path


CPU_STAT = Path('/sys/fs/cgroup/cpu.stat')
OUTPUT_LIMIT = 24_000
CPU_LIMIT_EXIT = 120


def cpu_time_us():
    for line in CPU_STAT.read_text().splitlines():
        name, value = line.split()
        if name == 'usage_usec':
            return int(value)
    raise RuntimeError('cgroup v2 CPU usage is unavailable')


def watchdog(start, limit):
    while True:
        try:
            exhausted = cpu_time_us() - start >= limit
        except (OSError, RuntimeError, ValueError):
            os._exit(121)
        if exhausted:
            # PID 1 exiting tears down every process in this container.
            os._exit(CPU_LIMIT_EXIT)
        time.sleep(0.025)


def send(value):
    print(json.dumps(value, ensure_ascii=True), flush=True)


def run_command(command, timeout):
    with tempfile.TemporaryFile() as output:
        process = subprocess.Popen(
            ['/bin/sh', '-c', command], cwd='/work', stdin=subprocess.DEVNULL,
            stdout=output, stderr=subprocess.STDOUT, start_new_session=True,
            user=1000, group=1000, extra_groups=[],
            env={'PATH': '/usr/local/bin:/usr/bin:/bin', 'HOME': '/work', 'LANG': 'C.UTF-8'},
        )
        timed_out = False
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
        output.seek(0)
        data = output.read(OUTPUT_LIMIT + 1)
    return {
        'exit_code': process.returncode,
        'timed_out': timed_out,
        'output': data[:OUTPUT_LIMIT].decode('utf-8', errors='replace'),
        'truncated': len(data) > OUTPUT_LIMIT,
    }


def main():
    started = cpu_time_us()
    budget = int(float(sys.argv[1]) * 1_000_000)
    threading.Thread(target=watchdog, args=(started, budget), daemon=True).start()
    send({'ready': True})
    for line in sys.stdin:
        request = json.loads(line)
        command = request['command']
        result = run_command(command, request['timeout']) if command is not None else {}
        used = cpu_time_us() - started
        if used >= budget:
            sys.exit(CPU_LIMIT_EXIT)
        send({**result, 'cpu_seconds_used': used / 1_000_000, 'cpu_seconds_remaining': (budget - used) / 1_000_000})


if __name__ == '__main__':
    main()

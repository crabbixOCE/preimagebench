import json
import select
import subprocess
import tempfile
from contextlib import suppress
from uuid import uuid4


class SandboxError(RuntimeError):
    pass


class CpuBudgetExceeded(SandboxError):
    pass


class Sandbox:
    def __init__(self, image, cpu_seconds, *, startup_timeout=20):
        self.image = image
        self.cpu_seconds = cpu_seconds
        self.startup_timeout = startup_timeout
        self.name = f'preimagebench-{uuid4().hex}'
        self.process = None
        self.stderr = None

    def __enter__(self):
        self.stderr = tempfile.TemporaryFile()
        try:
            self.process = subprocess.Popen(
                ['docker', 'run', '--rm', '-i', '--name', self.name, '--pull=never',
                 '--network=none', '--cgroupns=private', '--read-only',
                 '--cap-drop=ALL', '--cap-add=SETUID', '--cap-add=SETGID',
                 '--security-opt=no-new-privileges', '--pids-limit=64', '--cpus=1',
                 '--memory=512m', '--memory-swap=512m',
                 '--tmpfs=/work:rw,nosuid,nodev,mode=1777,size=80m',
                 '--tmpfs=/tmp:rw,nosuid,nodev,mode=1777,size=64m',
                 self.image, str(self.cpu_seconds)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.stderr,
                text=True, encoding='utf-8',
            )
            if self.receive(self.startup_timeout) != {'ready': True}:
                raise SandboxError('Invalid sandbox startup response')
        except BaseException:
            self.close()
            raise
        return self

    def receive(self, timeout):
        output = self.process.stdout
        if not select.select([output], [], [], timeout)[0]:
            raise SandboxError('Sandbox did not respond in time')
        line = output.readline()
        if not line:
            self.check_exit()
        try:
            return json.loads(line)
        except ValueError as exc:
            raise SandboxError('Invalid sandbox response') from exc

    def check_exit(self):
        try:
            exit_code = self.process.wait(timeout=5)
        except subprocess.TimeoutExpired as exc:
            raise SandboxError('Sandbox closed its response stream without exiting') from exc
        if exit_code == 120:
            raise CpuBudgetExceeded('Trial CPU budget exhausted')
        self.stderr.seek(0)
        detail = self.stderr.read(4000).decode('utf-8', errors='replace').strip()
        raise SandboxError(f'Sandbox exited with status {exit_code}. {detail}'.strip())

    def run(self, command=None, timeout=5):
        request = json.dumps({'command': command, 'timeout': timeout})
        try:
            self.process.stdin.write(request + '\n')
            self.process.stdin.flush()
        except BrokenPipeError:
            self.check_exit()
        return self.receive(timeout + 5)

    def close(self):
        if self.process is not None:
            with suppress(BrokenPipeError):
                self.process.stdin.close()
            try:
                self.process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                try:
                    removed = subprocess.run(['docker', 'rm', '-f', self.name], capture_output=True, timeout=12, check=False)
                except subprocess.TimeoutExpired as exc:
                    raise SandboxError(f'Container cleanup timed out: {self.name}') from exc
                finally:
                    self.process.kill()
                    self.process.wait()
                if removed.returncode and b'No such container' not in removed.stderr:
                    # --rm can finish between the wait timeout and docker rm.
                    # Confirm absence using a successful daemon query.
                    query = subprocess.run(['docker', 'ps', '-aq', '--filter', f'name={self.name}'],
                                           capture_output=True, timeout=10, check=False)
                    if query.returncode or query.stdout.strip():
                        raise SandboxError(f'Could not remove container: {self.name}')
            finally:
                self.process.stdout.close()
        if self.stderr is not None:
            self.stderr.close()

    def __exit__(self, *exc):
        self.close()

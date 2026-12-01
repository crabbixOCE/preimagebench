import json
import subprocess


class SearchError(RuntimeError):
    pass


class Search:
    def __init__(self, x_python, x_db):
        self.x_python = x_python
        self.x_db = x_db

    def x(self, kind, value, limit, timeout):
        try:
            result = subprocess.run(
                [str(self.x_python), '-m', 'preimagebench.xsearch'],
                input=json.dumps({'db': str(self.x_db), 'kind': kind, 'value': value, 'limit': limit}),
                text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                timeout=timeout, check=True,
            )
            return json.loads(result.stdout)
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            raise SearchError(f'X search failed: {type(error).__name__}') from None

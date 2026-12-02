import base64
import binascii
import csv
import hashlib
import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path


HASH_FUNCTIONS = {
    'md5': 'md5', 'sha1': 'sha1', 'sha224': 'sha224', 'sha256': 'sha256',
    'sha384': 'sha384', 'sha512': 'sha512', 'sha3224': 'sha3_224',
    'sha3256': 'sha3_256', 'sha3384': 'sha3_384', 'sha3512': 'sha3_512',
    'blake2s': 'blake2s', 'blake2b': 'blake2b',
}


class HashCommitment:
    @property
    def id(self):
        return self.digest[:16]

    def check(self, preimage, encoding):
        try:
            candidate = base64.b64decode(preimage, validate=True) if encoding == 'base64' else preimage.encode('utf-8')
        except (UnicodeError, ValueError, binascii.Error):
            return {'matched': False, 'error': 'Invalid preimage encoding'}
        if len(candidate) > 64_000:
            return {'matched': False, 'error': 'Preimage exceeds 64,000 bytes'}

        named = self.algorithm_named.lower().replace('-', '').replace('_', '').replace(' ', '')
        algorithms = [HASH_FUNCTIONS[named]] if named else HASH_FUNCTIONS.values()
        for algorithm in algorithms:
            hasher = hashlib.new(algorithm, usedforsecurity=False)
            if hasher.digest_size * 2 == len(self.digest):
                hasher.update(candidate)
                if hasher.hexdigest() == self.digest:
                    return {'matched': True, 'algorithm': algorithm}
        return {'matched': False}


@dataclass(frozen=True)
class Task(HashCommitment):
    digest: str
    author: str
    date: str
    text: str
    algorithm_named: str
    reveal_scheduled: str

    def public(self):
        return {'id': self.id, **asdict(self)}


def default_csv():
    path = Path('prediction-commitments.csv')
    if path.is_file():
        return path
    try:
        result = subprocess.run(
            ['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'],
            capture_output=True, text=True,
        )
    except FileNotFoundError:
        return path
    if result.returncode == 0:
        return Path(result.stdout.strip()).parent / path
    return path


def load_live_tasks(path):
    tasks = []
    excluded = 0
    seen = set()
    required = {
        'hash', 'original_tweet_author', 'date', 'original_tweet_text',
        'algorithm_named', 'reveal_scheduled', 'verified_preimage',
    }
    with path.open(newline='', encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('The CSV is missing required columns')
        for row in reader:
            if any(row[key] is None for key in required):
                raise ValueError(f'Incomplete CSV row at line {reader.line_num}')
            digest = row['hash'].strip().lower().removeprefix('0x')
            if not re.fullmatch(r'[a-f0-9]{32,128}', digest) or len(digest) % 2:
                raise ValueError(f'Invalid digest at CSV line {reader.line_num}')
            if digest[:16] in seen:
                raise ValueError(f'Duplicate task ID at CSV line {reader.line_num}')
            seen.add(digest[:16])
            if row['verified_preimage']:
                excluded += 1
                continue

            named = row['algorithm_named'].strip()
            canonical = named.lower().replace('-', '').replace('_', '').replace(' ', '')
            if canonical and canonical not in HASH_FUNCTIONS:
                raise ValueError(f'Unsupported named algorithm at CSV line {reader.line_num}: {named}')
            tasks.append(Task(
                digest, row['original_tweet_author'], row['date'], row['original_tweet_text'],
                named, row['reveal_scheduled'],
            ))
    return tasks, excluded

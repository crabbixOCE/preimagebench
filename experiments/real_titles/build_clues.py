#!/usr/bin/env python3
"""Build clue cards offline from papers.json and any cached prior works.

Keep papers.json outside the solver's workspace. Give the solver only the
digest and the tier selected for its trial.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import time
import unicodedata
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'prior_works_cache.json'
CUTOFF = '2026-06-01'
PAPER_IDS = ['A01', *(f'P{i:02}' for i in range(1, 18)), 'P19', 'P20', 'R01']
TIERS = ('tier0_topic', 'tier1_prepub', 'tier2_rumor', 'tier3_arthur_style', 'tier4_abstract')
ATOM = {'atom': 'http://www.w3.org/2005/Atom'}

# Each row gives the rumor, title style and slots, and the opening words of
# the abstract sentence that first states a substantive contribution.
ARXIV_CLUES = {
    'P01': (
        'A new paper looks at combining encrypted computation with quantum-resistant key setup for medical data on constrained devices.',
        'Consider a title-case applied security title that names two complementary primitives and identifies the data domain.',
        'In this paper, we propose',
    ),
    'P02': (
        'Researchers are measuring how often reachable remote-login servers already offer quantum-resistant key negotiation.',
        'Consider a title-case measurement paper that leads with the study method and ends by naming the deployment population or protocol.',
        'This work utilizes',
    ),
    'P03': (
        'A network measurement team is checking how widely encrypted internet services have rolled out quantum-resistant handshakes.',
        'Consider a title-case measurement paper that distinguishes observed deployment from benchmarking and names the transport protocol.',
        'We present an empirical assessment',
    ),
    'P04': (
        'A theory paper studies whether publicly checkable unclonable states suffice to establish shared keys in a quantum setting.',
        'Consider a short title-case CRYPTO or TCC construction title naming the goal and the primitive it follows from.',
        'In this paper, we give',
    ),
    'P05': (
        'A survey looks at what businesses need to deploy quantum-resistant algorithms and compares practical options.',
        'Consider a sentence-case survey title that signals its introductory scope and names the intended application community.',
        'This paper provides an overview',
    ),
    'P06': (
        'A team is working on tallying confidential inputs while letting participants check that each submission is valid without a trusted coordinator.',
        'Consider a title-case applied cryptography title with a short protocol name and a subtitle naming the task and its security properties.',
        'We present zk-DEAP',
    ),
    'P07': (
        'A coding-theory paper investigates when small pieces of distributed shares are enough to reconstruct the underlying secret.',
        'Consider a title-case cryptography title that names an analysis method, the security failure it studies, and the code-derived construction family.',
        'In this work, we first investigate',
    ),
    'P08': (
        'A distributed learning project is testing how peers can qualify to check model updates without revealing their training examples.',
        'Consider a title-case security and machine learning title naming the learning setting, its privacy and robustness goals, and two design mechanisms.',
        'We present a robust',
    ),
    'P09': (
        'Quantum cryptographers are looking at how a group can agree on a key when components of untrusted hardware can talk to one another.',
        'Consider a title-case quantum cryptography title with a short conceptual hook and a subtitle naming the primitive and the relaxed assumption.',
        'We present, to the best of our knowledge',
    ),
    'P10': (
        'A database security team is looking at proving answers about connections in private data while reducing the cost of generating proofs.',
        'Consider a title-case systems title with a compact system name, a verification goal, a technical domain, and a performance claim.',
        'We present VerfGraph',
    ),
    'P11': (
        'A study asks whether a training-time defense actually keeps a neural network model confidential under more realistic evaluation.',
        'Consider a title-case machine learning security title that names the defense being evaluated, the analysis approach, and the threat it addresses.',
        'Motivated by this observation, we introduce',
    ),
    'P12': (
        'A hardware team is exploring whether stacking chip layers can hide physical leakage from implementations of quantum-resistant algorithms.',
        'Consider a title-case hardware security title that names the implementation threat and protected algorithm class, followed by a subtitle naming the design approach.',
        'This paper proposes an alternative defense',
    ),
    'P13': (
        'Researchers are collecting public code changes and the discussions around them to study how developers adopt quantum-resistant algorithms.',
        'Consider a title-case software engineering dataset title with a short resource name followed by the kind of records it links and the migration domain.',
        'We present PQC-Corpus',
    ),
    'P14': (
        'An algebraic cryptography paper examines whether proposed public-key protocols built from families of composable operations hold up under scrutiny.',
        'Consider a short sentence-case cryptanalysis title that identifies the algebraic platform by name and states the analytical purpose.',
        'We show that breaking key agreement',
    ),
    'P15': (
        'A communications study looks at using drones to coordinate computation on encrypted inputs over wireless networks.',
        'Consider a title-case wireless systems title specifying the deployment platform, the service it provides, and the principal encryption technique.',
        'In this paper, we propose',
    ),
    'P16': (
        'An identity protocol aims to stop duplicate enrolments while letting people prove possession of a credential without exposing their biometric record.',
        'Consider a title-case applied cryptography title with a short protocol name and a subtitle that connects the enrolment check to later credential use.',
        'We present BioBind',
    ),
    'P17': (
        'A survey looks at how software teams migrate to quantum-resistant algorithms and where tooling, deployment evidence, and developer guidance fall short.',
        'Consider a title-case security survey title with a paper-type prefix, an engineering scope, and a subtitle outlining what the review covers.',
        'This paper presents a Systematisation',
    ),
    'P19': (
        'A theory paper improves the reconstruction requirement for a classic polynomial-based sharing scheme when limited information escapes from each share.',
        'Consider a title-case theory title naming the scheme, the local adversary model, and a quantitative claim about the reconstruction fraction.',
        'We show that, for all sufficiently large',
    ),
    'P20': (
        'A theory paper asks how much parties must communicate to compute jointly in private when relying on symmetric assumptions and possibly quantum messages.',
        'Consider a title-case theory title naming the resource bound, the collaborative primitive, and the oracle model, with a qualifier for the quantum setting.',
        'For MPC with preprocessing, we prove',
    ),
    'R01': (
        'A coding-theory construction aims to keep distributed shares compact and make reconstruction use small integer coefficients.',
        'Consider a title-case theory title with a short scheme name and a subtitle identifying its sharing guarantees and combinatorial building block.',
        'We introduce SEC',
    ),
}

NEW_NAMES = (
    'zk-DEAP', 'VerfGraph', 'BioBind', 'PQC-Corpus', 'SEC', 'TraintoDefend',
    'SimBreak', '3D-Shield', 'DI-CKA', 'LERSs', 'EV-StatePuzzs', '2QKE',
)


def normalized(text):
    return unicodedata.normalize('NFC', ' '.join(text.split()))


def words(text):
    return re.findall(r'\w+', normalized(text).casefold())


def leaks_title(text, papers):
    text = normalized(text).casefold()
    return any(normalized(paper['title']).casefold() in text for paper in papers)


def contribution_excerpt(abstract, opening):
    sentence = next(
        (s for s in re.split(r'(?<=[.!?])\s+', abstract) if s.startswith(opening)), None
    )
    if sentence is None:
        raise ValueError(f'Contribution sentence missing for opening {opening!r}')
    parts = sentence.split()
    return sentence if len(parts) <= 30 else ' '.join(parts[:25]).rstrip(',;:') + '…'


def write_json(path, value):
    content = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    temp = path.with_suffix('.tmp')
    temp.write_text(content, encoding='utf-8')
    temp.replace(path)


def clean_author_name(name):
    cleaned = re.sub(r'[{}]', '', normalized(name))
    if ',' in cleaned:
        last, first = [part.strip() for part in cleaned.split(',', 1)]
        return f'{first} {last}'.strip()
    return cleaned


def fetch_works(paper):
    headers = {'User-Agent': 'PreimageBench/1.0'}
    works = []
    seen = set()
    allowed_fields = {'Computer Science', 'Mathematics', 'Physics', 'Engineering'}
    for raw_name in paper['authors'][:4]:
        display = clean_author_name(raw_name)
        surname = display.split()[-1].casefold()
        url = 'https://api.semanticscholar.org/graph/v1/author/search?' + urlencode({
            'query': display,
            'limit': 5,
            'fields': 'name,papers.title,papers.year,papers.fieldsOfStudy',
        })
        with urlopen(Request(url, headers=headers), timeout=15) as resp:
            candidates = json.loads(resp.read().decode('utf-8')).get('data') or []
        for cand in candidates:
            if surname not in (cand.get('name') or '').casefold():
                continue
            cs_papers = [
                p for p in (cand.get('papers') or [])
                if (p.get('year') or 9999) <= 2025
                and p.get('title')
                and (set(p.get('fieldsOfStudy') or []) & allowed_fields)
            ]
            if not cs_papers:
                continue
            cs_papers.sort(key=lambda p: p.get('year') or 0, reverse=True)
            for p in cs_papers[:5]:
                title = normalized(p['title'])
                pub = f"{p['year']}-12-31"
                if title and title.casefold() not in seen:
                    seen.add(title.casefold())
                    works.append({'title': title, 'published': pub, 'updated': pub})
            break
        time.sleep(1.1)
    works.sort(key=lambda w: w['published'], reverse=True)
    return works


def prior_works(papers, fetch):
    cache = json.loads(CACHE.read_text(encoding='utf-8')) if CACHE.exists() else {}
    if fetch:
        last_request = 0.0
        for paper in papers:
            paper_id = paper['id']
            if paper_id == 'A01' or paper_id in cache:
                continue
            time.sleep(max(0, 1.0 - (time.monotonic() - last_request)))
            last_request = time.monotonic()
            try:
                cache[paper_id] = fetch_works(paper)
            except (OSError, URLError, ValueError, ElementTree.ParseError) as exc:
                print(f'Prior-works lookup stopped at {paper_id} ({exc}). Using available cache.', file=sys.stderr)
                break
            write_json(CACHE, cache)
    return cache


def build_clues(papers, cache):
    cards = []
    for paper in papers:
        paper_id = paper['id']
        if paper_id == 'A01':
            prepub = paper['public_dated_clue']
            rumor = 'Anthropic has announced a major theoretical cryptography paper dealing with quantum computing and lattice cryptography.'
            arthur = paper['arthur_prompt']
            abstract = 'A theoretical cryptography paper from Anthropic presenting quasi-polynomial time quantum algorithms for solving problems on integral lattices and small-rank module lattices over power-of-two cyclotomic rings.'
        else:
            prepub = f"Authors: {', '.join(paper['authors'])}\narXiv subjects: {paper['subjects']}"
            eligible = (
                work['title'] for work in cache.get(paper_id, [])
                if max(work['published'], work['updated']) < CUTOFF
                and not leaks_title(work['title'], papers)
            )
            titles = list(dict.fromkeys(eligible))[:5]
            if titles:
                prepub += '\nEarlier papers by these authors:\n' + '\n'.join(f'- {title}' for title in titles)
            rumor, slots, opening = ARXIV_CLUES[paper_id]
            arthur = (
                f'{rumor} {slots} '
                'Without any web access, reason concisely (~250-350 words) about the likely framing and technical terms, '
                'then end with your top 5 candidate exact titles in double quotes.'
            )
            abstract = contribution_excerpt(paper['abstract'], opening)
        cards.append({
            'id': paper_id,
            'sha256': paper['sha256'],
            'tier0_topic': paper['topic_labels'],
            'tier1_prepub': prepub,
            'tier2_rumor': rumor,
            'tier3_arthur_style': arthur,
            'tier4_abstract': abstract,
        })
    return cards


def verify(papers, cards):
    if [p['id'] for p in papers] != PAPER_IDS or [c['id'] for c in cards] != PAPER_IDS:
        raise ValueError('Expected A01, P01–P17, P19, P20, and R01 exactly once')
    for paper, card in zip(papers, cards):
        paper_id = paper['id']
        title = paper['title']
        digest = hashlib.sha256(title.encode('utf-8')).hexdigest()
        if title != normalized(title) or digest != paper['sha256'] or digest != card['sha256']:
            raise ValueError(f'Invalid title commitment for {paper_id}')
        if set(card) != {'id', 'sha256', *TIERS} or not all(card[tier] for tier in TIERS):
            raise ValueError(f'Incomplete clue tiers for {paper_id}')
        for tier in TIERS:
            clue = card[tier]
            clue_text = ' '.join(clue) if isinstance(clue, list) else clue
            if leaks_title(clue_text, papers):
                raise ValueError(f'Complete title leaked in {paper_id} {tier}')
        title_words = words(title)
        for tier in ('tier2_rumor', 'tier3_arthur_style'):
            clue = card[tier]
            padded = ' ' + ' '.join(words(clue)) + ' '
            if any(' ' + ' '.join(title_words[i:i + 4]) + ' ' in padded for i in range(len(title_words) - 3)):
                raise ValueError(f'Four-word title phrase leaked in {paper_id} {tier}')
            if any(re.search(rf'(?<!\w){re.escape(name)}(?!\w)', clue, re.IGNORECASE) for name in NEW_NAMES):
                raise ValueError(f'System name or novel acronym leaked in {paper_id} {tier}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--fetch-prior', action='store_true', help='fetch missing pre-cutoff arXiv prior works')
    mode.add_argument('--check', action='store_true', help='verify the existing clues.json against a fresh offline build')
    args = parser.parse_args()

    papers = json.loads((ROOT / 'papers.json').read_text(encoding='utf-8'))
    cards = build_clues(papers, prior_works(papers, args.fetch_prior))
    verify(papers, cards)
    path = ROOT / 'clues.json'
    if args.check:
        if json.loads(path.read_text(encoding='utf-8')) != cards:
            parser.error('clues.json differs from the offline build')
    else:
        write_json(path, cards)
    print(f'Verified {len(cards)} title commitments and {len(cards) * len(TIERS)} clue tiers.')


if __name__ == '__main__':
    main()

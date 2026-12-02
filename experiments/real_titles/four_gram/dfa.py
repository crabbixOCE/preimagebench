"""Interpolated Witten–Bell scoring and Arthur's compact DFA representation."""
import math
import re
import struct
from collections import Counter, defaultdict

TOKEN_RE = re.compile(r" ?[A-Za-z]+|-[A-Za-z]+| ?[0-9]+|[\s\S]")
BOS1, BOS2, BOS3, STOP = "<BOS1>", "<BOS2>", "<BOS3>", "<STOP>"
START = (BOS3, BOS2, BOS1)
Q8_SCALE = 256


def tokenize(title):
    tokens = TOKEN_RE.findall(title)
    assert ''.join(tokens) == title
    return tokens


def q8(probability):
    return min(65535, max(0, round(-math.log2(probability) * Q8_SCALE))) if probability else 65535


class DFA:
    def __init__(self, titles):
        # Arthur's compiler has its own 20-character filter after corpus cleanup.
        self.titles = list(dict.fromkeys(line.strip() for line in titles if len(line.strip()) >= 20))
        if not self.titles:
            raise ValueError('No training titles of at least 20 characters')
        self.counts = defaultdict(Counter)
        for title in self.titles:
            history = START
            for token in [*tokenize(title), STOP]:
                for order in range(4):
                    self.counts[history[3 - order:]][token] += 1
                history = (*history[1:], token)

        self.stats = {history: (sum(counts.values()), len(counts))
                      for history, counts in self.counts.items()}
        self.unigram_total = self.stats[()][0]
        self.vocab = sorted(self.counts[()].keys() - {STOP})
        self.token_ids = {token: index for index, token in enumerate(self.vocab)}
        self.states = [START, (), *sorted(self.counts.keys() - {START, ()}, key=lambda h: (len(h), h))]
        self.indices = {history: index for index, history in enumerate(self.states)}
        self.unigram_q8 = {token: q8(self.probability((), token)) for token in self.vocab}
        self.backoff_q8 = {history: self.quantized_backoff(history) for history in self.states}

    def suffixes(self, history):
        for order in range(1, len(history) + 1):
            suffix = history[-order:]
            if suffix in self.stats:
                yield suffix

    def probability(self, history, token):
        probability = self.counts[()][token] / self.unigram_total
        for suffix in self.suffixes(history):
            total, types = self.stats[suffix]
            probability = (self.counts[suffix][token] + types * probability) / (total + types)
        return probability

    def quantized_backoff(self, history):
        alpha = 1.0
        for suffix in self.suffixes(history):
            total, types = self.stats[suffix]
            alpha *= types / (total + types)
        return q8(alpha)

    def advance(self, history, token):
        suffix = (*history, token)[-3:]
        while suffix not in self.indices:
            suffix = suffix[1:]
        return suffix

    def seen(self, history):
        return self.counts.get(history[-1:], {}) if history else {}

    def score(self, title):
        tokens = tokenize(title)
        oov = [{'position': index, 'token': token, 'wb_bits': 'INF', 'q8_bits': 'INF'}
               for index, token in enumerate(tokens, 1) if token not in self.token_ids]
        if oov:
            return {'oov_tokens': [row['token'] for row in oov], 'wb_bits': 'INF',
                    'q8_bits': 'INF', 'direct_round_q8_bits': 'INF', 'top_tokens': oov}

        history = START
        steps = []
        for index, token in enumerate([*tokens, STOP], 1):
            probability = self.probability(history, token)
            direct = q8(probability)
            compiled = direct
            if token != STOP and token not in self.seen(history):
                compiled = self.unigram_q8[token] + self.backoff_q8[history]
            steps.append({'position': index, 'token': token, 'wb_bits': -math.log2(probability),
                          'q8_bits': compiled / Q8_SCALE, 'direct_round_q8_bits': direct / Q8_SCALE})
            history = self.advance(history, token)
        return {'oov_tokens': [], 'wb_bits': sum(step['wb_bits'] for step in steps),
                'q8_bits': sum(step['q8_bits'] for step in steps),
                'direct_round_q8_bits': sum(step['direct_round_q8_bits'] for step in steps),
                'top_tokens': sorted(steps, key=lambda step: -step['wb_bits'])[:5],
                'token_costs': steps}

    def compile(self, output):
        vocab_size = len(self.vocab)
        if len(self.states) >= 65535:
            raise ValueError('Arthur’s uint16 DFA state limit exceeded')
        unigrams = sorted((self.unigram_q8[token], self.token_ids[token],
                           self.indices[self.advance((), token)]) for token in self.vocab)
        ranks = {token_id: index for index, (_, token_id, _) in enumerate(unigrams)}
        bitmap_words = (vocab_size + 31) // 32
        singles = sorted(history for history in self.counts if len(history) == 1)
        bitmap_index = {history: index for index, history in enumerate(singles, 1)}
        bitmaps = [[0] * bitmap_words]
        for history in singles:
            bitmap = [0] * bitmap_words
            for token in self.counts[history].keys() - {STOP}:
                rank = ranks[self.token_ids[token]]
                bitmap[rank // 32] |= 1 << (rank % 32)
            bitmaps.append(bitmap)

        states, edges = bytearray(), bytearray()
        edge_count = 0
        for history in self.states:
            outgoing = sorted((q8(self.probability(history, token)), self.token_ids[token],
                               self.indices[self.advance(history, token)])
                              for token in self.seen(history).keys() - {STOP})
            states.extend(struct.pack('<HHHHI', q8(self.probability(history, STOP)),
                                      self.backoff_q8[history], bitmap_index.get(history[-1:], 0),
                                      len(outgoing), edge_count))
            for cost, token_id, successor in outgoing:
                edges.extend(struct.pack('<HHHH', cost, token_id, successor, 0))
            edge_count += len(outgoing)

        with output.open('wb') as binary:
            binary.write(struct.pack('<8I', 0x34474446, vocab_size, len(self.states), edge_count,
                                     len(bitmaps), bitmap_words, Q8_SCALE, 0))
            for token in self.vocab:
                encoded = token.encode('utf-8')
                if len(encoded) >= 64:
                    raise ValueError('Arthur’s 63-byte token limit exceeded')
                binary.write(struct.pack('<B', len(encoded)) + encoded)
            for cost, token_id, successor in unigrams:
                binary.write(struct.pack('<HHHH', cost, token_id, successor, 0))
            for bitmap in bitmaps:
                binary.write(struct.pack(f'<{bitmap_words}I', *bitmap))
            binary.write(states)
            binary.write(edges)

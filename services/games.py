from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple


PHONEME_PAIRS: List[Tuple[str, str]] = [
    ("b", "p"), ("d", "t"), ("g", "k"), ("m", "n"), ("f", "v"), ("s", "z"),
]

SIMPLE_WORDS = [
    "cat", "dog", "map", "tap", "bag", "fog", "sun", "zip", "van", "kid", "pan", "nap",
]


def make_phoneme_choices() -> Tuple[str, List[str]]:
    target, confuser = random.choice(PHONEME_PAIRS)
    options = [target, confuser]
    random.shuffle(options)
    return target, options


def scramble_word(word: str) -> str:
    if len(word) < 3:
        return word
    mid = list(word[1:-1])
    random.shuffle(mid)
    return word[0] + "".join(mid) + word[-1]


def generate_scramble_round() -> Tuple[str, str]:
    word = random.choice(SIMPLE_WORDS)
    return word, scramble_word(word)


def make_matching_pairs(n: int = 4) -> List[Tuple[str, str]]:
    choices = random.sample(SIMPLE_WORDS, k=min(n, len(SIMPLE_WORDS)))
    pairs = [(w, w) for w in choices]
    random.shuffle(pairs)
    return pairs






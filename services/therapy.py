from __future__ import annotations

import random
from typing import List, Tuple


# Orton-Gillingham structured sequence
OG_SEQUENCE = [
    ("a", "/a/", "apple"), ("t", "/t/", "top"), ("s", "/s/", "sun"),
    ("m", "/m/", "map"), ("c", "/k/", "cat"), ("f", "/f/", "fan"),
    ("d", "/d/", "dog"), ("g", "/g/", "go"), ("h", "/h/", "hat"),
    ("l", "/l/", "log"), ("n", "/n/", "net"), ("p", "/p/", "pan"),
    ("r", "/r/", "rat"), ("b", "/b/", "bat"), ("j", "/j/", "jam"),
    ("k", "/k/", "kit"), ("v", "/v/", "van"), ("w", "/w/", "web"),
    ("x", "/ks/", "box"), ("y", "/y/", "yes"), ("z", "/z/", "zip"),
]

PHONO_DRILLS: List[str] = [
    "Say the sounds: b-a-t",
    "Blend: s-u-n",
    "Segment: map (m-a-p)",
    "Rhymes with: cat",
    "Onset-rime: c-at",
]

RAPID_NAMING_ITEMS: List[str] = [
    "red", "blue", "green", "yellow", "cat", "dog", "cup", "sun",
]

# OG Multi-sensory activities
OG_ACTIVITIES = [
    ("Visual", "Trace the letter while saying the sound"),
    ("Auditory", "Listen and repeat the sound"),
    ("Kinesthetic", "Write the letter in sand/air while saying it"),
    ("Tactile", "Feel and trace raised letters"),
]


def next_phono_drill(idx: int) -> str:
    return PHONO_DRILLS[idx % len(PHONO_DRILLS)]


def ran_sequence(length: int = 8) -> List[str]:
    seq = []
    i = 0
    while len(seq) < length:
        seq.append(RAPID_NAMING_ITEMS[i % len(RAPID_NAMING_ITEMS)])
        i += 1
    return seq


def get_og_letter_sequence(level: int = 0) -> Tuple[str, str, str]:
    """Get Orton-Gillingham letter, sound, and keyword."""
    idx = level % len(OG_SEQUENCE)
    return OG_SEQUENCE[idx]


def get_og_activity() -> Tuple[str, str]:
    """Get a random OG multi-sensory activity."""
    return random.choice(OG_ACTIVITIES)


def get_phoneme_for_sound(letter: str) -> str:
    """Get phoneme representation for a letter."""
    for l, p, _ in OG_SEQUENCE:
        if l.lower() == letter.lower():
            return p
    return f"/{letter.lower()}/"





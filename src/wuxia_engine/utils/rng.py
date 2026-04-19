"""결정성을 위한 시드 RNG (plan.md §1-2)."""

from __future__ import annotations

import random
import threading


class SeededRNG:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._rand = random.Random(seed)
        self._lock = threading.Lock()

    def random(self) -> float:
        with self._lock:
            return self._rand.random()

    def randint(self, a: int, b: int) -> int:
        with self._lock:
            return self._rand.randint(a, b)

    def choice(self, seq):
        with self._lock:
            return self._rand.choice(seq)


_default: SeededRNG | None = None


def get_rng(seed: int | None = None) -> SeededRNG:
    global _default
    if seed is not None or _default is None:
        _default = SeededRNG(seed if seed is not None else 20251231)
    return _default

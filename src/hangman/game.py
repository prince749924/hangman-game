
from __future__ import annotations
import string
from typing import Set, Tuple

ALPHABET = set(string.ascii_lowercase)

def _normalize_answer(answer: str) -> str:
    return (answer or "").strip()

class HangmanGame:
    def __init__(self, answer: str, max_lives: int = 6):
        if not answer or not isinstance(answer, str):
            raise ValueError("answer must be a non-empty string")
        if max_lives < 1:
            raise ValueError("max_lives must be >= 1")
        self.original_answer = answer
        self.answer = _normalize_answer(answer).lower()
        self.max_lives = max_lives
        self.lives = max_lives
        self.guessed: Set[str] = set()
        self._mask = ["_" if ch in ALPHABET else ch for ch in self.answer]

    @property
    def masked(self) -> str:
        return "".join(self._mask)

    def is_won(self) -> bool:
        return "_" not in self._mask

    def is_lost(self) -> bool:
        return self.lives <= 0 and not self.is_won()

    def remaining_unique_letters(self) -> Set[str]:
        return set(ch for ch in self.answer if ch in ALPHABET) - self.guessed

    def guess(self, letter: str) -> Tuple[bool, int]:
        if not letter or not isinstance(letter, str):
            raise ValueError("letter must be a non-empty string")
        letter = letter.lower()
        if len(letter) != 1 or letter not in ALPHABET:
            raise ValueError("letter must be a single alphabetic character a-z")
        if letter in self.guessed:
            return (letter in self.answer, 0)
        self.guessed.add(letter)
        if letter in self.answer:
            revealed = 0
            for i, ch in enumerate(self.answer):
                if ch == letter and self._mask[i] == "_":
                    self._mask[i] = letter
                    revealed += 1
            return (True, revealed)
        else:
            self.lives -= 1
            return (False, 0)

    def apply_timeout_penalty(self) -> None:
        if not self.is_won():
            self.lives -= 1

    def reveal_answer(self) -> str:
        return self.original_answer

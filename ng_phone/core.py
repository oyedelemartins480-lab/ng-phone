"""Parsing and formatting. Everything hangs off one normalised form: 10 digits."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .prefixes import PREFIXES

_SEPARATORS = re.compile(r"[\s().\-]+")
_NATIONAL = re.compile(r"(?:70|80|81|90|91)\d{8}")
_CANDIDATE = re.compile(r"(?<![\d+])(?:\+?234[\s.-]?\(?0?\)?|0)[789][01](?:[\s.-]?\d){8}(?!\d)")


class InvalidNumber(ValueError):
    """The input is not a Nigerian mobile number. The message says why."""


@dataclass(frozen=True)
class PhoneNumber:
    """A valid number. `national` is the 10 digits after 0 or +234."""

    national: str

    @property
    def e164(self) -> str:
        return f"+234{self.national}"

    @property
    def local(self) -> str:
        return f"0{self.national}"

    @property
    def pretty(self) -> str:
        n = self.local
        return f"{n[:4]} {n[4:7]} {n[7:]}"

    @property
    def masked(self) -> str:
        """Safe for logs and receipts: 0803***4567."""
        return f"{self.local[:4]}***{self.local[-4:]}"

    @property
    def network(self) -> str | None:
        """Operator the prefix was allocated to, not necessarily today's network."""
        return PREFIXES.get(self.national[:4]) or PREFIXES.get(self.national[:3])

    def __str__(self) -> str:
        return self.e164


def parse(raw: str) -> PhoneNumber:
    """Turn any common way of writing a number into a PhoneNumber."""
    digits = _SEPARATORS.sub("", raw)
    if digits.startswith("+") and not digits.startswith("+234"):
        raise InvalidNumber("country code is not +234")
    digits = digits.removeprefix("+")
    if digits and not (digits.isascii() and digits.isdigit()):
        raise InvalidNumber("contains characters that are not digits")

    if digits.startswith("234") and len(digits) > 11:
        digits = digits[3:]
    if digits.startswith("0"):  # also covers the common "+234 (0)803..." habit
        digits = digits[1:]

    if len(digits) != 10:
        raise InvalidNumber(f"expected 10 digits after 0 or +234, got {len(digits)}")
    if not _NATIONAL.fullmatch(digits):
        raise InvalidNumber(f"0{digits[:2]} is not a mobile range")
    return PhoneNumber(digits)


def is_valid(raw: str) -> bool:
    try:
        parse(raw)
    except InvalidNumber:
        return False
    return True


def find_all(text: str) -> list[PhoneNumber]:
    """Pull every distinct number out of free text, in order of appearance."""
    found = {}
    for match in _CANDIDATE.finditer(text):
        try:
            number = parse(match.group())
        except InvalidNumber:
            continue
        found.setdefault(number.national, number)
    return list(found.values())

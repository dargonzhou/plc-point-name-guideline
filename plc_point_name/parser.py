"""Parse a PLC point-name string into its constituent fields."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

# General pattern:  AABBCDDEE_FFF_GGG
# Short pattern:    AABBCDDEE_GGG  (lighting / pump-room)
#
# AA   – tunnel code      (2 chars, alpha)
# BB   – category code    (2 chars, alpha)
# C    – direction code   (1 char, L|R)
# DD   – device code      (2 chars, digits)
# EE   – group code       (2 chars, digits)
# FFF  – device name      (variable length, alphanumeric)
# GGG  – data-point code  (variable length, alpha)

_GENERAL_RE = re.compile(
    r"^(?P<tunnel>[A-Z]{2})"
    r"(?P<category>[A-Z]{2})"
    r"(?P<direction>[LR])"
    r"(?P<device>\d{2})"
    r"(?P<group>\d{2})"
    r"_(?P<device_name>[A-Za-z0-9]+)"
    r"_(?P<data_point>[A-Za-z][A-Za-z0-9]*)$"
)

_SHORT_RE = re.compile(
    r"^(?P<tunnel>[A-Z]{2})"
    r"(?P<category>[A-Z]{2})"
    r"(?P<direction>[LR])"
    r"(?P<device>\d{2})"
    r"(?P<group>\d{2})"
    r"_(?P<data_point>[A-Za-z][A-Za-z0-9]*)$"
)


@dataclass(frozen=True)
class PointName:
    """Parsed representation of a PLC point name."""

    tunnel: str
    category: str
    direction: str
    device: str
    group: str
    device_name: Optional[str]
    data_point: str

    @property
    def prefix(self) -> str:
        """Return the fixed-length prefix ``AABBCDDEE``."""
        return f"{self.tunnel}{self.category}{self.direction}{self.device}{self.group}"

    def __str__(self) -> str:
        if self.device_name:
            return f"{self.prefix}_{self.device_name}_{self.data_point}"
        return f"{self.prefix}_{self.data_point}"


class ParseError(Exception):
    """Raised when a point-name string cannot be parsed."""


def parse_point_name(name: str) -> PointName:
    """Parse *name* into a :class:`PointName`.

    Tries the general (3-segment) pattern first, then the short (2-segment)
    pattern used by lighting and pump-room points.

    Raises :class:`ParseError` if the string does not match either pattern.
    """
    m = _GENERAL_RE.match(name)
    if m:
        return PointName(
            tunnel=m.group("tunnel"),
            category=m.group("category"),
            direction=m.group("direction"),
            device=m.group("device"),
            group=m.group("group"),
            device_name=m.group("device_name"),
            data_point=m.group("data_point"),
        )

    m = _SHORT_RE.match(name)
    if m:
        return PointName(
            tunnel=m.group("tunnel"),
            category=m.group("category"),
            direction=m.group("direction"),
            device=m.group("device"),
            group=m.group("group"),
            device_name=None,
            data_point=m.group("data_point"),
        )

    raise ParseError(f"Cannot parse point name: {name!r}")

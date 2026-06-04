"""Validate a parsed PLC point name against the specification."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from plc_point_name.constants import (
    CATEGORY_CODES,
    CATEGORY_DEVICE_MAP,
    DATA_POINTS,
    DEVICE_CODES,
    DIRECTION_CODES,
    TUNNEL_CODES,
)
from plc_point_name.parser import ParseError, PointName, parse_point_name


@dataclass
class ValidationResult:
    """Collects all validation errors (if any) for a point name."""

    errors: List[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0

    def add(self, msg: str) -> None:
        self.errors.append(msg)


def validate_point_name(
    name: str,
    *,
    parsed: Optional[PointName] = None,
) -> ValidationResult:
    """Validate a point-name string (or an already-parsed :class:`PointName`).

    Returns a :class:`ValidationResult` that lists every violation found.
    """
    result = ValidationResult()

    if parsed is None:
        try:
            parsed = parse_point_name(name)
        except ParseError as exc:
            result.add(str(exc))
            return result

    # --- tunnel code ---
    if parsed.tunnel not in TUNNEL_CODES:
        result.add(
            f"Unknown tunnel code: {parsed.tunnel!r}. "
            f"Valid codes: {sorted(TUNNEL_CODES)}"
        )

    # --- category code ---
    if parsed.category not in CATEGORY_CODES:
        result.add(
            f"Unknown category code: {parsed.category!r}. "
            f"Valid codes: {sorted(CATEGORY_CODES)}"
        )

    # --- direction ---
    if parsed.direction not in DIRECTION_CODES:
        result.add(
            f"Unknown direction code: {parsed.direction!r}. "
            f"Valid codes: {sorted(DIRECTION_CODES)}"
        )

    # --- device code ---
    if parsed.device not in DEVICE_CODES:
        result.add(
            f"Unknown device code: {parsed.device!r}. "
            f"Valid codes: {sorted(DEVICE_CODES)}"
        )

    # --- category ↔ device consistency ---
    if parsed.category in CATEGORY_DEVICE_MAP and parsed.device in DEVICE_CODES:
        allowed = CATEGORY_DEVICE_MAP[parsed.category]
        if parsed.device not in allowed:
            result.add(
                f"Device code {parsed.device!r} is not valid for "
                f"category {parsed.category!r}. "
                f"Allowed device codes: {allowed}"
            )

    # --- data-point code ---
    if parsed.device in DATA_POINTS:
        valid_dp = DATA_POINTS[parsed.device]
        if parsed.data_point not in valid_dp:
            result.add(
                f"Unknown data-point code {parsed.data_point!r} for "
                f"device type {parsed.device!r}. "
                f"Valid codes: {sorted(valid_dp)}"
            )

    return result

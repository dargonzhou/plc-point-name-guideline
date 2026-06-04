"""PLC point name parser, validator, and builder.

Encodes the naming convention AABBCDDEE_FFF_GGG (general) or
AABBCDDEE_GGG (lighting/pump) into reusable utilities.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional

from utils.constants import (
    CATEGORY_CODES,
    CATEGORY_DEVICE_MAP,
    DEVICE_CODES,
    DEVICE_DATA_POINTS,
    DEVICE_GROUPS,
    DIRECTION_CODES,
    TUNNEL_CODES,
)

# General pattern: AABBCDDEE_FFF_GGG
# Lighting/pump pattern: AABBCDDEE_GGG
_GENERAL_PATTERN = re.compile(
    r"^([A-Z]{2})([A-Z]{2})([LR])(\d{2})(\d{2})_([A-Za-z0-9]+)_([A-Za-z0-9]+)$"
)
_SHORT_PATTERN = re.compile(
    r"^([A-Z]{2})([A-Z]{2})([LR])(\d{2})(\d{2})_([A-Za-z0-9]+)$"
)


@dataclass
class PointName:
    """Parsed representation of a PLC point name."""

    tunnel: str       # AA - tunnel code
    category: str     # BB - category code
    direction: str    # C  - direction
    device: str       # DD - device code
    group: str        # EE - group code
    device_name: Optional[str]  # FFF - device name (None for short form)
    data_point: str   # GGG - data point code

    @property
    def prefix(self) -> str:
        """Return the prefix part: AABBCDDEE."""
        return f"{self.tunnel}{self.category}{self.direction}{self.device}{self.group}"

    @property
    def tunnel_name(self) -> str:
        return TUNNEL_CODES.get(self.tunnel, "未知隧道")

    @property
    def category_name(self) -> str:
        return CATEGORY_CODES.get(self.category, "未知类别")

    @property
    def direction_name(self) -> str:
        return DIRECTION_CODES.get(self.direction, "未知方向")

    @property
    def device_type_name(self) -> str:
        return DEVICE_CODES.get(self.device, "未知设备")

    def to_string(self) -> str:
        """Reconstruct the full point name string."""
        if self.device_name:
            return f"{self.prefix}_{self.device_name}_{self.data_point}"
        return f"{self.prefix}_{self.data_point}"

    def __str__(self) -> str:
        return self.to_string()


def parse_point_name(name: str) -> Optional[PointName]:
    """Parse a point name string into its components.

    Returns None if the string does not match any known pattern.
    """
    match = _GENERAL_PATTERN.match(name)
    if match:
        return PointName(
            tunnel=match.group(1),
            category=match.group(2),
            direction=match.group(3),
            device=match.group(4),
            group=match.group(5),
            device_name=match.group(6),
            data_point=match.group(7),
        )

    match = _SHORT_PATTERN.match(name)
    if match:
        return PointName(
            tunnel=match.group(1),
            category=match.group(2),
            direction=match.group(3),
            device=match.group(4),
            group=match.group(5),
            device_name=None,
            data_point=match.group(6),
        )

    return None


def build_point_name(
    tunnel: str,
    category: str,
    direction: str,
    device: str,
    group: str,
    data_point: str,
    device_name: Optional[str] = None,
) -> str:
    """Build a point name string from components.

    Raises ValueError if any component is invalid.
    """
    errors = _validate_components(tunnel, category, direction, device, group, data_point)
    if errors:
        raise ValueError("; ".join(errors))

    prefix = f"{tunnel}{category}{direction}{device}{group}"
    if device_name:
        return f"{prefix}_{device_name}_{data_point}"
    return f"{prefix}_{data_point}"


def validate_point_name(name: str) -> List[str]:
    """Validate a point name and return a list of errors (empty if valid)."""
    parsed = parse_point_name(name)
    if parsed is None:
        return [f"无法解析点名格式: '{name}'"]

    return _validate_components(
        parsed.tunnel,
        parsed.category,
        parsed.direction,
        parsed.device,
        parsed.group,
        parsed.data_point,
    )


def _validate_components(
    tunnel: str,
    category: str,
    direction: str,
    device: str,
    group: str,
    data_point: str,
) -> List[str]:
    """Validate individual components against known constants."""
    errors: List[str] = []

    if tunnel not in TUNNEL_CODES:
        errors.append(f"未知隧道代码: '{tunnel}'")

    if category not in CATEGORY_CODES:
        errors.append(f"未知类别代码: '{category}'")

    if direction not in DIRECTION_CODES:
        errors.append(f"未知方向代码: '{direction}'")

    if device not in DEVICE_CODES:
        errors.append(f"未知设备代码: '{device}'")

    # Validate device belongs to category
    if category in CATEGORY_DEVICE_MAP and device not in CATEGORY_DEVICE_MAP[category]:
        errors.append(
            f"设备 '{device}' ({DEVICE_CODES.get(device, '?')}) "
            f"不属于类别 '{category}' ({CATEGORY_CODES.get(category, '?')})"
        )

    # Validate group code exists for this tunnel/category/direction
    if tunnel in DEVICE_GROUPS:
        tunnel_groups = DEVICE_GROUPS[tunnel]
        if category in tunnel_groups:
            cat_groups = tunnel_groups[category]
            if direction in cat_groups:
                valid_groups = [g[0] for g in cat_groups[direction]]
                if group not in valid_groups:
                    errors.append(
                        f"分组代码 '{group}' 不存在于 "
                        f"{TUNNEL_CODES.get(tunnel, tunnel)} "
                        f"{CATEGORY_CODES.get(category, category)} "
                        f"{DIRECTION_CODES.get(direction, direction)}"
                    )

    # Validate data point code for device type
    if device in DEVICE_DATA_POINTS:
        valid_points = [p[0] for p in DEVICE_DATA_POINTS[device]]
        if data_point not in valid_points:
            errors.append(
                f"数据点 '{data_point}' 对于设备类型 "
                f"'{device}' ({DEVICE_CODES.get(device, '?')}) 无效"
            )

    return errors

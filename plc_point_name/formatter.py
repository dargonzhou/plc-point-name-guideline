"""Build a PLC point-name string from individual components."""

from __future__ import annotations

from typing import Optional


def format_point_name(
    tunnel: str,
    category: str,
    direction: str,
    device: str,
    group: str,
    data_point: str,
    device_name: Optional[str] = None,
) -> str:
    """Construct a point-name string from its components.

    Parameters
    ----------
    tunnel:
        Two-character tunnel code (e.g. ``"JN"``).
    category:
        Two-character category code (e.g. ``"JT"``).
    direction:
        Single-character direction code (``"L"`` or ``"R"``).
    device:
        Two-digit device code (e.g. ``"21"``).
    group:
        Two-digit group code (e.g. ``"03"``).
    data_point:
        Variable-length data-point code (e.g. ``"RS"``).
    device_name:
        Optional variable-length device name (e.g. ``"ZSD30"``).
        When provided the *general* pattern ``AABBCDDEE_FFF_GGG`` is used;
        otherwise the *short* pattern ``AABBCDDEE_GGG`` is used.

    Returns
    -------
    str
        The assembled point-name string.

    Raises
    ------
    ValueError
        If any fixed-length component has the wrong length.
    """
    _validate_length(tunnel, "tunnel", 2)
    _validate_length(category, "category", 2)
    _validate_length(direction, "direction", 1)
    _validate_length(device, "device", 2)
    _validate_length(group, "group", 2)

    if not data_point:
        raise ValueError("data_point must not be empty")

    prefix = f"{tunnel}{category}{direction}{device}{group}"
    if device_name:
        return f"{prefix}_{device_name}_{data_point}"
    return f"{prefix}_{data_point}"


def _validate_length(value: str, name: str, expected: int) -> None:
    if len(value) != expected:
        raise ValueError(
            f"{name} must be exactly {expected} character(s), got {len(value)}: {value!r}"
        )

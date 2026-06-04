"""Generate markdown documentation from shared constants.

This script can regenerate the device-group markdown files and the
data-points table from the single source of truth in constants.py,
eliminating the need to maintain duplicated information by hand.

Usage:
    python -m utils.generate_docs [--check]

With --check, it prints differences without writing files.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from utils.constants import (
    CATEGORY_CODES,
    CATEGORY_DEVICE_MAP,
    DEVICE_CODES,
    DEVICE_DATA_POINTS,
    DEVICE_GROUPS,
    PUMP_HOUSE_DATA_POINTS,
    TUNNEL_CODES,
)

# Tunnel direction labels
_TUNNEL_DIRECTION_LABELS: Dict[str, Tuple[str, str]] = {
    "JN": ("西洞", "东洞"),
    "JB": ("西洞", "东洞"),
    "WS": ("北洞", "南洞"),
    "JS": ("东洞", "西洞"),
    "WL": ("东洞", "西洞"),
    "HZ": ("北洞", "南洞"),
    "SD": ("北洞", "南洞"),
}

# Category -> device code -> device name prefix mapping
_CATEGORY_PREFIX_MAP: Dict[str, Dict[str, str]] = {
    "JT": {"21": "车道指示器"},
    "PS": {"31": "雨水泵"},
    "TF": {
        "71": "耐高温排风机",
        "72": "送风机",
        "73": "排风机",
        "74": "射流风机",
        "75": "轴流风机",
    },
    "ZM": {
        "61": "基本照明",
        "62": "应急照明",
        "63": "加强照明",
    },
}


def _generate_device_group_md(tunnel_code: str) -> str:
    """Generate a device-group markdown file for a given tunnel."""
    tunnel_name = TUNNEL_CODES[tunnel_code]
    left_label, right_label = _TUNNEL_DIRECTION_LABELS[tunnel_code]
    groups = DEVICE_GROUPS.get(tunnel_code, {})

    lines: List[str] = []
    lines.append(f"# {tunnel_name}设备分组及代码\n")
    lines.append(f"`左向` 为 `{left_label}`, `右向` 为 `{right_label}`\n")

    # Build TOC
    toc_suffix_counter = 0
    toc_lines: List[str] = []
    for cat_code in ["JT", "PS", "TF", "ZM"]:
        if cat_code not in groups:
            continue
        cat_name = CATEGORY_CODES[cat_code]
        cat_groups = groups[cat_code]
        toc_lines.append(f"- [{cat_name}](#{cat_name})")
        directions_present = []
        if "L" in cat_groups:
            suffix = f"-{toc_suffix_counter}" if toc_suffix_counter > 0 else ""
            toc_lines.append(f"  - [左向](#左向{suffix})")
            directions_present.append("L")
        if "R" in cat_groups:
            r_suffix_idx = toc_suffix_counter + (1 if "L" in cat_groups else 0)
            suffix = f"-{r_suffix_idx}" if r_suffix_idx > 0 else ""
            toc_lines.append(f"  - [右向](#右向{suffix})")
            directions_present.append("R")
        toc_suffix_counter += len(directions_present)

    lines.extend(toc_lines)
    lines.append("")

    # Build sections
    for cat_code in ["JT", "PS", "TF", "ZM"]:
        if cat_code not in groups:
            # Check if we should show "暂无数据"
            if tunnel_code in ("HZ", "SD") and cat_code == "ZM":
                lines.append(f"## {CATEGORY_CODES[cat_code]}")
                lines.append("*暂无数据*")
            continue

        cat_name = CATEGORY_CODES[cat_code]
        cat_groups = groups[cat_code]
        lines.append(f"## {cat_name}")

        for direction in ["L", "R"]:
            if direction not in cat_groups:
                continue
            dir_label = "左向" if direction == "L" else "右向"
            lines.append(f"#### {dir_label}")

            # Build prefix description
            prefix_parts = _build_prefix_description(
                tunnel_code, cat_code, direction
            )
            lines.append(f"前缀: {prefix_parts}")
            lines.append("")
            lines.append("分组代码 | 分组名称")
            lines.append("--------|---------")
            for code, name in cat_groups[direction]:
                lines.append(f"`{code}` | {name}")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _build_prefix_description(
    tunnel_code: str, cat_code: str, direction: str
) -> str:
    """Build the prefix description line for a section."""
    prefix_map = _CATEGORY_PREFIX_MAP.get(cat_code, {})
    device_codes = CATEGORY_DEVICE_MAP.get(cat_code, [])

    parts: List[str] = []
    for dev_code in device_codes:
        if dev_code in prefix_map:
            dev_name = prefix_map[dev_code]
            code_str = f"{tunnel_code}{cat_code}{direction}{dev_code}"
            parts.append(f"{dev_name} `{code_str}`")

    return ", ".join(parts)


def _generate_data_points_md() -> str:
    """Generate data-points.md from shared constants."""
    lines: List[str] = []
    lines.append("# 信息点代码表\n")
    lines.append("设备类型代码 | 设备类型")
    lines.append("-- | --")

    device_section_links = {
        "21": "车道指示器",
        "31": "水泵",
        "61": "照明箱",
        "62": "照明箱",
        "63": "照明箱",
        "70": "COVI检测仪",
        "71": "耐高温排风机",
        "72": "送风机",
        "73": "排风机 / 轴流风机",
        "74": "射流风机",
        "75": "排风机 / 轴流风机",
    }

    for dev_code in ["21", "31", "61", "62", "63", "70", "71", "72", "73", "74", "75"]:
        section = device_section_links[dev_code]
        dev_name = DEVICE_CODES[dev_code]
        lines.append(f"`{dev_code}` | [{dev_name}](#{section})")

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate docs from shared constants")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check if generated docs match existing files (exit 1 if different)",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent
    device_groups_dir = project_root / "device-groups"
    differences_found = False

    for tunnel_code in DEVICE_GROUPS:
        generated = _generate_device_group_md(tunnel_code)
        file_path = device_groups_dir / f"{tunnel_code}.md"

        if args.check:
            if file_path.exists():
                existing = file_path.read_text(encoding="utf-8")
                if existing != generated:
                    print(f"DIFF: {file_path} differs from generated content")
                    differences_found = True
            else:
                print(f"MISSING: {file_path}")
                differences_found = True
        else:
            file_path.write_text(generated, encoding="utf-8")
            print(f"Generated: {file_path}")

    if args.check and differences_found:
        sys.exit(1)
    elif args.check:
        print("All generated docs match existing files.")


if __name__ == "__main__":
    main()

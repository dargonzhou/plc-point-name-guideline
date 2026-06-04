"""CLI entry point for PLC point name utilities.

Usage:
    python -m utils parse JNJTL2103_ZSD30_RS
    python -m utils validate JNJTL2103_ZSD30_RS
    python -m utils build --tunnel JN --category JT --direction L --device 21 --group 03 --name ZSD30 --point RS
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.point_name import build_point_name, parse_point_name, validate_point_name


def cmd_parse(args: argparse.Namespace) -> int:
    parsed = parse_point_name(args.name)
    if parsed is None:
        print(f"错误: 无法解析 '{args.name}'")
        return 1

    print(f"点名:     {parsed}")
    print(f"隧道:     {parsed.tunnel} ({parsed.tunnel_name})")
    print(f"类别:     {parsed.category} ({parsed.category_name})")
    print(f"方向:     {parsed.direction} ({parsed.direction_name})")
    print(f"设备类型: {parsed.device} ({parsed.device_type_name})")
    print(f"分组:     {parsed.group}")
    if parsed.device_name:
        print(f"设备名称: {parsed.device_name}")
    print(f"信息点:   {parsed.data_point}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    errors = validate_point_name(args.name)
    if not errors:
        print(f"✓ '{args.name}' 有效")
        return 0

    print(f"✗ '{args.name}' 无效:")
    for err in errors:
        print(f"  - {err}")
    return 1


def cmd_build(args: argparse.Namespace) -> int:
    try:
        name = build_point_name(
            tunnel=args.tunnel,
            category=args.category,
            direction=args.direction,
            device=args.device,
            group=args.group,
            data_point=args.point,
            device_name=args.name_field,
        )
        print(name)
        return 0
    except ValueError as e:
        print(f"错误: {e}")
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="PLC 点名工具")
    subparsers = parser.add_subparsers(dest="command")

    # parse
    p_parse = subparsers.add_parser("parse", help="解析点名")
    p_parse.add_argument("name", help="点名字符串")

    # validate
    p_validate = subparsers.add_parser("validate", help="验证点名")
    p_validate.add_argument("name", help="点名字符串")

    # build
    p_build = subparsers.add_parser("build", help="构建点名")
    p_build.add_argument("--tunnel", required=True, help="隧道代码 (AA)")
    p_build.add_argument("--category", required=True, help="类别代码 (BB)")
    p_build.add_argument("--direction", required=True, help="方向 (L/R)")
    p_build.add_argument("--device", required=True, help="设备代码 (DD)")
    p_build.add_argument("--group", required=True, help="分组代码 (EE)")
    p_build.add_argument("--point", required=True, help="信息点代码 (GGG)")
    p_build.add_argument("--name-field", default=None, help="设备名称 (FFF, optional)")

    args = parser.parse_args()

    if args.command == "parse":
        return cmd_parse(args)
    elif args.command == "validate":
        return cmd_validate(args)
    elif args.command == "build":
        return cmd_build(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())

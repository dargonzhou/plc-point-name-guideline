"""Tests for point name parsing, building, and validation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.point_name import build_point_name, parse_point_name, validate_point_name


class TestParsePointName:
    def test_general_pattern(self):
        result = parse_point_name("JNJTL2103_ZSD30_RS")
        assert result is not None
        assert result.tunnel == "JN"
        assert result.category == "JT"
        assert result.direction == "L"
        assert result.device == "21"
        assert result.group == "03"
        assert result.device_name == "ZSD30"
        assert result.data_point == "RS"

    def test_short_pattern(self):
        result = parse_point_name("JNZML6101_RO")
        assert result is not None
        assert result.tunnel == "JN"
        assert result.category == "ZM"
        assert result.direction == "L"
        assert result.device == "61"
        assert result.group == "01"
        assert result.device_name is None
        assert result.data_point == "RO"

    def test_invalid_format(self):
        assert parse_point_name("INVALID") is None
        assert parse_point_name("") is None
        assert parse_point_name("JN_JT_L_21_03") is None

    def test_to_string_roundtrip(self):
        name = "JNJTL2103_ZSD30_RS"
        parsed = parse_point_name(name)
        assert parsed is not None
        assert parsed.to_string() == name

    def test_short_to_string_roundtrip(self):
        name = "WSPSL3101_CM"
        parsed = parse_point_name(name)
        assert parsed is not None
        assert parsed.to_string() == name

    def test_properties(self):
        result = parse_point_name("JNJTL2103_ZSD30_RS")
        assert result is not None
        assert result.tunnel_name == "京广南路隧道"
        assert result.category_name == "交通系统"
        assert result.direction_name == "左向"
        assert result.device_type_name == "车道指示器"
        assert result.prefix == "JNJTL2103"


class TestBuildPointName:
    def test_general_build(self):
        name = build_point_name(
            tunnel="JN",
            category="JT",
            direction="L",
            device="21",
            group="03",
            data_point="RS",
            device_name="ZSD30",
        )
        assert name == "JNJTL2103_ZSD30_RS"

    def test_short_build(self):
        name = build_point_name(
            tunnel="WS",
            category="PS",
            direction="L",
            device="31",
            group="01",
            data_point="CM",
        )
        assert name == "WSPSL3101_CM"

    def test_invalid_tunnel_raises(self):
        try:
            build_point_name(
                tunnel="XX",
                category="JT",
                direction="L",
                device="21",
                group="01",
                data_point="RS",
            )
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "未知隧道代码" in str(e)

    def test_invalid_device_for_category_raises(self):
        try:
            build_point_name(
                tunnel="JN",
                category="JT",
                direction="L",
                device="31",  # pump device in traffic category
                group="01",
                data_point="CM",
            )
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "不属于类别" in str(e)


class TestValidatePointName:
    def test_valid_name(self):
        errors = validate_point_name("JNJTL2103_ZSD30_RS")
        assert errors == []

    def test_valid_short_name(self):
        errors = validate_point_name("JNZML6101_RO")
        assert errors == []

    def test_unknown_tunnel(self):
        errors = validate_point_name("XXJTL2101_ZSD1_RS")
        assert any("未知隧道代码" in e for e in errors)

    def test_invalid_data_point(self):
        errors = validate_point_name("JNJTL2103_ZSD30_XYZ")
        assert any("数据点" in e and "无效" in e for e in errors)

    def test_invalid_group(self):
        errors = validate_point_name("JNJTL2199_ZSD30_RS")
        assert any("分组代码" in e for e in errors)

    def test_unparseable(self):
        errors = validate_point_name("NOT_A_VALID_NAME")
        assert any("无法解析" in e for e in errors)


class TestConstants:
    def test_motor_base_shared(self):
        """耐高温排风机 and 送风机 share _MOTOR_BASE_POINTS."""
        from utils.constants import DEVICE_DATA_POINTS

        fan71 = DEVICE_DATA_POINTS["71"]
        fan72 = DEVICE_DATA_POINTS["72"]
        # 送风机 is exactly the motor base
        # 耐高温排风机 = motor base + RBE
        codes_72 = [p[0] for p in fan72]
        codes_71 = [p[0] for p in fan71]
        assert codes_72 == ["CM", "WO", "WC", "RO", "RC", "ROV"]
        assert codes_71 == ["CM", "WO", "WC", "RO", "RC", "ROV", "RBE"]

    def test_lighting_shared(self):
        """All lighting types share the same base points."""
        from utils.constants import DEVICE_DATA_POINTS

        codes_61 = [p[0] for p in DEVICE_DATA_POINTS["61"]]
        codes_62 = [p[0] for p in DEVICE_DATA_POINTS["62"]]
        codes_63 = [p[0] for p in DEVICE_DATA_POINTS["63"]]
        assert codes_61 == codes_62 == codes_63

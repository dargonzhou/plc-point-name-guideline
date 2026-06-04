"""Tests for plc_point_name.parser."""

import pytest

from plc_point_name.parser import ParseError, PointName, parse_point_name


# ── General pattern (3-segment) ───────────────────────────────────────────


class TestParseGeneralPattern:
    """AABBCDDEE_FFF_GGG – e.g. JNJTL2103_ZSD30_RS"""

    def test_example_from_readme(self):
        pn = parse_point_name("JNJTL2103_ZSD30_RS")
        assert pn.tunnel == "JN"
        assert pn.category == "JT"
        assert pn.direction == "L"
        assert pn.device == "21"
        assert pn.group == "03"
        assert pn.device_name == "ZSD30"
        assert pn.data_point == "RS"

    def test_right_direction(self):
        pn = parse_point_name("JBJTR2101_ZSD10_CM")
        assert pn.direction == "R"
        assert pn.data_point == "CM"

    def test_device_name_with_digits(self):
        pn = parse_point_name("WSTFL7401_JL01_CM")
        assert pn.device_name == "JL01"
        assert pn.device == "74"

    def test_prefix_property(self):
        pn = parse_point_name("JNJTL2103_ZSD30_RS")
        assert pn.prefix == "JNJTL2103"

    def test_str_round_trip(self):
        name = "JNJTL2103_ZSD30_RS"
        assert str(parse_point_name(name)) == name


# ── Short pattern (2-segment) ────────────────────────────────────────────


class TestParseShortPattern:
    """AABBCDDEE_GGG – e.g. JNZML6101_CM"""

    def test_lighting_point(self):
        pn = parse_point_name("JNZML6101_CM")
        assert pn.tunnel == "JN"
        assert pn.category == "ZM"
        assert pn.direction == "L"
        assert pn.device == "61"
        assert pn.group == "01"
        assert pn.device_name is None
        assert pn.data_point == "CM"

    def test_pump_point(self):
        pn = parse_point_name("WSPSL3101_RS")
        assert pn.category == "PS"
        assert pn.device == "31"
        assert pn.data_point == "RS"
        assert pn.device_name is None

    def test_str_round_trip_short(self):
        name = "JNZML6101_WO"
        assert str(parse_point_name(name)) == name

    def test_multi_char_data_point(self):
        pn = parse_point_name("JNPSL3101_ROV")
        assert pn.data_point == "ROV"

    def test_pump_room_data_point(self):
        pn = parse_point_name("JNPSL3101_CWL1")
        assert pn.data_point == "CWL1"


# ── Parse errors ──────────────────────────────────────────────────────────


class TestParseErrors:
    def test_empty_string(self):
        with pytest.raises(ParseError):
            parse_point_name("")

    def test_random_string(self):
        with pytest.raises(ParseError):
            parse_point_name("hello_world")

    def test_missing_underscore(self):
        with pytest.raises(ParseError):
            parse_point_name("JNJTL2103ZSD30RS")

    def test_lowercase_tunnel(self):
        with pytest.raises(ParseError):
            parse_point_name("jnJTL2103_ZSD30_RS")

    def test_bad_direction(self):
        with pytest.raises(ParseError):
            parse_point_name("JNJTX2103_ZSD30_RS")

    def test_non_digit_device(self):
        with pytest.raises(ParseError):
            parse_point_name("JNJTLAB03_ZSD30_RS")

    def test_too_short_prefix(self):
        with pytest.raises(ParseError):
            parse_point_name("JNJ_RS")

    def test_trailing_underscore(self):
        with pytest.raises(ParseError):
            parse_point_name("JNJTL2103_ZSD30_")

    def test_data_point_starts_with_digit(self):
        with pytest.raises(ParseError):
            parse_point_name("JNJTL2103_ZSD30_1RS")


# ── PointName dataclass ──────────────────────────────────────────────────


class TestPointNameDataclass:
    def test_frozen(self):
        pn = parse_point_name("JNJTL2103_ZSD30_RS")
        with pytest.raises(AttributeError):
            pn.tunnel = "JB"  # type: ignore[misc]

    def test_equality(self):
        a = parse_point_name("JNJTL2103_ZSD30_RS")
        b = parse_point_name("JNJTL2103_ZSD30_RS")
        assert a == b

    def test_inequality(self):
        a = parse_point_name("JNJTL2103_ZSD30_RS")
        b = parse_point_name("JNJTL2103_ZSD30_CM")
        assert a != b

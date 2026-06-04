"""Tests for plc_point_name.formatter."""

import pytest

from plc_point_name.formatter import format_point_name


# ── General pattern ───────────────────────────────────────────────────────


class TestFormatGeneral:
    def test_basic(self):
        result = format_point_name(
            tunnel="JN",
            category="JT",
            direction="L",
            device="21",
            group="03",
            data_point="RS",
            device_name="ZSD30",
        )
        assert result == "JNJTL2103_ZSD30_RS"

    def test_different_values(self):
        result = format_point_name(
            tunnel="WS",
            category="TF",
            direction="R",
            device="74",
            group="01",
            data_point="CM",
            device_name="JL01",
        )
        assert result == "WSTFR7401_JL01_CM"


# ── Short pattern ─────────────────────────────────────────────────────────


class TestFormatShort:
    def test_no_device_name(self):
        result = format_point_name(
            tunnel="JN",
            category="ZM",
            direction="L",
            device="61",
            group="01",
            data_point="CM",
        )
        assert result == "JNZML6101_CM"

    def test_explicit_none(self):
        result = format_point_name(
            tunnel="WS",
            category="PS",
            direction="L",
            device="31",
            group="01",
            data_point="RS",
            device_name=None,
        )
        assert result == "WSPSL3101_RS"


# ── Validation errors ────────────────────────────────────────────────────


class TestFormatValidation:
    def test_tunnel_too_long(self):
        with pytest.raises(ValueError, match="tunnel"):
            format_point_name(
                tunnel="JNN",
                category="JT",
                direction="L",
                device="21",
                group="03",
                data_point="RS",
            )

    def test_tunnel_too_short(self):
        with pytest.raises(ValueError, match="tunnel"):
            format_point_name(
                tunnel="J",
                category="JT",
                direction="L",
                device="21",
                group="03",
                data_point="RS",
            )

    def test_category_wrong_length(self):
        with pytest.raises(ValueError, match="category"):
            format_point_name(
                tunnel="JN",
                category="J",
                direction="L",
                device="21",
                group="03",
                data_point="RS",
            )

    def test_direction_wrong_length(self):
        with pytest.raises(ValueError, match="direction"):
            format_point_name(
                tunnel="JN",
                category="JT",
                direction="LR",
                device="21",
                group="03",
                data_point="RS",
            )

    def test_device_wrong_length(self):
        with pytest.raises(ValueError, match="device"):
            format_point_name(
                tunnel="JN",
                category="JT",
                direction="L",
                device="2",
                group="03",
                data_point="RS",
            )

    def test_group_wrong_length(self):
        with pytest.raises(ValueError, match="group"):
            format_point_name(
                tunnel="JN",
                category="JT",
                direction="L",
                device="21",
                group="3",
                data_point="RS",
            )

    def test_empty_data_point(self):
        with pytest.raises(ValueError, match="data_point"):
            format_point_name(
                tunnel="JN",
                category="JT",
                direction="L",
                device="21",
                group="03",
                data_point="",
            )


# ── Round-trip with parser ────────────────────────────────────────────────


class TestRoundTrip:
    def test_general_round_trip(self):
        from plc_point_name.parser import parse_point_name

        original = "JNJTL2103_ZSD30_RS"
        pn = parse_point_name(original)
        rebuilt = format_point_name(
            tunnel=pn.tunnel,
            category=pn.category,
            direction=pn.direction,
            device=pn.device,
            group=pn.group,
            data_point=pn.data_point,
            device_name=pn.device_name,
        )
        assert rebuilt == original

    def test_short_round_trip(self):
        from plc_point_name.parser import parse_point_name

        original = "JNZML6101_CM"
        pn = parse_point_name(original)
        rebuilt = format_point_name(
            tunnel=pn.tunnel,
            category=pn.category,
            direction=pn.direction,
            device=pn.device,
            group=pn.group,
            data_point=pn.data_point,
            device_name=pn.device_name,
        )
        assert rebuilt == original

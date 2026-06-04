"""Tests for plc_point_name.validator."""

import pytest

from plc_point_name.parser import PointName
from plc_point_name.validator import ValidationResult, validate_point_name


# ── Valid names ───────────────────────────────────────────────────────────


class TestValidNames:
    @pytest.mark.parametrize(
        "name",
        [
            "JNJTL2103_ZSD30_RS",
            "JNJTL2103_ZSD30_CM",
            "JNJTL2103_ZSD30_WS",
            "JBJTR2101_ZSD10_RS",
            "WSTFL7401_JL01_CM",
            "SDTFR7401_JL01_ROV",
        ],
    )
    def test_general_pattern_valid(self, name: str):
        result = validate_point_name(name)
        assert result.is_valid, result.errors

    @pytest.mark.parametrize(
        "name",
        [
            "JNZML6101_CM",
            "JNZML6101_WO",
            "JNZML6101_RO",
            "WSPSL3101_RS",
            "WSPSL3101_ROV",
        ],
    )
    def test_short_pattern_valid(self, name: str):
        result = validate_point_name(name)
        assert result.is_valid, result.errors


# ── Invalid tunnel code ──────────────────────────────────────────────────


class TestInvalidTunnelCode:
    def test_unknown_tunnel(self):
        result = validate_point_name("XXJTL2103_ZSD30_RS")
        assert not result.is_valid
        assert any("tunnel" in e.lower() for e in result.errors)


# ── Invalid category code ────────────────────────────────────────────────


class TestInvalidCategoryCode:
    def test_unknown_category(self):
        result = validate_point_name("JNXXL2103_ZSD30_RS")
        assert not result.is_valid
        assert any("category" in e.lower() for e in result.errors)


# ── Invalid device code ──────────────────────────────────────────────────


class TestInvalidDeviceCode:
    def test_unknown_device(self):
        result = validate_point_name("JNJTL9903_ZSD30_RS")
        assert not result.is_valid
        assert any("device code" in e.lower() for e in result.errors)


# ── Category ↔ device mismatch ───────────────────────────────────────────


class TestCategoryDeviceMismatch:
    def test_lighting_device_under_traffic(self):
        # device 61 (lighting) under category JT (traffic) → mismatch
        result = validate_point_name("JNJTL6103_ZSD30_CM")
        assert not result.is_valid
        assert any("not valid for category" in e.lower() for e in result.errors)

    def test_pump_device_under_ventilation(self):
        result = validate_point_name("JNTFL3103_PUMP1_CM")
        assert not result.is_valid


# ── Invalid data-point code ──────────────────────────────────────────────


class TestInvalidDataPoint:
    def test_unknown_data_point_for_device(self):
        # "XYZ" is not a valid data-point for device 21 (lane indicator)
        result = validate_point_name("JNJTL2103_ZSD30_XYZ")
        assert not result.is_valid
        assert any("data-point" in e.lower() for e in result.errors)


# ── Unparseable string ───────────────────────────────────────────────────


class TestUnparseable:
    def test_garbage(self):
        result = validate_point_name("!!!garbage!!!")
        assert not result.is_valid
        assert len(result.errors) == 1

    def test_empty(self):
        result = validate_point_name("")
        assert not result.is_valid


# ── Pre-parsed PointName ─────────────────────────────────────────────────


class TestPreParsed:
    def test_valid_pre_parsed(self):
        pn = PointName(
            tunnel="JN",
            category="JT",
            direction="L",
            device="21",
            group="03",
            device_name="ZSD30",
            data_point="RS",
        )
        result = validate_point_name("", parsed=pn)
        assert result.is_valid

    def test_invalid_pre_parsed_tunnel(self):
        pn = PointName(
            tunnel="XX",
            category="JT",
            direction="L",
            device="21",
            group="03",
            device_name="ZSD30",
            data_point="RS",
        )
        result = validate_point_name("", parsed=pn)
        assert not result.is_valid

    def test_multiple_errors(self):
        pn = PointName(
            tunnel="XX",
            category="YY",
            direction="Z",
            device="99",
            group="01",
            device_name="A",
            data_point="XYZ",
        )
        result = validate_point_name("", parsed=pn)
        assert len(result.errors) >= 3


# ── ValidationResult ─────────────────────────────────────────────────────


class TestValidationResult:
    def test_empty_is_valid(self):
        vr = ValidationResult()
        assert vr.is_valid

    def test_add_makes_invalid(self):
        vr = ValidationResult()
        vr.add("oops")
        assert not vr.is_valid
        assert vr.errors == ["oops"]

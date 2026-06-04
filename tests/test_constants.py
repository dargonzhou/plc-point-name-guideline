"""Tests for plc_point_name.constants."""

import pytest

from plc_point_name.constants import (
    CATEGORY_CODES,
    CATEGORY_DEVICE_MAP,
    DATA_POINTS,
    DEVICE_CODES,
    DIRECTION_CODES,
    SHORT_PATTERN_CATEGORIES,
    TUNNEL_CODES,
    get_all_data_point_codes,
)


# ── Tunnel codes ──────────────────────────────────────────────────────────


class TestTunnelCodes:
    def test_contains_all_seven_tunnels(self):
        assert len(TUNNEL_CODES) == 7

    @pytest.mark.parametrize(
        "code,name",
        [
            ("JN", "京广南路隧道"),
            ("JB", "京广北路隧道"),
            ("WS", "纬四路隧道"),
            ("JS", "经三路隧道"),
            ("WL", "未来路隧道"),
            ("HZ", "红专路隧道"),
            ("SD", "商鼎路隧道"),
        ],
    )
    def test_tunnel_code_value(self, code: str, name: str):
        assert TUNNEL_CODES[code] == name

    def test_all_codes_are_two_uppercase_letters(self):
        for code in TUNNEL_CODES:
            assert len(code) == 2
            assert code.isalpha() and code.isupper()


# ── Category codes ────────────────────────────────────────────────────────


class TestCategoryCodes:
    def test_contains_four_categories(self):
        assert len(CATEGORY_CODES) == 4

    @pytest.mark.parametrize(
        "code,name",
        [
            ("JT", "交通系统"),
            ("PS", "排水系统"),
            ("TF", "通风系统"),
            ("ZM", "照明系统"),
        ],
    )
    def test_category_code_value(self, code: str, name: str):
        assert CATEGORY_CODES[code] == name


# ── Direction codes ───────────────────────────────────────────────────────


class TestDirectionCodes:
    def test_two_directions(self):
        assert set(DIRECTION_CODES) == {"L", "R"}

    def test_l_is_left(self):
        assert DIRECTION_CODES["L"] == "左"

    def test_r_is_right(self):
        assert DIRECTION_CODES["R"] == "右"


# ── Device codes ──────────────────────────────────────────────────────────


class TestDeviceCodes:
    def test_device_code_count(self):
        assert len(DEVICE_CODES) == 11

    @pytest.mark.parametrize(
        "code",
        ["21", "31", "61", "62", "63", "70", "71", "72", "73", "74", "75"],
    )
    def test_device_code_exists(self, code: str):
        assert code in DEVICE_CODES

    def test_all_codes_are_two_digit_strings(self):
        for code in DEVICE_CODES:
            assert len(code) == 2
            assert code.isdigit()


# ── Category ↔ device mapping ────────────────────────────────────────────


class TestCategoryDeviceMap:
    def test_traffic_devices(self):
        assert CATEGORY_DEVICE_MAP["JT"] == ["21"]

    def test_drainage_devices(self):
        assert CATEGORY_DEVICE_MAP["PS"] == ["31"]

    def test_ventilation_devices(self):
        assert set(CATEGORY_DEVICE_MAP["TF"]) == {"70", "71", "72", "73", "74", "75"}

    def test_lighting_devices(self):
        assert set(CATEGORY_DEVICE_MAP["ZM"]) == {"61", "62", "63"}

    def test_covers_all_categories(self):
        assert set(CATEGORY_DEVICE_MAP) == set(CATEGORY_CODES)


# ── Short-pattern categories ─────────────────────────────────────────────


class TestShortPatternCategories:
    def test_zm_is_short(self):
        assert "ZM" in SHORT_PATTERN_CATEGORIES

    def test_ps_is_short(self):
        assert "PS" in SHORT_PATTERN_CATEGORIES

    def test_jt_is_not_short(self):
        assert "JT" not in SHORT_PATTERN_CATEGORIES


# ── Data points ───────────────────────────────────────────────────────────


class TestDataPoints:
    def test_lane_indicator_points(self):
        assert set(DATA_POINTS["21"]) == {"CM", "WS", "RS"}

    def test_pump_points(self):
        expected = {"CM", "WS", "RS", "ROV", "RLK", "RTH", "RRT"}
        assert set(DATA_POINTS["31"]) == expected

    def test_pump_room_points(self):
        expected = {
            "CWS", "CWL1", "CWL2", "CWL3", "CWA",
            "RWL1", "RWL2", "RWF", "RWC", "RWH",
        }
        assert set(DATA_POINTS["pump_room"]) == expected

    def test_lighting_points_shared(self):
        for dev in ("61", "62", "63"):
            assert set(DATA_POINTS[dev]) == {"CM", "WO", "WC", "RO", "RBN", "RIM"}

    def test_covi_points(self):
        assert set(DATA_POINTS["70"]) == {"RCE", "RVE", "RCV", "RVV"}

    def test_jet_fan_points(self):
        expected = {"CM", "WOP", "WON", "WC", "ROP", "RON", "RC", "RBE", "ROV"}
        assert set(DATA_POINTS["74"]) == expected

    def test_exhaust_fan_points(self):
        expected = {"CM", "WOL", "WC", "ROH", "ROL", "RC", "ROV"}
        assert set(DATA_POINTS["73"]) == expected
        assert set(DATA_POINTS["75"]) == expected

    def test_high_temp_exhaust_fan_points(self):
        expected = {"CM", "WO", "WC", "RO", "RC", "RBE", "ROV"}
        assert set(DATA_POINTS["71"]) == expected

    def test_supply_fan_points(self):
        expected = {"CM", "WO", "WC", "RO", "RC", "ROV"}
        assert set(DATA_POINTS["72"]) == expected


# ── get_all_data_point_codes ──────────────────────────────────────────────


class TestGetAllDataPointCodes:
    def test_returns_set(self):
        codes = get_all_data_point_codes()
        assert isinstance(codes, set)

    def test_includes_cm(self):
        assert "CM" in get_all_data_point_codes()

    def test_includes_pump_room_codes(self):
        codes = get_all_data_point_codes()
        assert "CWS" in codes
        assert "RWH" in codes

    def test_no_empty_strings(self):
        assert "" not in get_all_data_point_codes()

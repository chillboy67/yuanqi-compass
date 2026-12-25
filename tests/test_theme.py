"""主题切换逻辑测试：偏好解析不依赖 QApplication，可脱离界面运行"""
import pytest

pytest.importorskip("PySide6.QtCore", exc_type=ImportError)

from PySide6.QtCore import QSettings  # noqa: E402

import theme  # noqa: E402


@pytest.fixture
def theme_settings():
    s = QSettings("HealthApp", "UI")
    s.clear()
    yield s
    s.clear()


def test_resolve_explicit_light_and_dark():
    assert theme.resolve_preference("light", system_is_dark=False) == "default_light.xml"
    assert theme.resolve_preference("light", system_is_dark=True) == "default_light.xml"
    assert theme.resolve_preference("dark", system_is_dark=False) == "default_dark.xml"
    assert theme.resolve_preference("dark", system_is_dark=True) == "default_dark.xml"


def test_resolve_system_follows_device():
    assert theme.resolve_preference("system", system_is_dark=True) == "default_dark.xml"
    assert theme.resolve_preference("system", system_is_dark=False) == "default_light.xml"


def test_preference_roundtrip_and_fallback(theme_settings):
    assert theme.load_preference() == "system"
    theme.save_preference("dark")
    assert theme.load_preference() == "dark"
    theme_settings.setValue("theme", "bogus")
    assert theme.load_preference() == "system"


def test_next_preference_cycles(theme_settings):
    assert theme.next_preference() == "light"  # system -> light
    theme.save_preference("light")
    assert theme.next_preference() == "dark"  # light -> dark
    theme.save_preference("dark")
    assert theme.next_preference() == "system"  # dark -> system


def test_login_palette_switches_with_theme(theme_settings):
    theme.save_preference("light")
    light = theme.login_palette()
    assert light["window_bg"] == "white" and light["input_bg"] == "#FFFFFF"
    theme.save_preference("dark")
    dark = theme.login_palette()
    assert dark["window_bg"] == "#1E1E1E" and dark["input_bg"] == "#263238"
    assert dark["accent"] != light["accent"]

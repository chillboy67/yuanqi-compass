"""三态主题切换：跟随设备 / 浅色 / 深色，偏好保存在 QSettings，登录窗口与主窗口共用"""
from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication, QPushButton
from qt_material import apply_stylesheet

THEME_ORDER = ["system", "light", "dark"]
THEME_LABELS = {
    "system": "主题：跟随设备",
    "light": "主题：浅色",
    "dark": "主题：深色",
}
MATERIAL_THEMES = {"light": "default_light.xml", "dark": "default_dark.xml"}

_SETTINGS_ORG = "HealthApp"
_SETTINGS_APP = "UI"
_SETTINGS_KEY = "theme"


def load_preference() -> str:
    """读取主题偏好，缺省跟随设备；遇到非法值时回退为跟随设备"""
    value = QSettings(_SETTINGS_ORG, _SETTINGS_APP).value(_SETTINGS_KEY, "system")
    return value if value in THEME_ORDER else "system"


def save_preference(preference: str) -> None:
    if preference not in THEME_ORDER:
        raise ValueError(f"未知主题偏好：{preference}")
    QSettings(_SETTINGS_ORG, _SETTINGS_APP).setValue(_SETTINGS_KEY, preference)


def next_preference() -> str:
    return THEME_ORDER[(THEME_ORDER.index(load_preference()) + 1) % len(THEME_ORDER)]


def system_prefers_dark() -> bool:
    """读取系统深浅色（Qt 6.5+）；旧版本或无法判断时按浅色处理"""
    hints = QGuiApplication.styleHints()
    color_scheme = getattr(hints, "colorScheme", None)
    if color_scheme is None:
        return False
    try:
        return color_scheme() == Qt.ColorScheme.Dark
    except RuntimeError:
        return False


def resolve_preference(preference: str, system_is_dark: bool | None = None) -> str:
    """把主题偏好解析成 qt-material 主题文件名；不依赖 QApplication，可单独测试"""
    if system_is_dark is None:
        system_is_dark = system_prefers_dark()
    use_dark = preference == "dark" or (preference == "system" and system_is_dark)
    return MATERIAL_THEMES["dark" if use_dark else "light"]


def apply_theme(app, preference: str | None = None) -> str:
    """按偏好应用 Material 主题，返回实际使用的主题文件名"""
    theme_file = resolve_preference(preference or load_preference())
    apply_stylesheet(app, theme=theme_file)
    return theme_file


def create_theme_button(parent=None) -> QPushButton:
    """创建主题切换按钮，点击即在 跟随设备 → 浅色 → 深色 之间循环"""
    button = QPushButton(THEME_LABELS[load_preference()], parent)
    button.setProperty("themeToggle", True)
    button.setCursor(Qt.PointingHandCursor)
    button.clicked.connect(cycle_theme)
    return button


def cycle_theme() -> str:
    """切换到下一个偏好并立即应用，同步所有主题按钮与窗口自定义样式，返回新偏好"""
    preference = next_preference()
    save_preference(preference)
    apply_theme(QApplication.instance(), preference)
    for widget in QApplication.allWidgets():
        if widget.property("themeToggle"):
            widget.setText(THEME_LABELS[preference])
        refresh = getattr(widget, "refresh_theme_styles", None)
        if callable(refresh):
            refresh()
    return preference


def login_palette(preference: str | None = None) -> dict:
    """登录窗口自定义样式的配色：浅色沿用原版取值，深色给出对应配色"""
    if resolve_preference(preference or load_preference()) == MATERIAL_THEMES["dark"]:
        return {
            "window_bg": "#1E1E1E",
            "title_text": "#E0E0E0",
            "side_bg": "#263238",
            "side_text": "#B0BEC5",
            "input_border": "#546E7A",
            "input_text": "#E0E0E0",
            "input_bg": "#263238",
            "accent": "#64B5F6",
            "button_bg": "#0277BD",
            "button_hover": "#0288D1",
            "title_button_bg": "#0277BD",
            "title_button_hover": "#0288D1",
            "checkbox_border": "#546E7A",
            "checkbox_bg": "#263238",
            "checkbox_accent": "#64B5F6",
        }
    return {
        "window_bg": "white",
        "title_text": "#333333",
        "side_bg": "#f0f0f0",
        "side_text": "#666666",
        "input_border": "#B0BEC5",
        "input_text": "#333333",
        "input_bg": "#FFFFFF",
        "accent": "#0277BD",
        "button_bg": "#0277BD",
        "button_hover": "#01579B",
        "title_button_bg": "#0277BD",
        "title_button_hover": "#01579B",
        "checkbox_border": "#B0BEC5",
        "checkbox_bg": "white",
        "checkbox_accent": "#0277BD",
    }

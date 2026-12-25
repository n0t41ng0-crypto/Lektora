
# ==========================================
# ЦВЕТОВАЯ СИСТЕМА LEKTORA
# ==========================================

# Основной фон — тёмно-зелёный.
BACKGROUND = "#071a13"

# Боковая панель — тёмно-серая.
SIDEBAR = "#171d1b"

# Карточки — графитовые.
SURFACE = "#151c19"
SURFACE_LIGHT = "#202a25"

# Зелёные акценты.
GREEN = "#39d6a0"
GREEN_LIGHT = "#68edbd"
GREEN_DARK = "#147c5a"

# Текст.
TEXT_PRIMARY = "#f0f7f3"
TEXT_SECONDARY = "#a0b3aa"
TEXT_MUTED = "#63776d"

# Границы.
BORDER = "#263b32"
BORDER_ACTIVE = "#39d6a0"


# ==========================================
# ОБЩИЙ СТИЛЬ
# ==========================================

APP_STYLE = f"""
QMainWindow {{
    background-color: {BACKGROUND};
}}

QWidget {{
    color: {TEXT_PRIMARY};
    font-family: "Segoe UI";
    font-size: 14px;
}}

QFrame {{
    border: none;
}}

QLabel {{
    background: transparent;
    border: none;
}}

QLineEdit {{
    background-color: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 11px 15px;
    color: {TEXT_PRIMARY};
}}

QLineEdit:focus {{
    border: 1px solid {GREEN};
}}

QPushButton {{
    background-color: {SURFACE};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 11px 16px;
}}

QPushButton:hover {{
    background-color: {SURFACE_LIGHT};
    border: 1px solid {GREEN};
}}

QPushButton:pressed {{
    background-color: {GREEN_DARK};
}}

QScrollArea {{
    border: none;
    background: transparent;
}}

QProgressBar {{
    background-color: {SURFACE_LIGHT};
    border: none;
    border-radius: 7px;
    text-align: center;
    color: {TEXT_PRIMARY};
    height: 12px;
}}

QProgressBar::chunk {{
    background-color: {GREEN};
    border-radius: 7px;
}}
"""

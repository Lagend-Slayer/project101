DARK_THEME = """
QWidget {
    background-color: #0d0f12;
    color: #e0e0e0;
    font-family: 'Segoe UI', 'Inter', Arial, sans-serif;
    font-size: 14px;
}

/* Card-like containers */
QWidget#cardWidget {
    background-color: #15181e;
    border: 1px solid #232833;
    border-radius: 10px;
}

QLabel {
    color: #e0e0e0;
    background: transparent;
}

QLabel#titleLabel {
    font-size: 26px;
    font-weight: 800;
    color: #00ffcc;
    letter-spacing: 1px;
}

QLabel#subtitleLabel {
    font-size: 18px;
    font-weight: bold;
    color: #a0aab5;
}

QLabel#resultLabel {
    background-color: #15181e;
    border: 1px solid #232833;
    border-radius: 8px;
    padding: 15px;
}

QLineEdit {
    background-color: #1a1e24;
    border: 1px solid #2a303c;
    border-radius: 6px;
    padding: 10px;
    color: #ffffff;
    font-size: 14px;
}

QLineEdit:focus {
    border: 1px solid #00ffcc;
    background-color: #1e2229;
}

QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00ccaa, stop:1 #00ffcc);
    color: #050505;
    font-weight: bold;
    font-size: 14px;
    border: none;
    border-radius: 6px;
    padding: 10px 20px;
}

QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00e6c0, stop:1 #33ffdb);
}

QPushButton:pressed {
    background-color: #009980;
}

QPushButton:disabled {
    background-color: #2a303c;
    color: #555b66;
}

/* Sidebar Buttons */
QPushButton#sidebarButton {
    background-color: transparent;
    color: #a0aab5;
    text-align: left;
    padding: 12px 20px;
    border-radius: 0px;
    border-left: 4px solid transparent;
    font-size: 15px;
    font-weight: 500;
}

QPushButton#sidebarButton:hover {
    background-color: rgba(255, 255, 255, 0.05);
    color: #ffffff;
}

QPushButton#sidebarButton:checked {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(0, 255, 204, 0.15), stop:1 transparent);
    color: #00ffcc;
    border-left: 4px solid #00ffcc;
    font-weight: bold;
}

/* Progress Bar */
QProgressBar {
    border: 1px solid #232833;
    border-radius: 6px;
    text-align: center;
    background-color: #15181e;
    color: #ffffff;
    font-weight: bold;
}

QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00aaff, stop:1 #00ffcc);
    border-radius: 5px;
}

/* Scroll Area */
QScrollArea {
    border: none;
    background-color: transparent;
}
QScrollBar:vertical {
    background: #0d0f12;
    width: 10px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #2a303c;
    min-height: 20px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #3a4150;
}
"""

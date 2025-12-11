"""
Modern stylesheet for PhotoRevive application
"""


def get_stylesheet() -> str:
    """Return the main application stylesheet."""
    return """
    /* Main Window */
    QMainWindow {
        background-color: #0d1117;
    }

    QWidget {
        color: #e6edf3;
        font-family: 'Segoe UI', Arial, sans-serif;
    }

    /* Menu Bar */
    QMenuBar {
        background-color: #161b22;
        border-bottom: 1px solid #30363d;
        padding: 5px;
    }

    QMenuBar::item {
        padding: 8px 15px;
        border-radius: 6px;
    }

    QMenuBar::item:selected {
        background-color: #30363d;
    }

    QMenu {
        background-color: #1c2128;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 5px;
    }

    QMenu::item {
        padding: 10px 30px;
        border-radius: 6px;
    }

    QMenu::item:selected {
        background-color: #388bfd;
    }

    /* Buttons */
    QPushButton {
        background-color: #238636;
        color: white;
        border: none;
        padding: 12px 24px;
        border-radius: 8px;
        font-weight: bold;
        font-size: 14px;
    }

    QPushButton:hover {
        background-color: #2ea043;
    }

    QPushButton:pressed {
        background-color: #238636;
    }

    QPushButton:disabled {
        background-color: #21262d;
        color: #484f58;
    }

    QPushButton#secondaryButton {
        background-color: #30363d;
        color: #e6edf3;
    }

    QPushButton#secondaryButton:hover {
        background-color: #3c444d;
    }

    QPushButton#dangerButton {
        background-color: #da3633;
    }

    QPushButton#dangerButton:hover {
        background-color: #f85149;
    }

    /* Tool Buttons */
    QToolButton {
        background-color: transparent;
        border: 2px solid #30363d;
        border-radius: 10px;
        padding: 15px;
        margin: 5px;
    }

    QToolButton:hover {
        background-color: #30363d;
        border-color: #388bfd;
    }

    QToolButton:checked {
        background-color: #388bfd;
        border-color: #388bfd;
    }

    /* Sliders */
    QSlider::groove:horizontal {
        height: 8px;
        background-color: #30363d;
        border-radius: 4px;
    }

    QSlider::handle:horizontal {
        background-color: #388bfd;
        width: 20px;
        height: 20px;
        margin: -6px 0;
        border-radius: 10px;
    }

    QSlider::handle:horizontal:hover {
        background-color: #58a6ff;
    }

    QSlider::sub-page:horizontal {
        background-color: #388bfd;
        border-radius: 4px;
    }

    /* Progress Bar */
    QProgressBar {
        background-color: #30363d;
        border: none;
        border-radius: 8px;
        height: 20px;
        text-align: center;
    }

    QProgressBar::chunk {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 #388bfd, stop:1 #a371f7);
        border-radius: 8px;
    }

    /* Scroll Area */
    QScrollArea {
        border: none;
        background-color: transparent;
    }

    QScrollBar:vertical {
        background-color: #161b22;
        width: 12px;
        border-radius: 6px;
    }

    QScrollBar::handle:vertical {
        background-color: #30363d;
        border-radius: 6px;
        min-height: 30px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: #484f58;
    }

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {
        height: 0;
    }

    /* Labels */
    QLabel {
        color: #e6edf3;
    }

    QLabel#titleLabel {
        font-size: 24px;
        font-weight: bold;
        color: #ffffff;
    }

    QLabel#subtitleLabel {
        font-size: 14px;
        color: #8b949e;
    }

    QLabel#statusLabel {
        font-size: 12px;
        color: #8b949e;
        padding: 5px;
    }

    /* Group Box */
    QGroupBox {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        margin-top: 15px;
        padding: 20px;
        font-weight: bold;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 5px 15px;
        color: #e6edf3;
    }

    /* Check Box */
    QCheckBox {
        spacing: 10px;
        font-size: 14px;
    }

    QCheckBox::indicator {
        width: 22px;
        height: 22px;
        border-radius: 6px;
        border: 2px solid #30363d;
        background-color: #0d1117;
    }

    QCheckBox::indicator:hover {
        border-color: #388bfd;
    }

    QCheckBox::indicator:checked {
        background-color: #388bfd;
        border-color: #388bfd;
        image: url(assets/icons/check.svg);
    }

    /* Combo Box */
    QComboBox {
        background-color: #21262d;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 10px 15px;
        min-width: 150px;
    }

    QComboBox:hover {
        border-color: #388bfd;
    }

    QComboBox::drop-down {
        border: none;
        width: 30px;
    }

    QComboBox QAbstractItemView {
        background-color: #1c2128;
        border: 1px solid #30363d;
        border-radius: 8px;
        selection-background-color: #388bfd;
    }

    /* Spin Box */
    QSpinBox, QDoubleSpinBox {
        background-color: #21262d;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 10px;
    }

    QSpinBox:hover, QDoubleSpinBox:hover {
        border-color: #388bfd;
    }

    /* Tab Widget */
    QTabWidget::pane {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
    }

    QTabBar::tab {
        background-color: #21262d;
        padding: 12px 25px;
        margin-right: 5px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
    }

    QTabBar::tab:selected {
        background-color: #161b22;
        border-bottom: 3px solid #388bfd;
    }

    QTabBar::tab:hover:!selected {
        background-color: #30363d;
    }

    /* Splitter */
    QSplitter::handle {
        background-color: #30363d;
        margin: 3px;
    }

    QSplitter::handle:horizontal {
        width: 3px;
    }

    QSplitter::handle:vertical {
        height: 3px;
    }

    /* Status Bar */
    QStatusBar {
        background-color: #161b22;
        border-top: 1px solid #30363d;
        padding: 5px;
    }

    /* Tooltips */
    QToolTip {
        background-color: #1c2128;
        color: #e6edf3;
        border: 1px solid #30363d;
        border-radius: 6px;
        padding: 8px;
    }

    /* Frame */
    QFrame#imageFrame {
        background-color: #161b22;
        border: 2px dashed #30363d;
        border-radius: 16px;
    }

    QFrame#imageFrame:hover {
        border-color: #388bfd;
    }

    QFrame#sidePanel {
        background-color: #161b22;
        border-left: 1px solid #30363d;
    }

    /* Cards */
    QFrame#card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 15px;
    }

    QFrame#card:hover {
        border-color: #388bfd;
    }
    """
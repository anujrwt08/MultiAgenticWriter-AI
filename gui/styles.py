GLOBAL_STYLE = """
QMainWindow {
    background-color: #0F172A;
}

QWidget {
    font-family: 'Segoe UI', 'Inter', -apple-system, sans-serif;
    color: #F8FAFC;
}

QScrollBar:vertical {
    border: none;
    background: #0B0F19;
    width: 8px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #334155;
    min-height: 20px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #475569;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background: #0B0F19;
    height: 8px;
    margin: 0px;
}
QScrollBar::handle:horizontal {
    background: #334155;
    min-width: 20px;
    border-radius: 4px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QFrame#card_panel {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 12px;
}

QFrame#dark_card_panel {
    background-color: #0F172A;
    border: 1px solid #1E293B;
    border-radius: 12px;
}

QLineEdit, QTextEdit, QComboBox, QSpinBox {
    background-color: #111827;
    border: 1px solid #374151;
    border-radius: 8px;
    padding: 10px 14px;
    color: #F9FAFB;
    font-size: 14px;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1.5px solid #6366F1;
    background-color: #1F2937;
}

QComboBox QAbstractItemView {
    background-color: #131924;
    border: 1px solid #334155;
    selection-background-color: #334155;
    color: #F8FAFC;
}


QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4F46E5, stop:1 #6366F1);
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 12px 20px;
    font-weight: bold;
    font-size: 14px;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366F1, stop:1 #818CF8);
}
QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3730A3, stop:1 #4F46E5);
}
QPushButton:disabled {
    background-color: #1E293B;
    color: #64748B;
    border: 1px solid #334155;
}

QPushButton#primary_action_btn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6366F1, stop:1 #06B6D4);
    font-size: 15px;
    border-radius: 10px;
}
QPushButton#primary_action_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #818CF8, stop:1 #22D3EE);
}
QPushButton#primary_action_btn:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4F46E5, stop:1 #0891B2);
}
QPushButton#primary_action_btn:disabled {
    background: #1E293B;
    color: #64748B;
    border: 1px solid #334155;
}

QPushButton#secondary_btn {
    background-color: #1E293B;
    border: 1px solid #334155;
    color: #F1F5F9;
}
QPushButton#secondary_btn:hover {
    background-color: #334155;
    border-color: #475569;
}
QPushButton#secondary_btn:pressed {
    background-color: #1E293B;
}

QPushButton#text_btn {
    background-color: transparent;
    color: #94A3B8;
    font-size: 13px;
    font-weight: normal;
    padding: 4px 8px;
}
QPushButton#text_btn:hover {
    color: #F8FAFC;
}

QLabel {
    font-size: 13px;
    color: #E2E8F0;
}
QLabel#section_heading {
    font-size: 16px;
    font-weight: bold;
    color: #F8FAFC;
}
QLabel#info_text {
    font-size: 12px;
    color: #94A3B8;
}

QProgressBar {
    border: 1px solid #334155;
    border-radius: 6px;
    background-color: #131924;
    text-align: center;
    color: #FFFFFF;
    font-weight: bold;
    font-size: 12px;
    height: 18px;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4F46E5, stop:1 #06B6D4);
    border-radius: 5px;
}

QTextEdit#terminal_view {
    background-color: #090D16;
    border: 1px solid #1E293B;
    border-radius: 8px;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
    color: #10B981;
    padding: 10px;
}

QListWidget {
    background-color: #0B0F19;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 4px;
}
QListWidget::item {
    background-color: #131924;
    border: 1px solid #1E293B;
    border-radius: 6px;
    padding: 8px;
    margin: 4px 0px;
}
QListWidget::item:hover {
    background-color: #1E293B;
    border-color: #334155;
}
"""
import os
import sys
import subprocess
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QTabWidget, QTextEdit, QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, QUrl, QTimer

class ResultsWidget(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.files = {}
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(16)
        
        card = QFrame()
        card.setObjectName("card_panel")
        self.card_layout = QVBoxLayout(card)
        
        self.header_frame = QFrame()
        self.header_frame.setObjectName("success_banner")
        self.header_frame.setStyleSheet("""
            QFrame#success_banner {
                background-color: #064E3B;
                border: 1px solid #047857;
                border-radius: 8px;
                padding: 16px;
            }
        """)
        header_layout = QHBoxLayout(self.header_frame)
        success_title = QLabel("🎉 Research Manuscript Generated Successfully!")
        success_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #A7F3D0;")
        header_layout.addWidget(success_title)
        header_layout.addStretch()
        
        self.open_tex_btn = QPushButton("Open LaTeX Source")
        self.open_tex_btn.setObjectName("secondary_btn")
        self.open_tex_btn.clicked.connect(lambda: self.open_file('tex'))
        header_layout.addWidget(self.open_tex_btn)
        
        self.card_layout.addWidget(self.header_frame)
        
        # Tab Widget for PDF and LaTeX Code
        self.tab_widget = QTabWidget()
        self.tab_widget.setCursor(Qt.PointingHandCursor)
        self.tab_widget.setStyleSheet("""
            QTabWidget::panel {
                border: 1px solid #334155;
                border-radius: 8px;
                background-color: #0F172A;
            }
            QTabBar::tab {
                background-color: #1E293B;
                color: #94A3B8;
                border: 1px solid #334155;
                border-bottom-color: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 13px;
                margin-right: 4px;
            }
            QTabBar::tab:selected {
                background-color: #0F172A;
                color: #FFFFFF;
                border-color: #334155;
            }
            QTabBar::tab:hover {
                background-color: #334155;
                color: #F8FAFC;
            }
        """)
        
        self.pdf_viewer = QWebEngineView()
        
        # Code Viewer tab contents
        code_container = QWidget()
        code_layout = QVBoxLayout(code_container)
        code_layout.setContentsMargins(12, 12, 12, 12)
        code_layout.setSpacing(10)
        
        self.code_viewer = QTextEdit()
        self.code_viewer.setReadOnly(True)
        self.code_viewer.setStyleSheet("""
            QTextEdit {
                background-color: #090D16;
                border: 1px solid #1E293B;
                border-radius: 8px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 13px;
                color: #E2E8F0;
                padding: 12px;
            }
        """)
        
        copy_layout = QHBoxLayout()
        self.copy_btn = QPushButton("📋 Copy LaTeX Code")
        self.copy_btn.setObjectName("secondary_btn")
        self.copy_btn.setFixedWidth(180)
        self.copy_btn.clicked.connect(self.copy_latex_code)
        copy_layout.addStretch()
        copy_layout.addWidget(self.copy_btn)
        
        code_layout.addWidget(self.code_viewer)
        code_layout.addLayout(copy_layout)
        
        self.tab_widget.addTab(self.pdf_viewer, "📄 PDF Document Preview")
        self.tab_widget.addTab(code_container, "💻 LaTeX Source Code")
        
        self.card_layout.addWidget(self.tab_widget, stretch=1)
        
        bottom_layout = QHBoxLayout()
        self.new_paper_btn = QPushButton("← Generate Another Paper")
        self.new_paper_btn.setObjectName("secondary_btn")
        self.new_paper_btn.clicked.connect(self.main_window.restart_flow)
        bottom_layout.addWidget(self.new_paper_btn)
        bottom_layout.addStretch()
        
        self.card_layout.addLayout(bottom_layout)
        main_layout.addWidget(card)
        
    def set_files(self, files):
        self.files = files
        pdf_path = files.get('pdf', '')
        tex_path = files.get('tex', '')
        
        # Load PDF Document
        if pdf_path and os.path.exists(pdf_path):
            self.pdf_viewer.setUrl(QUrl.fromLocalFile(pdf_path))
        else:
            self.pdf_viewer.setHtml("<h2 style='color:white; text-align:center; padding-top:50px;'>PDF Preview Unavailable</h2>")
            
        # Load LaTeX Source Code
        if tex_path and os.path.exists(tex_path):
            try:
                with open(tex_path, 'r', encoding='utf-8') as f:
                    latex_content = f.read()
                self.code_viewer.setPlainText(latex_content)
            except Exception as e:
                self.code_viewer.setPlainText(f"Error loading LaTeX file: {str(e)}")
        else:
            self.code_viewer.setPlainText("LaTeX Source Code Unavailable")
            
    def copy_latex_code(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.code_viewer.toPlainText())
        self.copy_btn.setText("✓ Copied!")
        QTimer.singleShot(2000, lambda: self.copy_btn.setText("📋 Copy LaTeX Code"))
            
    def open_file(self, file_type):
        path = self.files.get(file_type)
        if path and os.path.exists(path):
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.run(["open", path])
            else:
                subprocess.run(["xdg-open", path])
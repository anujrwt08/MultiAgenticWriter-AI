from PySide6.QtWidgets import QMainWindow, QStackedWidget, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from gui.upload_widget import UploadWidget
from gui.progress_widget import ProgressWidget
from gui.results_widget import ResultsWidget
from gui.styles import GLOBAL_STYLE

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ResearchWriter AI")
        self.resize(1200, 800)
        self.setStyleSheet(GLOBAL_STYLE)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        header_frame = QFrame()
        header_frame.setObjectName("header_bar")
        header_frame.setStyleSheet("""
            QFrame#header_bar {
                background-color: #131924;
                border: 1px solid #1E293B;
                border-radius: 8px;
                padding: 10px 16px;
            }
        """)
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        logo_layout = QHBoxLayout()
        logo_layout.setSpacing(12)
        logo_icon = QLabel("📝")
        logo_icon.setStyleSheet("font-size: 24px;")
        
        title_text_layout = QVBoxLayout()
        title_text_layout.setSpacing(2)
        title_lbl = QLabel("RESEARCHWRITER AI")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF; letter-spacing: 1px;")
        subtitle_lbl = QLabel("Autonomous Agentic Manuscript Writer")
        subtitle_lbl.setStyleSheet("font-size: 11px; color: #94A3B8;")
        
        title_text_layout.addWidget(title_lbl)
        title_text_layout.addWidget(subtitle_lbl)
        logo_layout.addWidget(logo_icon)
        logo_layout.addLayout(title_text_layout)
        header_layout.addLayout(logo_layout)
        header_layout.addStretch()
        
        status_layout = QHBoxLayout()
        status_layout.setSpacing(8)
        status_dot = QLabel("●")
        status_dot.setStyleSheet("color: #10B981; font-size: 14px;") 
        self.status_txt = QLabel("Local Engine Ready")
        self.status_txt.setStyleSheet("color: #E2E8F0; font-size: 12px; font-weight: 500;")
        status_layout.addWidget(status_dot)
        status_layout.addWidget(self.status_txt)
        header_layout.addLayout(status_layout)
        
        main_layout.addWidget(header_frame)
        
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)

        self.upload_widget = UploadWidget(self)
        self.progress_widget = ProgressWidget(self)
        self.results_widget = ResultsWidget(self)
        
        self.stacked_widget.addWidget(self.upload_widget)
        self.stacked_widget.addWidget(self.progress_widget)
        self.stacked_widget.addWidget(self.results_widget)

    def start_processing(self, topic, template, files, custom_instructions, model="qwen2.5:14b", target_pages=5, author_details=None):
        self.status_txt.setText(f"Local Engine Active ({model})")
        self.stacked_widget.setCurrentWidget(self.progress_widget)
        self.progress_widget.start_generation(topic, template, files, custom_instructions, model, target_pages, author_details=author_details)
        
    def show_results(self, files):
        self.results_widget.set_files(files)
        self.stacked_widget.setCurrentWidget(self.results_widget)

    def restart_flow(self):
        self.status_txt.setText("Local Engine Ready")
        self.upload_widget.reset_inputs()
        self.stacked_widget.setCurrentWidget(self.upload_widget)
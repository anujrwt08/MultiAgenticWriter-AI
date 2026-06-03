import os
from datetime import datetime
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QTextEdit, QFrame
from PySide6.QtCore import Slot, Qt
from PySide6.QtGui import QTextCursor
from agents.planner import GenerationWorker

class StepIndicator(QWidget):
    def __init__(self, text, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(10)
        
        self.status_icon = QLabel("○")
        self.status_icon.setStyleSheet("color: #64748B; font-size: 16px; font-weight: bold;")
        self.label = QLabel(text)
        self.label.setStyleSheet("color: #94A3B8; font-size: 13px;")
        
        layout.addWidget(self.status_icon)
        layout.addWidget(self.label)
        
    def set_status(self, status):
        if status == 'pending':
            self.status_icon.setText("○")
            self.status_icon.setStyleSheet("color: #64748B; font-size: 16px; font-weight: bold;")
            self.label.setStyleSheet("color: #64748B; font-size: 13px;")
        elif status == 'running':
            self.status_icon.setText("▶")
            self.status_icon.setStyleSheet("color: #6366F1; font-size: 16px; font-weight: bold;")
            self.label.setStyleSheet("color: #F8FAFC; font-size: 13px; font-weight: bold;")
        elif status == 'completed':
            self.status_icon.setText("✓")
            self.status_icon.setStyleSheet("color: #10B981; font-size: 16px; font-weight: bold;")
            self.label.setStyleSheet("color: #E2E8F0; font-size: 13px;")

class ProgressWidget(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(16)
        
        card = QFrame()
        card.setObjectName("card_panel")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(16)
        
        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)
        title = QLabel("Manuscript Generation Pipeline")
        title.setObjectName("section_heading")
        title.setStyleSheet("font-size: 18px;")
        header_layout.addWidget(title)
        card_layout.addLayout(header_layout)
        
        split_layout = QHBoxLayout()
        split_layout.setSpacing(20)
        
        checklist_frame = QFrame()
        checklist_frame.setObjectName("dark_card_panel")
        checklist_layout = QVBoxLayout(checklist_frame)
        checklist_layout.setContentsMargins(16, 16, 16, 16)
        checklist_layout.setSpacing(12)
        
        checklist_title = QLabel("PIPELINE STAGES")
        checklist_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #64748B; letter-spacing: 1px;")
        checklist_layout.addWidget(checklist_title)
        
        self.step_indicators = [
            StepIndicator("1. Planning & Context Search"),
            StepIndicator("2. Drafting Manuscript Components"),
            StepIndicator("3. LaTeX Compilation & PDF Output")
        ]
        
        for step in self.step_indicators:
            checklist_layout.addWidget(step)
        
        self.log_terminal = QTextEdit()
        self.log_terminal.setObjectName("terminal_view")
        self.log_terminal.setReadOnly(True)
        checklist_layout.addWidget(self.log_terminal)
        
        terminal_frame = QFrame()
        terminal_frame.setObjectName("dark_card_panel")
        terminal_layout = QVBoxLayout(terminal_frame)
        terminal_layout.setContentsMargins(12, 12, 12, 12)
        terminal_layout.setSpacing(8)
        
        terminal_title = QLabel("LIVE MANUSCRIPT STREAM")
        terminal_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #64748B; letter-spacing: 1px;")
        terminal_layout.addWidget(terminal_title)
        
        self.live_text_view = QTextEdit()
        self.live_text_view.setObjectName("terminal_view")
        self.live_text_view.setStyleSheet("color: #E2E8F0; font-family: 'Consolas', monospace;")
        self.live_text_view.setReadOnly(True)
        terminal_layout.addWidget(self.live_text_view)
        
        split_layout.addWidget(checklist_frame, stretch=1)
        split_layout.addWidget(terminal_frame, stretch=2)
        card_layout.addLayout(split_layout)
        
        progress_layout = QVBoxLayout()
        progress_layout.setSpacing(8)
        
        self.current_status_lbl = QLabel("Initializing...")
        self.current_status_lbl.setStyleSheet("font-size: 12px; color: #E2E8F0; font-weight: 500;")
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        
        progress_layout.addWidget(self.current_status_lbl)
        progress_layout.addWidget(self.progress_bar)
        
        card_layout.addLayout(progress_layout)
        main_layout.addWidget(card)

    def start_generation(self, topic, template, files, custom_instructions, model="qwen2.5:14b", target_pages=5, author_details=None):
        self.log_terminal.clear()
        self.live_text_view.clear()
        self.progress_bar.setValue(0)
        
        for step in self.step_indicators:
            step.set_status('pending')
            
        self.append_log("Starting generation process...")
        self.append_log(f"Topic: '{topic}'")
        self.append_log(f"Model: '{model}'")
        self.append_log(f"Target Length: {target_pages} pages")
        
        self.worker = GenerationWorker(topic, template, files, custom_instructions, model, target_pages, author_details=author_details)
        self.worker.status_update.connect(self.on_status_update)
        self.worker.progress_update.connect(self.on_progress_update)
        self.worker.stream_update.connect(self.on_stream_update)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()
        
    def append_log(self, text):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_terminal.append(f"[{timestamp}] {text}")
        scrollbar = self.log_terminal.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    @Slot(str)
    def on_status_update(self, status):
        self.current_status_lbl.setText(status)
        self.append_log(status)

    @Slot(str)
    def on_stream_update(self, text_chunk):
        self.live_text_view.insertPlainText(text_chunk)
        self.live_text_view.moveCursor(QTextCursor.End)

    @Slot(int)
    def on_progress_update(self, val):
        self.progress_bar.setValue(val)
        if val < 20:
            self.step_indicators[0].set_status('running')
        elif val < 50:
            self.step_indicators[0].set_status('completed')
            self.step_indicators[1].set_status('running')
        elif val < 100:
            self.step_indicators[1].set_status('completed')
            self.step_indicators[2].set_status('running')
        else:
            self.step_indicators[2].set_status('completed')
            
    def on_finished(self, files):
        self.append_log("Generation completed successfully!")
        self.main_window.show_results(files)
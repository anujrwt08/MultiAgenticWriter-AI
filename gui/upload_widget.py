import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QFileDialog, QFrame, 
                             QListWidget, QListWidgetItem, QTextEdit, QComboBox,
                             QGridLayout, QDialog, QDialogButtonBox, QSpinBox,
                             QScrollArea)
from PySide6.QtCore import Qt, Signal

class TemplateCard(QFrame):
    clicked = Signal(str)
    
    def __init__(self, name, description, parent=None):
        super().__init__(parent)
        self.name = name
        self.setObjectName("template_card")
        self.setCursor(Qt.PointingHandCursor)
        self.selected = False
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(6)
        
        self.title_label = QLabel(name)
        self.title_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #FFFFFF;")
        
        self.desc_label = QLabel(description)
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet("font-size: 11px; color: #94A3B8; line-height: 14px;")
        
        layout.addWidget(self.title_label)
        layout.addWidget(self.desc_label)
        self.update_style()
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.name)
            
    def set_selected(self, selected):
        self.selected = selected
        self.update_style()
        
    def update_style(self):
        if self.selected:
            self.setStyleSheet("""
                QFrame#template_card {
                    background-color: #1E293B;
                    border: 2px solid #6366F1;
                    border-radius: 8px;
                }
            """)
        else:
            self.setStyleSheet("""
                QFrame#template_card {
                    background-color: #131924;
                    border: 2px solid #334155;
                    border-radius: 8px;
                }
                QFrame#template_card:hover {
                    border: 2px solid #4F46E5;
                    background-color: #1E293B;
                }
            """)

class FilePreviewDialog(QDialog):
    def __init__(self, filepath, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Preview: {os.path.basename(filepath)}")
        self.resize(800, 600)
        self.setStyleSheet(parent.styleSheet() if parent else "")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        info_lbl = QLabel(f"File Path: {filepath}")
        info_lbl.setObjectName("info_text")
        info_lbl.setWordWrap(True)
        layout.addWidget(info_lbl)
        
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        self.text_area.setStyleSheet("""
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
        layout.addWidget(self.text_area)
        
        self.load_file_content(filepath)
        
        button_box = QDialogButtonBox(QDialogButtonBox.Ok)
        button_box.accepted.connect(self.accept)
        ok_btn = button_box.button(QDialogButtonBox.Ok)
        ok_btn.setStyleSheet("""
            QPushButton {
                background-color: #4F46E5;
                color: white;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #6366F1;
            }
        """)
        layout.addWidget(button_box)
        
    def load_file_content(self, filepath):
        ext = os.path.splitext(filepath)[1].lower()
        try:
            if ext == '.pdf':
                from pypdf import PdfReader
                reader = PdfReader(filepath)
                text = f"--- PDF DOCUMENT ({len(reader.pages)} PAGES) ---\n\n"
                for idx, page in enumerate(reader.pages):
                    extracted = page.extract_text()
                    if extracted:
                        text += f"--- PAGE {idx + 1} ---\n{extracted}\n\n"
            elif ext == '.ipynb':
                import json
                with open(filepath, 'r', encoding='utf-8') as f:
                    nb = json.load(f)
                text = "--- JUPYTER NOTEBOOK ---\n\n"
                for idx, cell in enumerate(nb.get('cells', [])):
                    cell_type = cell.get('cell_type', 'code')
                    source = "".join(cell.get('source', []))
                    text += f"[{idx + 1}] Cell Type: {cell_type.upper()}\n"
                    text += f"{'-' * 40}\n{source}\n"
                    if cell_type == 'code' and cell.get('outputs'):
                        text += "\nOutputs:\n"
                        for out in cell.get('outputs', []):
                            if 'text' in out:
                                text += "".join(out['text'])
                            elif 'data' in out and 'text/plain' in out['data']:
                                text += "".join(out['data']['text/plain'])
                    text += f"\n{'-' * 40}\n\n"
            else:
                with open(filepath, 'r', encoding='utf-8') as f:
                    text = f.read()
            self.text_area.setPlainText(text)
        except Exception as e:
            self.text_area.setPlainText(f"Error loading preview: {str(e)}")

class FileListItemWidget(QWidget):
    def __init__(self, filepath, on_remove_callback, on_preview_callback, parent=None):
        super().__init__(parent)
        filename = os.path.basename(filepath)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)
        
        icon = QLabel("📄")
        icon.setStyleSheet("font-size: 14px;")
        
        name_lbl = QLabel(filename)
        name_lbl.setStyleSheet("font-weight: 500; font-size: 12px; color: #F1F5F9;")
        name_lbl.setToolTip(filepath)
        
        preview_btn = QPushButton("👁️")
        preview_btn.setFixedSize(20, 20)
        preview_btn.setCursor(Qt.PointingHandCursor)
        preview_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 13px;
                padding: 0px;
                margin: 0px;
            }
            QPushButton:hover {
                color: #6366F1;
            }
        """)
        preview_btn.clicked.connect(lambda: on_preview_callback(filepath))
        
        remove_btn = QPushButton("✕")
        remove_btn.setFixedSize(20, 20)
        remove_btn.setCursor(Qt.PointingHandCursor)
        remove_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 13px;
                padding: 0px;
                margin: 0px;
            }
            QPushButton:hover {
                color: #EF4444;
            }
        """)
        remove_btn.clicked.connect(lambda: on_remove_callback(filepath))
        
        layout.addWidget(icon)
        layout.addWidget(name_lbl)
        layout.addStretch()
        layout.addWidget(preview_btn)
        layout.addWidget(remove_btn)

class UploadWidget(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.selected_files = []
        self.selected_template = "IEEE"
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(16)
        
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFrameShape(QFrame.NoFrame)
        left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        left_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        left_scroll.setStyleSheet("background: transparent;")
        
        left_column = QWidget()
        left_column.setStyleSheet("background: transparent;")
        left_layout = QVBoxLayout(left_column)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(16)
        
        topic_card = QFrame()
        topic_card.setObjectName("card_panel")
        topic_card_layout = QVBoxLayout(topic_card)
        topic_card_layout.setContentsMargins(18, 18, 18, 18)
        topic_card_layout.setSpacing(8)
        
        topic_hdr = QLabel("Research Topic")
        topic_hdr.setObjectName("section_heading")
        topic_desc = QLabel("Enter the core subject matter, hypothesis, or thesis statement.")
        topic_desc.setObjectName("info_text")
        
        self.topic_input = QLineEdit()
        self.topic_input.setPlaceholderText("e.g. Impact of Quantum Computing on Modern Cryptography...")
        self.topic_input.textChanged.connect(self.validate_inputs)
        
        topic_card_layout.addWidget(topic_hdr)
        topic_card_layout.addWidget(topic_desc)
        topic_card_layout.addWidget(self.topic_input)
        
        instr_hdr = QLabel("Custom Instructions (Optional)")
        instr_hdr.setObjectName("section_heading")
        self.custom_instructions = QTextEdit()
        self.custom_instructions.setPlaceholderText("e.g. Ensure the methodology section focuses heavily on the Python scripts provided.")
        self.custom_instructions.setFixedHeight(80)
        topic_card_layout.addWidget(instr_hdr)
        topic_card_layout.addWidget(self.custom_instructions)
        
        # Target Page Count
        pages_layout = QHBoxLayout()
        pages_lbl = QLabel("Target Page Count:")
        pages_lbl.setStyleSheet("font-weight: bold; font-size: 13px; color: #F1F5F9;")
        self.page_spin = QSpinBox()
        self.page_spin.setRange(1, 50)
        self.page_spin.setValue(5)
        self.page_spin.setFixedHeight(35)
        self.page_spin.setFixedWidth(80)
        self.page_spin.setCursor(Qt.PointingHandCursor)
        pages_layout.addWidget(pages_lbl)
        pages_layout.addWidget(self.page_spin)
        pages_layout.addStretch()
        topic_card_layout.addLayout(pages_layout)
        
        left_layout.addWidget(topic_card)
        
        # Author Details Panel
        author_card = QFrame()
        author_card.setObjectName("card_panel")
        author_card_layout = QVBoxLayout(author_card)
        author_card_layout.setContentsMargins(18, 18, 18, 18)
        author_card_layout.setSpacing(8)
        
        author_hdr = QLabel("Author & Institution Details")
        author_hdr.setObjectName("section_heading")
        author_card_layout.addWidget(author_hdr)
        
        author_grid = QGridLayout()
        author_grid.setSpacing(10)
        
        self.author_name_input = QLineEdit()
        self.author_name_input.setPlaceholderText("e.g. Student Intern")
        self.author_name_input.setText("Student Intern")
        
        self.author_inst_input = QLineEdit()
        self.author_inst_input.setPlaceholderText("e.g. University of Technology")
        self.author_inst_input.setText("University of Technology")
        
        self.author_dept_input = QLineEdit()
        self.author_dept_input.setPlaceholderText("e.g. Department of Computer Science")
        self.author_dept_input.setText("Department of Computer Science")
        
        self.author_email_input = QLineEdit()
        self.author_email_input.setPlaceholderText("e.g. student@university.edu")
        self.author_email_input.setText("student@university.edu")
        
        self.mentor_name_input = QLineEdit()
        self.mentor_name_input.setPlaceholderText("Optional (e.g. Academic Mentor)")
        
        self.mentor_email_input = QLineEdit()
        self.mentor_email_input.setPlaceholderText("Optional (e.g. mentor@university.edu)")
        
        lbl_style = "font-weight: bold; color: #94A3B8;"
        lbl_name = QLabel("Author Name:")
        lbl_name.setStyleSheet(lbl_style)
        lbl_inst = QLabel("Institution:")
        lbl_inst.setStyleSheet(lbl_style)
        lbl_dept = QLabel("Department:")
        lbl_dept.setStyleSheet(lbl_style)
        lbl_email = QLabel("Email:")
        lbl_email.setStyleSheet(lbl_style)
        lbl_mentor = QLabel("Mentor Name:")
        lbl_mentor.setStyleSheet(lbl_style)
        lbl_memail = QLabel("Mentor Email:")
        lbl_memail.setStyleSheet(lbl_style)
        
        author_grid.addWidget(lbl_name, 0, 0)
        author_grid.addWidget(self.author_name_input, 0, 1)
        author_grid.addWidget(lbl_inst, 0, 2)
        author_grid.addWidget(self.author_inst_input, 0, 3)
        
        author_grid.addWidget(lbl_dept, 1, 0)
        author_grid.addWidget(self.author_dept_input, 1, 1)
        author_grid.addWidget(lbl_email, 1, 2)
        author_grid.addWidget(self.author_email_input, 1, 3)
        
        author_grid.addWidget(lbl_mentor, 2, 0)
        author_grid.addWidget(self.mentor_name_input, 2, 1)
        author_grid.addWidget(lbl_memail, 2, 2)
        author_grid.addWidget(self.mentor_email_input, 2, 3)
        
        author_card_layout.addLayout(author_grid)
        left_layout.addWidget(author_card)
        
        sources_card = QFrame()
        sources_card.setObjectName("card_panel")
        sources_card_layout = QVBoxLayout(sources_card)
        sources_card_layout.setContentsMargins(18, 18, 18, 18)
        sources_card_layout.setSpacing(10)
        
        sources_hdr_layout = QHBoxLayout()
        sources_hdr = QLabel("Reference Documents (Code, Notebooks, PDFs)")
        sources_hdr.setObjectName("section_heading")
        
        self.upload_btn = QPushButton("Add Files")
        self.upload_btn.setObjectName("secondary_btn")
        self.upload_btn.setCursor(Qt.PointingHandCursor)
        self.upload_btn.clicked.connect(self.select_files)
        
        sources_hdr_layout.addWidget(sources_hdr)
        sources_hdr_layout.addStretch()
        sources_hdr_layout.addWidget(self.upload_btn)
        
        self.file_list_widget = QListWidget()
        self.file_list_widget.setFixedHeight(120)
        self.placeholder_lbl = QLabel("No reference documents added yet.\nPress 'Add Files' to select files.")
        self.placeholder_lbl.setAlignment(Qt.AlignCenter)
        self.placeholder_lbl.setStyleSheet("color: #64748B; font-size: 13px; line-height: 18px;")
        
        list_container = QFrame()
        list_container_layout = QVBoxLayout(list_container)
        list_container_layout.setContentsMargins(0, 0, 0, 0)
        list_container_layout.addWidget(self.file_list_widget)
        list_container_layout.addWidget(self.placeholder_lbl)
        
        sources_card_layout.addLayout(sources_hdr_layout)
        sources_card_layout.addWidget(list_container)
        left_layout.addWidget(sources_card)
        
        right_column = QWidget()
        right_layout = QVBoxLayout(right_column)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(16)
        
        template_card_container = QFrame()
        template_card_container.setObjectName("card_panel")
        template_card_container_layout = QVBoxLayout(template_card_container)
        template_card_container_layout.setContentsMargins(18, 18, 18, 18)
        template_card_container_layout.setSpacing(12)
        
        temp_hdr = QLabel("Document Template")
        temp_hdr.setObjectName("section_heading")
        template_card_container_layout.addWidget(temp_hdr)
        
        self.cards = []
        templates_data = [
            ("IEEE", "Double-column format for technical papers."),
            ("ACM", "Modern publication style for computing research."),
            ("Springer", "Single-column format for scientific articles."),
            ("Assignment", "Standard single-column format for homework."),
            ("Internship Report", "Structured layout with cover page & TOC.")
        ]
        
        temp_grid = QGridLayout()
        temp_grid.setSpacing(10)
        
        for idx, (name, desc) in enumerate(templates_data):
            card = TemplateCard(name, desc)
            card.clicked.connect(self.on_template_selected)
            row = idx // 2
            col = idx % 2
            temp_grid.addWidget(card, row, col)
            self.cards.append(card)
            
        template_card_container_layout.addLayout(temp_grid)
        self.cards[0].set_selected(True)
        right_layout.addWidget(template_card_container)
        
        # Model Selection Panel
        model_panel = QFrame()
        model_panel.setObjectName("card_panel")
        model_panel_layout = QVBoxLayout(model_panel)
        model_panel_layout.setContentsMargins(18, 18, 18, 18)
        model_panel_layout.setSpacing(8)
        
        model_hdr = QLabel("LLM Model Engine")
        model_hdr.setObjectName("section_heading")
        model_desc = QLabel("Select from local Ollama models. 7B/3B models run faster and are more stable on low-VRAM GPUs.")
        model_desc.setObjectName("info_text")
        model_desc.setWordWrap(True)
        
        self.model_combo = QComboBox()
        self.model_combo.setFixedHeight(40)
        self.model_combo.setCursor(Qt.PointingHandCursor)
        
        model_panel_layout.addWidget(model_hdr)
        model_panel_layout.addWidget(model_desc)
        model_panel_layout.addWidget(self.model_combo)
        right_layout.addWidget(model_panel)
        
        # Populate models list
        self.populate_models()
        
        run_panel = QFrame()
        run_panel.setObjectName("card_panel")
        run_layout = QVBoxLayout(run_panel)
        run_layout.setContentsMargins(18, 18, 18, 18)
        
        self.gen_btn = QPushButton("✨ Generate Manuscript")
        self.gen_btn.setObjectName("primary_action_btn")
        self.gen_btn.setCursor(Qt.PointingHandCursor)
        self.gen_btn.setFixedHeight(50)
        self.gen_btn.clicked.connect(self.trigger_generation)
        self.gen_btn.setEnabled(False) 
        
        run_layout.addWidget(self.gen_btn)
        right_layout.addWidget(run_panel)
        
        left_scroll.setWidget(left_column)
        content_layout.addWidget(left_scroll, stretch=3)
        content_layout.addWidget(right_column, stretch=2)
        main_layout.addLayout(content_layout)
        self.update_file_list_view()

    def on_template_selected(self, name):
        self.selected_template = name
        for card in self.cards:
            card.set_selected(card.name == name)

    def select_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Select Files", "", "Supported Files (*.pdf *.ipynb *.py *.txt *.cpp);;All Files (*)")
        if files:
            for f in files:
                if f not in self.selected_files:
                    self.selected_files.append(f)
            self.update_file_list_view()

    def remove_file(self, filepath):
        if filepath in self.selected_files:
            self.selected_files.remove(filepath)
            self.update_file_list_view()

    def update_file_list_view(self):
        self.file_list_widget.clear()
        if not self.selected_files:
            self.file_list_widget.hide()
            self.placeholder_lbl.show()
        else:
            self.placeholder_lbl.hide()
            self.file_list_widget.show()
            for f in self.selected_files:
                item = QListWidgetItem(self.file_list_widget)
                item_widget = FileListItemWidget(f, self.remove_file, self.show_file_preview)
                item.setSizeHint(item_widget.sizeHint())
                self.file_list_widget.setItemWidget(item, item_widget)

    def validate_inputs(self):
        self.gen_btn.setEnabled(len(self.topic_input.text().strip()) > 0)

    def reset_inputs(self):
        self.topic_input.clear()
        self.custom_instructions.clear()
        self.selected_files = []
        self.update_file_list_view()
        self.on_template_selected("IEEE")
        self.page_spin.setValue(5)
        self.author_name_input.setText("Student Intern")
        self.author_inst_input.setText("University of Technology")
        self.author_dept_input.setText("Department of Computer Science")
        self.author_email_input.setText("student@university.edu")
        self.mentor_name_input.clear()
        self.mentor_email_input.clear()
        # Reset model selection to default if exists
        idx = self.model_combo.findText("qwen2.5:14b")
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)
        else:
            self.model_combo.setCurrentIndex(0)

    def trigger_generation(self):
        topic = self.topic_input.text().strip()
        custom_instructions = self.custom_instructions.toPlainText().strip()
        selected_model = self.model_combo.currentText()
        target_pages = self.page_spin.value()
        
        author_details = {
            "name": self.author_name_input.text().strip(),
            "institution": self.author_inst_input.text().strip(),
            "department": self.author_dept_input.text().strip(),
            "email": self.author_email_input.text().strip(),
            "mentor_name": self.mentor_name_input.text().strip(),
            "mentor_email": self.mentor_email_input.text().strip()
        }
        
        if topic:
            self.main_window.start_processing(topic, self.selected_template, self.selected_files, custom_instructions, selected_model, target_pages, author_details=author_details)

    def show_file_preview(self, filepath):
        dialog = FilePreviewDialog(filepath, self)
        dialog.exec()

    def fetch_local_models(self):
        import requests
        try:
            res = requests.get("http://localhost:11434/api/tags", timeout=5)
            if res.status_code == 200:
                data = res.json()
                models = [m["name"] for m in data.get("models", []) if "embed" not in m["name"].lower()]
                return models
        except Exception:
            pass
        return []

    def populate_models(self):
        self.model_combo.clear()
        models = self.fetch_local_models()
        if models:
            self.model_combo.addItems(models)
            idx = self.model_combo.findText("qwen2.5:14b")
            if idx >= 0:
                self.model_combo.setCurrentIndex(idx)
            else:
                self.model_combo.setCurrentIndex(0)
        else:
            self.model_combo.addItems(["qwen2.5:14b", "qwen2.5:7b", "qwen2.5:3b"])
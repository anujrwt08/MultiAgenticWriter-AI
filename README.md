# ResearchWriter AI 📝
### *Autonomous Agentic Manuscript Writer*

ResearchWriter AI is an offline, private, and local agentic writing assistant powered by **LangGraph**, **Ollama**, and **PySide6**. It allows users to write comprehensive research papers, assignments, and internship reports directly from raw reference files (like PDFs, Jupyter notebooks, Python scripts, and text files). It automates outline generation, drafts section-by-section LaTeX code guided by context RAG searches, fixes compiler syntax bugs in real time, and compiles the final product into a publication-ready PDF.

---

## 🏛️ System Architecture

ResearchWriter AI uses an iterative Multi-Agent loop designed with **LangGraph** to construct high-page-count documents without hitting context or output limits:

```mermaid
graph TD
    A[Start: Upload Files & Select Topic/Template] --> B[RAG: Ingest Documents into Vector DB]
    B --> C[Planner Agent: Design outline from Topic & Reference Context]
    C --> D[Drafter Agent: Write Section raw LaTeX]
    D --> E[Reviewer Agent: Check LaTeX structural syntax]
    E -- Errors Found --> F[Revision Loop: Correct section LaTeX]
    F --> D
    E -- PASS / Max Revisions --> G{More Sections?}
    G -- Yes --> H[Increment Section Index]
    H --> D
    G -- No --> I[Compiler: Stitch document and compile PDF via pdflatex]
    I --> J[Finish: Display results in Tabbed GUI PDF/Code Viewer]
```

---

## ✨ Features

- **Local & Private RAG (Retrieval-Augmented Generation)**: Uses a local **FAISS** vector store and `nomic-embed-text` embeddings via Ollama to index PDFs, `.ipynb` notebooks, `.py`, and `.txt` files. The agent treats this uploaded reference data as the absolute ground truth to avoid hallucinated claims.
- **Dynamic Outlines**: Tailors sections based on academic template guidelines:
  - **IEEE**: Multi-column conference format (incorporating custom author & mentor details).
  - **ACM**: High-quality computer science double-column layout.
  - **Springer**: Standard single-column scientific style.
  - **Assignment**: Single-column academic format for coursework.
  - **Internship Report**: Professional report layout containing a custom title page and automatic Table of Contents.
- **Dynamic Author & Affiliation Details**: Allows users to specify their Name, Department, Institution, Email, and Mentor details. It automatically configures single-column or multi-column layout authors matching style guidelines.
- **Syntax Correction Loop**: A dedicated Reviewer Agent checks for unclosed brackets, missing packages, unescaped characters, or compiling warnings and instructs the Drafter Agent to revise them before passing.
- **Polished PySide6 UI**:
  - Dark-mode responsive aesthetic with custom scroll area containment.
  - Real-time pipeline status checks, log streams, and live code generation viewer.
  - **Double-Tabbed Results Screen** containing a high-performance **PDF Previewer** (via `QWebEngineView`) and a syntax-themed **LaTeX Source Code Editor** with a copy-to-clipboard button.

---

## 📋 Prerequisites

Before running the application, make sure you have installed:

1. **Python 3.8+**
2. **Ollama**: Download and install it from [ollama.com](https://ollama.com).
3. **Local Models**: Run the following commands to pull the necessary models:
   ```bash
   ollama pull nomic-embed-text
   ollama pull qwen2.5:14b
   # Optionally, for lower VRAM cards:
   ollama pull qwen2.5:7b
   ollama pull qwen2.5:3b
   ```
4. **LaTeX Compiler**: Ensure `pdflatex` is installed on your system path:
   * **Windows**: Install [MikTeX](https://miktex.org/) or [TeX Live](https://www.tug.org/texlive/).
   * **macOS**: Install [MacTeX](https://www.tug.org/mactex/).
   * **Linux**: Install via package manager: `sudo apt install texlive-latex-extra`.

---

## ⚙️ Installation & Setup

1. **Clone the Repository**:
   ```bash
   git clone <repository-url>
   cd "ResearchWriter AI"
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify LaTeX Compiler**:
   Verify that `pdflatex --version` runs successfully from your terminal.

---

## 🚀 Running the Application

Ensure Ollama is running in the background, then launch the application using:

```bash
python app.py
```

---

## 📂 Project Structure

```
├── agents/
│   ├── __init__.py
│   └── planner.py           # Generation Worker, LangGraph state machine, Agents (Planner, Drafter, Reviewer)
├── gui/
│   ├── __init__.py
│   ├── main_window.py      # Application entry main window stack
│   ├── progress_widget.py  # Live compilation status pipeline and console text logger
│   ├── results_widget.py   # Double-Tabbed PDF preview and LaTeX Code copy window
│   ├── styles.py           # Global dark theme stylesheet (harmonious HSL layout)
│   └── upload_widget.py    # Form containing details fields, file uploads, templates, model selector
├── parsers/
│   ├── __init__.py
│   ├── file_parser.py      # Entry routing for PDF, Python scripts, ipynb parsing
│   └── pdf_parser.py       # Helper for extracting PDF content page-by-page
├── rag/
│   ├── __init__.py
│   └── vector_store.py     # Local FAISS database builder using nomic-embed-text embeddings
├── output/                 # Temporary compilation output cache
│   ├── paper.tex           # Compiled output LaTeX code
│   └── paper.pdf           # Compiled output PDF preview
├── app.py                  # Main PySide6 Application entrypoint
├── requirements.txt        # PIP Dependency package requirements
└── README.md               # User documentation
```

---

## 📝 Usage Guide

1. **Launch the Application**: Run `python app.py`.
2. **Enter Research Details**:
   - Provide a research topic.
   - Enter optional custom formatting or guidance instructions.
   - Adjust the target page count.
3. **Fill Author & Institution Card**:
   - Enter your name, institution, department, and email.
   - Provide co-author or mentor details (if applicable).
4. **Ingest Reference Source Files**:
   - Click "Add Files" to upload files containing data, scripts, or documentation. Click the 👁️ icon to preview parsed document strings.
5. **Select Template & Local Model Engine**:
   - Choose a publication target template (e.g. IEEE).
   - Select the local Ollama model engine you pulled (e.g. `qwen2.5:14b`).
6. **Generate Manuscript**:
   - Click **Generate Manuscript**.
   - Track progress live through the pipeline indicators, system logs, and live code stream view.
7. **View & Copy Results**:
   - Once completed, inspect the compiled document inside the **PDF Document Preview** tab.
   - Click the **LaTeX Source Code** tab and press **Copy LaTeX Code** to copy it directly to your clipboard for external compiler tools (e.g., Overleaf).

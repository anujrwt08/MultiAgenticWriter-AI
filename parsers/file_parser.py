import os
import json
from pypdf import PdfReader

def extract_text_from_files(file_paths):
    text = ""
    for path in file_paths:
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext == '.pdf':
                reader = PdfReader(path)
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
            elif ext == '.ipynb':
                with open(path, 'r', encoding='utf-8') as f:
                    nb = json.load(f)
                    for cell in nb.get('cells', []):
                        if cell['cell_type'] == 'markdown':
                            text += "".join(cell.get('source', [])) + "\n"
                        elif cell['cell_type'] == 'code':
                            text += "Code:\n" + "".join(cell.get('source', [])) + "\n"
                            for out in cell.get('outputs', []):
                                if 'text' in out:
                                    text += "Output:\n" + "".join(out['text']) + "\n"
            else:
                with open(path, 'r', encoding='utf-8') as f:
                    text += f.read() + "\n"
        except Exception as e:
            print(f"Error reading {path}: {e}")
    return text
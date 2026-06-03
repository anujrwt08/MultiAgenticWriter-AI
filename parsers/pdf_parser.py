from pypdf import PdfReader

def extract_text_from_pdfs(file_paths):
    text = ""
    for path in file_paths:
        try:
            reader = PdfReader(path)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error reading {path}: {e}")
    return text
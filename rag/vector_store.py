from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

class RAGSystem:
    def __init__(self):
        self.embeddings = OllamaEmbeddings(model="nomic-embed-text")
        self.vector_store = None

    def ingest_text(self, text):
        if not text.strip():
            return
        # Slightly larger chunks to keep context intact
        splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=300)
        chunks = splitter.split_text(text)
        if chunks:
            self.vector_store = FAISS.from_texts(chunks, self.embeddings)

    def get_context(self, query, k=15): # <--- CHANGED FROM 3 TO 15
        if not self.vector_store:
            return ""
        docs = self.vector_store.similarity_search(query, k=k)
        return "\n\n".join([d.page_content for d in docs])
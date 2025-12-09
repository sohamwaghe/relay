import os
import chromadb
from chromadb.utils import embedding_functions
from .llm import LocalLLM
from config import KB_DIR, LLM_MODEL

class RAGSystem:
    def __init__(self):
        self.chroma_client = chromadb.Client()
        # Using a simple default embedding function for now, or we can use Ollama if needed
        # For simplicity and speed, let's start with Chroma's default (all-MiniLM-L6-v2)
        # unless user wants to route everything through Ollama.
        self.embedding_fn = embedding_functions.DefaultEmbeddingFunction()
        
        self.collection = self.chroma_client.get_or_create_collection(
            name="relay_knowledge",
            embedding_function=self.embedding_fn
        )
        self.llm = LocalLLM()

    def ingest_knowledge_base(self):
        """Reads all files in knowledge_base directory and adds them to vector DB."""
        files = [f for f in os.listdir(KB_DIR) if os.path.isfile(os.path.join(KB_DIR, f))]
        
        documents = []
        ids = []
        metadatas = []
        
        for i, filename in enumerate(files):
            path = os.path.join(KB_DIR, filename)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    documents.append(content)
                    ids.append(filename)
                    metadatas.append({"source": filename})
            except Exception as e:
                print(f"Failed to read {filename}: {e}")

        if documents:
            # Upsert checks for existing IDs and updates them
            self.collection.upsert(
                documents=documents,
                ids=ids,
                metadatas=metadatas
            )
            return len(documents)
        return 0

    def retrieve(self, query, n_results=3):
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        return results['documents'][0] if results['documents'] else []

    def get_context_string(self, query):
        docs = self.retrieve(query)
        return "\n\n".join(docs)

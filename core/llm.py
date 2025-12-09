import ollama
from config import LLM_MODEL

class LocalLLM:
    def __init__(self, model_name=LLM_MODEL):
        self.model_name = model_name

    def generate(self, prompt, system_prompt="You are a helpful assistant."):
        try:
            response = ollama.chat(model=self.model_name, messages=[
                {
                    'role': 'system',
                    'content': system_prompt,
                },
                {
                    'role': 'user',
                    'content': prompt,
                },
            ])
            return response['message']['content']
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return f"Error generating response: {e}"

    def get_embedding(self, text):
        try:
            # Using nomic-embed-text for embeddings often paired with Ollama
            # Or just use the main model if it supports embeddings
            response = ollama.embeddings(model=self.model_name, prompt=text)
            return response['embedding']
        except Exception as e:
            print(f"Error getting embedding: {e}")
            return []

import os
from typing import List, Dict

class VectorStore:
    def __init__(self, knowledge_base_path: str):
        self.kb_path = knowledge_base_path
        self.documents: Dict[str, str] = {}
        self._load_documents()

    def _load_documents(self):
        if not os.path.exists(self.kb_path):
            print(f"Warning: Knowledge base path {self.kb_path} not found.")
            return

        for filename in os.listdir(self.kb_path):
            if filename.endswith(".md") or filename.endswith(".txt"):
                file_path = os.path.join(self.kb_path, filename)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        self.documents[filename] = f.read()
                except Exception as e:
                    print(f"Error reading {filename}: {e}")

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, str]]:
        """
        Simple keyword-based search.
        Returns a list of dicts with 'source' and 'content' keys.
        """
        query_terms = query.lower().split()
        results = []

        for filename, content in self.documents.items():
            content_lower = content.lower()
            score = 0
            # Basic scoring: count occurrences of query terms
            for term in query_terms:
                score += content_lower.count(term)
            
            if score > 0:
                results.append({
                    "source": filename,
                    "content": content, # Returning full content for this MVP since docs are small
                    "score": score
                })

        # Sort by score descending
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

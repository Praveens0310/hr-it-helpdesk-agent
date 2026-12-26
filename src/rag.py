import os
import glob
from typing import List, Dict

BASE_DIR = r"C:/Users/Praveen Saxena/Desktop/hr-it-helpdesk-agent"

class PolicyRAG:
    def __init__(self, policies_dir: str = None):
        self.policies_dir = policies_dir or os.path.join(BASE_DIR, "data", "policies")
        self.documents: List[Dict[str, str]] = []
        self.load_documents()

    def load_documents(self):
        pattern = os.path.join(self.policies_dir, "*.md")
        for filepath in glob.glob(pattern):
            filename = os.path.basename(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
                self.documents.append({
                    "source": filename,
                    "title": filename.replace(".md", "").replace("_", " ").title(),
                    "content": content
                })

    def search(self, query: str, top_k: int = 2) -> List[Dict[str, str]]:
        query_lower = query.lower()
        scored = []
        query_words = set(query_lower.split())
        
        for doc in self.documents:
            text = (doc["title"] + " " + doc["content"]).lower()
            score = sum(1 for word in query_words if word in text)
            if score > 0:
                scored.append((score, doc))
                
        scored.sort(key=lambda x: x[0], reverse=True)
        results = [item[1] for item in scored[:top_k]]
        
        if not results and self.documents:
            results = self.documents[:top_k]
            
        return results

    def query_rag(self, query: str) -> str:
        docs = self.search(query)
        if not docs:
            return "No relevant HR/IT policies found."
        
        context_parts = []
        for d in docs:
            context_parts.append(f"[Source: {d['source']}]\n{d['content']}")
        
        return "\n\n".join(context_parts)

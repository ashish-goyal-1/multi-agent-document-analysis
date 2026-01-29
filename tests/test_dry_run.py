import sys
import os
import unittest
from unittest.mock import MagicMock, patch

# Add parent dir to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.vector_store import VectorStore
from mcp_server.tools import DOCUMENT_RETRIEVER_TOOL

class TestProject(unittest.TestCase):
    def test_vector_store(self):
        print("\nTesting VectorStore...")
        kb_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "knowledge_base")
        store = VectorStore(kb_path)
        
        # Test loading
        self.assertTrue(len(store.documents) > 0, "Should load documents")
        
        # Test search
        results = store.search("performance", top_k=1)
        self.assertTrue(len(results) > 0, "Should find performance doc")
        self.assertIn("doc1_performance", results[0]["source"], "Should return correct source")
        print("VectorStore OK")

    @patch.dict(os.environ, {"OPENAI_API_KEY": ""})
    @patch("requests.post")
    def test_manager_agent_no_key(self, mock_post):
        print("\nTesting ManagerAgent logic (No API Key Fallback)...")
        # Reload module to pick up env var change
        import orchestrator.manager
        import importlib
        importlib.reload(orchestrator.manager)
        from orchestrator.manager import ManagerAgent
        
        # Mock MCP Server response (List of content blocks)
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "content": [
                {"type": "text", "text": "Fallback Doc Content"}
            ]
        }
        mock_post.return_value = mock_response
        
        manager = ManagerAgent()
        result = manager.process("test input")
        
        # We expect context to be the joined string
        self.assertIn("Fallback Doc Content", result["context"], "Should contain retrieved doc content via heuristic")
        print("ManagerAgent Fallback OK")

    @patch.dict(os.environ, {"OPENAI_API_KEY": ""})
    def test_specialist_agent_no_key(self):
        print("\nTesting SpecialistAgent logic (No API Key Fallback)...")
        # Reload module
        import orchestrator.specialist
        import importlib
        importlib.reload(orchestrator.specialist)
        from orchestrator.specialist import SpecialistAgent
        
        specialist = SpecialistAgent()
        answer = specialist.process("query", "context")
        
        self.assertIn("Dry Run Mode", answer, "Should return dry run message")
        print("SpecialistAgent Fallback OK")

if __name__ == "__main__":
    unittest.main()

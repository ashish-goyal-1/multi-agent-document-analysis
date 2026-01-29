import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

# Configuration
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")

class ManagerAgent:
    def __init__(self):
        self.client = None
        if OPENAI_API_KEY:
            from openai import OpenAI
            self.client = OpenAI(api_key=OPENAI_API_KEY)
        # Fallback to Anthropic if needed can be added here, but keeping it simple for MVP
        
    def process(self, user_query: str) -> dict:
        """
        Analyzes the query and decides if retrieval is needed.
        Returns a dictionary with 'context' and 'original_query'.
        """
        print(f"\n[Manager] Analyzing query: '{user_query}'...")
        
        # 1. Decide on tool usage
        tool_decision = self._decide_tool_usage(user_query)
        
        unique_docs = {} # Deduplication map: content -> source_name
        
        if tool_decision and tool_decision.get("should_retrieve"):
            print(f"[Manager] Decision: Retrieval REQUIRED. Reason: {tool_decision.get('reason')}")
            
            # Handle multiple queries
            queries = tool_decision.get("search_queries", [])
            # Fallback for legacy single query if specific model behavior drifts, though prompt is updated
            if not queries and tool_decision.get("search_query"):
                queries = [tool_decision.get("search_query")]
                
            for q in queries:
                print(f"[Manager] Calling MCP Tool 'document_retriever' with query: '{q}'...")
                # 2. Call MCP Server per query
                results_list = self._call_mcp_server(q)
                
                # 3. Deduplicate
                for item in results_list:
                    # Simple deduplication by content hash or direct string
                    if item not in unique_docs:
                        unique_docs[item] = "retrieved"
                        
            print(f"[Manager] Collected {len(unique_docs)} unique documents across {len(queries)} queries.")
        else:
            print("[Manager] Decision: Retrieval NOT required.")
            
        # Join unique docs for context
        context = "\n\n".join(unique_docs.keys())

        return {
            "original_query": user_query,
            "context": context
        }

    def _decide_tool_usage(self, query: str) -> dict:
        """
        Uses LLM to decide if we need to search.
        Falls back to heuristic if no LLM client is available.
        """
        if not self.client:
            print("[Manager] Warning: No LLM client available (OPENAI_API_KEY missing). Using heuristic fallback.")
            # Heuristic: Always retrieve for MVP dry-run safety, using the query as is.
            return {
                "should_retrieve": True,
                "reason": "Heuristic fallback: No API key provided.",
                "search_queries": [query] 
            }

        system_prompt = """You are a Manager Agent. Your job is to decide if a user's question requires looking up internal technical documents.
        
        Available Tools:
        - document_retriever(query: str): Searches the internal knowledge base.

        Output a valid JSON object with:
        - "should_retrieve": boolean
        - "reason": string (short explanation)
        - "search_queries": list[string] (A list of 1-3 distinct search queries to maximize coverage. e.g. ["Q3 performance", "pipeline retry policy"])
        """
        
        try:
            response = self.client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                response_format={"type": "json_object"},
                temperature=0.1
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            print(f"[Manager] Error in decision step: {e}")
            return None

    def _call_mcp_server(self, query: str) -> list:
        """
        Makes HTTP POST to the MCP server. Returns a list of strings (document contents).
        """
        try:
            payload = {
                "name": "document_retriever",
                "arguments": {"query": query}
            }
            response = requests.post(f"{MCP_SERVER_URL}/mcp/v1/tools/call", json=payload)
            response.raise_for_status()
            
            result = response.json()
            
            # Extract text from the content block(s)
            docs = []
            if result.get("content"):
                for item in result["content"]:
                    if item.get("type") == "text":
                        docs.append(item.get("text"))
            return docs
        except Exception as e:
            print(f"[Manager] Error calling MCP server: {e}")
            return []

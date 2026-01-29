from pydantic import BaseModel, Field
from typing import List, Optional

class ToolCall(BaseModel):
    name: str
    arguments: dict

class ToolResult(BaseModel):
    content: List[dict]
    is_error: bool = False

# Tool Definition Schema (for LLM consumption)
DOCUMENT_RETRIEVER_TOOL = {
    "name": "document_retriever",
    "description": "Searches the internal technical knowledge base for documents relevant to the query. Use this to find information about performance reports, architecture, or roadmaps.",
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query string, e.g., 'Q3 performance' or 'data pipeline retry'"
            }
        },
        "required": ["query"]
    }
}

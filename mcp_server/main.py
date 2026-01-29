import os
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
from .vector_store import VectorStore
from .tools import DOCUMENT_RETRIEVER_TOOL

app = FastAPI(title="MCP Document Tool Server")

# Initialize VectorStore
# Assuming knowledge_base is at the root of the project, one level up from mcp_server
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB_PATH = os.path.join(BASE_DIR, "knowledge_base")
vector_store = VectorStore(KB_PATH)

class ToolCallRequest(BaseModel):
    name: str
    arguments: dict

@app.get("/mcp/v1/tools/list")
async def list_tools():
    """
    List available tools.
    """
    return {
        "tools": [DOCUMENT_RETRIEVER_TOOL]
    }

@app.post("/mcp/v1/tools/call")
async def call_tool(request: ToolCallRequest):
    """
    Execute a tool call.
    """
    if request.name != "document_retriever":
        raise HTTPException(status_code=404, detail=f"Tool '{request.name}' not found.")

    query = request.arguments.get("query")
    if not query:
        raise HTTPException(status_code=400, detail="Missing 'query' argument.")

    # Execute search
    results = vector_store.search(query, top_k=2) # Fetch top 2 as per requirement hint
    
    # Format text output
    content_list = []
    if not results:
        content_list.append({
            "type": "text",
            "text": "No relevant documents found in the knowledge base."
        })
    else:
        for res in results:
            # Create a separate content block for each document
            # This allows the client to parse/deduplicate them easily
            doc_text = f"--- Source: {res['source']} ---\n{res['content']}"
            content_list.append({
                "type": "text",
                "text": doc_text
            })

    # Return MCP compatible result
    return {
        "content": content_list,
        "is_error": False
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

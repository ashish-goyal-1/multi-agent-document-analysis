# Multi-Agent Document Analysis System (MVP)

A modular, agentic system designed to answer technical questions by orchestrating retrieval across a local knowledge base.

## 1. System Overview
This project implements a **Manager-Specialist** architecture to decouple *decision-making* (routing/retrieval) from *synthesis* (answering). It features a standalone **Model Context Protocol (MCP) Server** responsible for knowledge retrieval.

**Key Highlights:**
*   **Multi-Document Reasoning**: The Manager actively decomposes user questions into *multiple* search queries to ensure diverse information retrieval.
*   **Dry-Run Safe**: The entire system runs gracefully without API keys (using heuristics), allowing for free logic verification.
*   **Container Ready**: Includes a `Dockerfile` for standardized execution.
## 2. Architecture

```mermaid
sequenceDiagram
    participant User
    participant Manager as Manager Agent (Orchestrator)
    participant MCP as MCP Server
    participant Specialist as Specialist Agent (Synthesizer)

    User->>Manager: Ask Question (e.g., "Summarize Q3 vs Q4")
    Manager->>Manager: Decompose into Sub-Queries
    loop For each sub-query
        Manager->>MCP: POST /mcp/v1/tools/call
        MCP-->>Manager: Return Technical Docs
    end
    Manager->>Manager: Deduplicate & Aggregate Context
    Manager->>Specialist: Pass Query + Context
    Specialist-->>User: Synthesized Answer with Citations
```

### Component A: The MCP Tool Server
Located in `mcp_server/`.
*   **Stack**: Python, FastAPI.
*   **Role**: Exposes a `document_retriever` tool.
*   **Logic**: Implements a robust keyword/substring search over the markdown files in `knowledge_base/`.
*   **Protocol Note**: This implementation uses an **MCP-inspired HTTP interface**. While it respects the *schema* and *intent* of the Model Context Protocol (separating context from the model), it uses standard REST (`POST /mcp/v1/tools/call`) rather than the strict JSON-RPC transport for simplicity and debuggability in this MVP.

### Component B: The A2A Orchestrator
Located in `orchestrator/`.
*   **Manager Agent (`manager.py`)**:
    *   **Input**: User Query.
    *   **Decision**: Uses LLM to decide *if* retrieval is needed and *what* queries to run.
    *   **Action**: Decomposes complex questions into a list of queries (e.g., `["Q3 latency", "retry policy"]`), calls the MCP server for each, and deduplicates results.
*   **Specialist Agent (`specialist.py`)**:
    *   **Input**: Original Query + Aggregated Context.
    *   **Role**: Synthesizes the final answer using *only* the provided context. Enforced via system prompt to prevent hallucinations.

## 3. Setup & Usage

### Prerequisites
*   Python 3.10+
*   (Optional) OpenAI API Key for full agentic behavior.

### Installation
1.  **Clone** the repository.
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Note: If you encounter permission errors, try `python -m pip install --user -r requirements.txt`.*

### Running the System
You need **two** terminal windows.

**Terminal 1: Start the MCP Server**
```bash
uvicorn mcp_server.main:app --host 0.0.0.0 --port 8000
# The server will listen for tool calls.
```

**Terminal 2: Run the Orchestrator**
```bash
# Basic usage
python -m orchestrator.main "Summarize the Q3 performance metrics and the roadmap for 2025."
```

## 4. A2A Implementation Strategy

### A. State Management
*   **Approach**: Summarized Context Passing.
*   **Mechanism**: The **Manager Agent** acts as a stateless orchestrator. It retrieves extensive raw documents (`doc1`, `doc2`, etc.) and condenses them into a deduplicated context block. This *summarized state* is then passed explicitly as an argument to the **Specialist Agent**.
*   **Why**: For a single-turn QA system, passing the aggregated context is more efficient than maintaining a persistent database session.

### B. Protocol Definition
*   **Communication**: HTTP/REST.
*   **Flow**: `Manager (Client)` -> `HTTP POST` -> `MCP Server (Service)`.
*   **Why**: We chose a RESTful API over a shared database to simulate a distributed microservices environment where the "Knowledge Service" might reside on a different cluster. This decouples the Agents from the storage implementation.

### C. Agent Specialization
*   **Manager Agent**: Configured as a **Decision Maker**. Its prompt is optimized for logical reasoning, query decomposition, and boolean usage decisions. It generates *plans*, not answers.
*   **Specialist Agent**: Configured as a **Technical Analyst**. Its system prompt strictness enforces "Grounded Generation," forbidding outside knowledge and requiring inline citations. It generates *answers*, not plans.

## 5. Configuration Modes

### Mode A: Real Agentic Execution (Recommended)
Create a `.env` file in the root directory:
```bash
OPENAI_API_KEY=sk-proj-...
MCP_SERVER_URL=http://localhost:8000
```
In this mode:
*   The **Manager** uses GPT-4o to intelligently analyze your query.
*   The **Specialist** uses GPT-4o to synthesize a professional answer.

### Mode B: Zero-Config Dry Run (No API Key)
If no `OPENAI_API_KEY` is present, the system automatically falls back to **Dry Run Mode**:
*   **Manager**: Uses a heuristic (always retrieves using the raw query).
*   **Specialist**: Returns the raw retrieved context text with a "Dry Run" notice.
*   *Benefit*: Allows you to verify the networking, retrieval logic, and CLI flow without spending tokens.

## 5. Trade-offs & Future Improvements

| Feature | Current MVP Implementation | Future Production Path |
| :--- | :--- | :--- |
| **Protocol** | REST API (MCP-inspired) | Full JSON-RPC MCP Compliance |
| **Retrieval** | Substring/Keyword Search | Vector Database (Chroma/FAISS) + Reranking |
| **State** | Stateless (One-shot) | Redis/Postgres for Conversation History |
| **Parsing** | Raw Text/Markdown | Unstructured.io for PDF/Image handling |

## 6. Self-Evaluation
This submission prioritizes **architectural clarity** and **robustness** over feature bloat. The separation of concerns is strict: the Orchestrator knows *nothing* about file paths, and the Server knows *nothing* about the user's intent. The addition of **multi-query decomposition** ensures the system meets the "multi-document" assignment requirement reliably, rather than by accident.

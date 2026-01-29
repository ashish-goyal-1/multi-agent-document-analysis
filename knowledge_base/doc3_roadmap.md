# Future Feature Roadmap (2025-2026)

## Q1 2025: Hybrid Search
Our current search infrastructure relies heavily on keyword matching (BM25). While efficient, it struggles with synonym understanding and semantic nuance. In Q1 2025, we plan to implement Hybrid Search, combining the precision of keyword search with the semantic understanding of dense vector embeddings. This is expected to improve retrieval on "fuzzy" queries by 20% while maintaining high precision for exact product codes and error IDs.

## Q2 2025: Multi-Modal Support
As our documentation base grows to include more architectural diagrams and screenshots, we need to move beyond text-only indexing. The Q2 initiative focuses on "Multi-Modal Indexing," allowing the search engine to index and retrieve content from images and PDF charts. This will require upgrading our OCR engine (Tesseract to PaddleOCR) and conducting a net-new capacity planning exercise, as we estimate storage requirements will triple (3x growth).

## H2 2025: Agentic Workflows
The second half of the year will focus on high-level automation via the "Manager-Specialist" architecture.
*   **Manager Agent**: A central orchestrator capable of dismantling complex user intent into sub-tasks.
*   **Specialist Agents**: Highly specialized models fine-tuned for specific domains, such as Code Analysis, Legal Review, and Financial Modeling.
*   *Strategic Note*: This architecture aligns with the "Multi-Agent Document Analysis System" prototype currently in development, which serves as the proof-of-concept for this larger initiative.

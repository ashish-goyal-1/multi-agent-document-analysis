# Data Pipeline Architecture (Rev 2.0)

## System Overview
The newly architected ingestion pipeline represents a shift from a monolithic cron-based system to an event-driven microservices architecture. This change was necessitated by the scaling challenges observed in Q1, where sequential processing caused a backlog of 3 days. We now leverage a Kafka-based event bus to decouple the `Crawling` phase from the `Processing` phase.

## Component Breakdown
1.  **Ingest Service**: A distributed scraper written in Go. It enforces domain whitelisting and respects `robots.txt`. Scraped HTML is pushed immediately to the `raw-text` Kafka topic without parsing. This ensures high throughput at the edge.
2.  **Processor Cluster**: A set of Python workers consuming from `raw-text`. These workers handle PII redaction (using regex and NLP models), tokenization, and chunking (defaults: 500 tokens, 50 overlap). Cleaned chunks are validated against a schema before being pushed to `clean-chunks`.
3.  **Indexer Service**: The final consumer groups chunks by document ID and generates embeddings. These embeddings are then batch-inserted into the vector database.

## Fault Tolerance and Retry Policy
To handle transient network failures or malformed HTML, all consumers implement an exponential backoff strategy with jitter. The base delay is 1 second, capping at 30 seconds. Messages that fail processing more than 3 times are not discarded; instead, they are routed to a `dead-letter-queue` (DLQ). The Data Ops team has a dashboard monitoring this DLQ for manual inspection and replay.

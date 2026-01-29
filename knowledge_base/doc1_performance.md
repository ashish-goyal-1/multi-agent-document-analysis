# Q3 Model Performance Report

## Executive Summary
In Q3, our core embedding models saw a 15% increase in throughput following the migration to quantization-aware training. However, latency in the rarefied dense retrieval sector increased by 40ms on average due to unoptimized index shards. This trade-off was deemed acceptable for the current quarter but remains a high-priority tech debt item for Q4.

## Detailed Metrics Analysis
The throughput gains were primarily driven by the switch from FP32 to INT8 quantization for the transformer layers. This allowed us to pack larger batches onto the GPU, increasing the Request Per Second (RPS) ceiling from 1040 to 1200. We observed no significant degradation in semantic accuracy, with Recall@10 holding steady at 88.5%.

However, the P99 latency regression is concerning. The unoptimized index shards in the vector database caused distinct spikes during high-concurrency windows (09:00 - 11:00 UTC). We suspect that the shard rebalancing logic is aggressive, triggering locking mechanisms that stall reads.

## Incident Report: August 14th Outage
On August 14th, a critical outage occurred lasting 20 minutes. The root cause was identified as a memory leak in the C++ extension used for handle cleanup. As connections closed, the memory was not returned to the OS, leading to an OOM kill of the primary pod.

A hotfix (v2.1.4) was deployed on August 15th, which explicitly forces garbage collection on connection termination. Since this patch, memory usage has remained flat, validating the fix. We are conducting a full audit of all C++ extensions to prevent recurrence.

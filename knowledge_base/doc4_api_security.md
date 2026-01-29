# Internal API Security Standard (v1.4)

## Authentication Protocol
To ensure zero-trust security within our mesh, all service-to-service communication must be authenticated using mTLS (Mutual TLS). This provides both encryption and stronger identity verification than simple API keys. For external-facing endpoints (e.g., public SDKs), we enforce strictly OAuth2.0 via the central Identity Provider (IdP). Please note that Legacy Basic Auth is strictly deprecated; any service still using it will be blocked at the firewall level starting Q4.

## Rate Limiting Strategy
To prevent abuse and noisy neighbor issues, we have implemented a token-bucket algorithm at the ingress layer. The standard API Gateway rate limits are as follows:
- **Public Traffic**: 100 requests per minute per IP address.
- **Internal Traffic**: 10,000 requests per minute per logical Service ID.
Burst allowances are calculated at 1.5x the base rate for short durations (max 10 seconds).

## Data Encryption Standards
Compliance rules require that all data at rest must be encrypted using AES-256. This applies to all persistence layers, including SQL databases, Redis caches, and S3 buckets. Using default provider keys (AWS managed keys) is acceptable for non-PII data, but for PII, you must use Customer Managed Keys (CMKs) with a rotation policy of every 90 days.

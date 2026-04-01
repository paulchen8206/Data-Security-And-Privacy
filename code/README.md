# 🟧 data-security-and-privacy notebooks

This directory contains notebooks for the data-security-and-privacy project, organized by topic.

## 🟦 Directory Overview

| Directory | Description |
|---|---|
| **fake_pii_data** | Generate realistic fake PII test data for use with the other notebooks. |
| **privacy** | Scan tables for PII, tag columns with classification labels, and apply format-preserving encryption. |
| **abac** | Attribute-Based Access Control -- create Unity Catalog column mask policies driven by PII tags so sensitive data is automatically redacted for unauthorized users. |
| **envelope_encryption** | Envelope encryption using Azure Key Vault for encrypting and decrypting data at the field level. |
| **envelope_encryption_v2** | Updated envelope encryption implementation with support for both AWS and Azure key management. |
| **confluent_csfle** | Client-side field-level encryption demo for Confluent using envelope encryption with wrapped DEKs. |
| **ai_guardrails** | LLM safety tools including Llama Guard for content classification, Prompt Guard for injection detection, Code Shield for insecure code detection, and red-teaming utilities. |
| **security_genie** | Audit and monitoring queries against Databricks system tables, packaged for use with Genie. Includes IP ACL checks, example SQL queries, and ETL setup. |

## 🟦 Suggested Exploration Order

1. **fake_pii_data** -- Start here to generate a test dataset with realistic PII columns.
2. **privacy** -- Scan the test data for PII and apply classification tags to columns.
3. **abac** -- Create ABAC policies that automatically mask tagged columns for unauthorized users.
4. **envelope_encryption** / **envelope_encryption_v2** -- Explore field-level encryption with cloud KMS integration.
5. **confluent_csfle** -- Review client-side field encryption patterns for Kafka event payloads with wrapped DEKs.
6. **ai_guardrails** -- Set up safety guardrails for LLM-powered applications.
7. **security_genie** -- Monitor workspace activity and audit access patterns using system tables.

## 🟦 Workspace Hygiene

Keep this directory focused on notebooks and supporting source assets. Avoid committing local cache or generated runtime artifacts while working through notebooks.

- Notebook checkpoint folders (`.ipynb_checkpoints`) are local artifacts.
- Python/tooling caches (for example `__pycache__/`) should remain untracked.

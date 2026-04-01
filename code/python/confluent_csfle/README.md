# 🟧 data-security-and-privacy - Confluent CSFLE demo

Client-side field-level encryption (CSFLE) demo for Confluent producers/consumers using envelope encryption.

## 🟦 What this sub-project demonstrates

- Registering a message schema by subject and version using an in-memory schema registry component.
- Generating a random Data Encryption Key (DEK) per record or per batch.
- Encrypting selected JSON fields with AES-GCM on the client.
- Wrapping the DEK with a Key Encryption Key (KEK) (envelope encryption pattern).
- Storing wrapped DEKs in a DEK registry and passing only a `dek_id` reference in the message envelope.
- Producing encrypted payloads while preserving non-sensitive fields for routing/filtering.
- Decrypting encrypted fields on the consumer side with KEK access.

## 🟦 Files

- `__init__.py`: Re-exports the schema registry and DEK registry demo components.
- `confluent_csfle_consumer.py`: Reads a produced demo bundle, restores registry state, and decrypts the protected fields.
- `confluent_csfle_producer.py`: Produces an encrypted demo envelope plus schema and DEK registry records.
- `csfle_demo_runtime.py`: Shared runtime used by the producer, consumer, and single-process demo.
- `dek_registry.py`: In-memory DEK registry that stores wrapped DEKs separately from event payloads.
- `demo_confluent_csfle.py`: End-to-end local demo with envelope encryption primitives and optional Confluent integration hooks.
- `schema_registry.py`: In-memory schema registry with subject, schema id, version, and basic payload validation.

## 🟦 Run local demo

```bash
uv sync
cd code/python/confluent_csfle
python demo_confluent_csfle.py
```

## 🟦 Run producer and consumer locally

```bash
uv sync
cd code/python/confluent_csfle
python confluent_csfle_producer.py --output-path /tmp/confluent_csfle_demo/envelope_bundle.json
python confluent_csfle_consumer.py --input-path /tmp/confluent_csfle_demo/envelope_bundle.json
```

## 🟦 Bundle jobs

The Databricks bundle now includes a `confluent-csfle-demo-${bundle.target}` job with two sequential Python tasks:

- `confluent_csfle_producer`
- `confluent_csfle_consumer`

Both tasks use the same job cluster and share a demo bundle file under `/tmp/confluent_csfle_demo/envelope_bundle.json`.

## 🟦 Integrate with Confluent

1. Install the project dependencies with `uv sync`, then install `confluent-kafka` separately if you want to wire this into a real broker client.
2. Replace the in-memory producer/consumer placeholders in `demo_confluent_csfle.py` with `confluent_kafka` producer and consumer calls.
3. Replace the in-memory schema registry and DEK registry with Confluent Schema Registry and a production DEK registry service.
4. Store KEK material in cloud KMS/HSM and pass only schema and DEK references in message envelopes.
5. Restrict KEK unwrap access to approved consumer identities.

## 🟦 Message envelope shape

```json
{
  "event_id": "evt-1001",
  "event_type": "customer_created",
  "schema_subject": "customer-events-value",
  "schema_id": 1,
  "schema_version": 1,
  "encrypted_fields": {
    "email": {
      "alg": "AES-GCM",
      "ciphertext_b64": "...",
      "iv_b64": "...",
      "tag_b64": "..."
    }
  },
  "dek_id": "customer-events-value-v1-dek-0001",
  "kek_id": "demo-kek-v1"
}
```

## 🟦 Notes

- This demo uses a local KEK byte string for clarity; production should use a managed KMS key and audited unwrap operations.
- The schema registry validates payload structure before encryption and after decryption.
- The DEK registry keeps wrapped DEKs outside the event payload, which more closely matches production CSFLE deployments.
- Reuse of IVs with the same DEK in AES-GCM is unsafe; the demo generates a fresh IV for each encrypted field.

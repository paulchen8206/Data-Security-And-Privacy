import base64
import hashlib
import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

try:
    from .dek_registry import DekRegistryRecord, InMemoryDekRegistry
    from .schema_registry import InMemorySchemaRegistry, SchemaRegistration
except ImportError:
    from dek_registry import DekRegistryRecord, InMemoryDekRegistry
    from schema_registry import InMemorySchemaRegistry, SchemaRegistration


DEMO_KEK = hashlib.sha256(b"data-security-and-privacy-demo-kek").digest()
DEMO_KEK_ID = "demo-kek-v1"
DEMO_SUBJECT = "customer-events-value"
DEMO_SCHEMA = {
    "type": "object",
    "required": ["event_id", "event_type", "name", "email", "ssn", "region"],
    "additionalProperties": False,
    "properties": {
        "event_id": {"type": "string"},
        "event_type": {"type": "string"},
        "name": {"type": "string"},
        "email": {"type": "string"},
        "ssn": {"type": "string"},
        "region": {"type": "string"},
    },
}
DEMO_SOURCE_EVENT = {
    "event_id": "evt-1001",
    "event_type": "customer_created",
    "name": "Alicia Rivers",
    "email": "alicia@example.com",
    "ssn": "123-45-6789",
    "region": "us-west-2",
}
DEMO_SENSITIVE_FIELDS = ["email", "ssn"]


@dataclass
class EncryptedField:
    alg: str
    ciphertext_b64: str
    iv_b64: str
    tag_b64: str


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def b64d(data: str) -> bytes:
    return base64.b64decode(data.encode("ascii"))


def wrap_dek_xor(dek: bytes, kek: bytes) -> bytes:
    return bytes(d ^ kek[i % len(kek)] for i, d in enumerate(dek))


def unwrap_dek_xor(wrapped_dek: bytes, kek: bytes) -> bytes:
    return wrap_dek_xor(wrapped_dek, kek)


def encrypt_field(plain_text: str, dek: bytes) -> EncryptedField:
    iv = os.urandom(12)
    aesgcm = AESGCM(dek)
    ciphertext_and_tag = aesgcm.encrypt(iv, plain_text.encode("utf-8"), None)
    ciphertext = ciphertext_and_tag[:-16]
    tag = ciphertext_and_tag[-16:]
    return EncryptedField(
        alg="AES-GCM",
        ciphertext_b64=b64(ciphertext),
        iv_b64=b64(iv),
        tag_b64=b64(tag),
    )


def decrypt_field(field: EncryptedField, dek: bytes) -> str:
    iv = b64d(field.iv_b64)
    ciphertext = b64d(field.ciphertext_b64)
    tag = b64d(field.tag_b64)
    aesgcm = AESGCM(dek)
    plain = aesgcm.decrypt(iv, ciphertext + tag, None)
    return plain.decode("utf-8")


def encrypt_record(
    record: dict[str, Any],
    sensitive_fields: list[str],
    kek: bytes,
    subject: str,
    schema_registry: InMemorySchemaRegistry,
    dek_registry: InMemoryDekRegistry,
    schema: dict[str, Any],
) -> tuple[dict[str, Any], SchemaRegistration, DekRegistryRecord]:
    registration = schema_registry.register(subject, schema)
    schema_registry.validate(registration.schema, record)

    dek = os.urandom(32)
    wrapped_dek = wrap_dek_xor(dek, kek)
    dek_record = dek_registry.register(
        subject=subject,
        schema_version=registration.version,
        kek_id=DEMO_KEK_ID,
        algorithm="AES256_GCM",
        wrapped_dek=wrapped_dek,
    )

    encrypted_fields: dict[str, dict[str, str]] = {}
    clear_record = dict(record)

    for field_name in sensitive_fields:
        if field_name in clear_record and clear_record[field_name] is not None:
            enc = encrypt_field(str(clear_record.pop(field_name)), dek)
            encrypted_fields[field_name] = asdict(enc)

    envelope = {
        **clear_record,
        "schema_subject": subject,
        "schema_id": registration.schema_id,
        "schema_version": registration.version,
        "encrypted_fields": encrypted_fields,
        "dek_id": dek_record.dek_id,
        "kek_id": dek_record.kek_id,
    }
    return envelope, registration, dek_record


def decrypt_record(
    envelope: dict[str, Any],
    kek: bytes,
    schema_registry: InMemorySchemaRegistry,
    dek_registry: InMemoryDekRegistry,
) -> dict[str, Any]:
    schema_registration = schema_registry.get_by_id(envelope["schema_id"])
    dek_record = dek_registry.get(envelope["dek_id"])
    wrapped_dek = b64d(dek_record.wrapped_dek_b64)
    dek = unwrap_dek_xor(wrapped_dek, kek)

    result = {
        key: value
        for key, value in envelope.items()
        if key not in {"encrypted_fields", "schema_subject", "schema_id", "schema_version", "dek_id", "kek_id"}
    }

    for field_name, payload in envelope.get("encrypted_fields", {}).items():
        result[field_name] = decrypt_field(EncryptedField(**payload), dek)

    schema_registry.validate(schema_registration.schema, result)
    return result


def build_demo_bundle() -> dict[str, Any]:
    schema_registry = InMemorySchemaRegistry()
    dek_registry = InMemoryDekRegistry()
    envelope, registration, dek_record = encrypt_record(
        DEMO_SOURCE_EVENT,
        sensitive_fields=DEMO_SENSITIVE_FIELDS,
        kek=DEMO_KEK,
        subject=DEMO_SUBJECT,
        schema_registry=schema_registry,
        dek_registry=dek_registry,
        schema=DEMO_SCHEMA,
    )
    return {
        "source_event": DEMO_SOURCE_EVENT,
        "schema_registration": asdict(registration),
        "dek_record": asdict(dek_record),
        "envelope": envelope,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def bootstrap_registries(bundle: dict[str, Any]) -> tuple[InMemorySchemaRegistry, InMemoryDekRegistry]:
    schema_registry = InMemorySchemaRegistry()
    dek_registry = InMemoryDekRegistry()

    registration_payload = bundle["schema_registration"]
    registration = SchemaRegistration(**registration_payload)
    schema_registry._subjects.setdefault(registration.subject, []).append(registration)
    schema_registry._schema_ids[registration.schema_id] = registration
    schema_registry._next_schema_id = max(schema_registry._next_schema_id, registration.schema_id + 1)

    dek_payload = bundle["dek_record"]
    dek_record = DekRegistryRecord(**dek_payload)
    dek_registry._records[dek_record.dek_id] = dek_record

    return schema_registry, dek_registry


def write_bundle(bundle: dict[str, Any], output_path: str) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(bundle, indent=2), encoding="utf-8")
    return path


def read_bundle(input_path: str) -> dict[str, Any]:
    return json.loads(Path(input_path).read_text(encoding="utf-8"))

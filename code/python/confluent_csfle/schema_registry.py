import hashlib
import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SchemaRegistration:
    subject: str
    schema_id: int
    version: int
    schema: dict[str, Any]
    fingerprint: str


class InMemorySchemaRegistry:
    """Minimal schema registry for local CSFLE demos.

    This models the subject/version/schema-id workflow without requiring a live
    Confluent Schema Registry.
    """

    def __init__(self) -> None:
        self._subjects: dict[str, list[SchemaRegistration]] = {}
        self._schema_ids: dict[int, SchemaRegistration] = {}
        self._next_schema_id = 1

    def register(self, subject: str, schema: dict[str, Any]) -> SchemaRegistration:
        canonical_schema = self._canonicalize(schema)
        fingerprint = hashlib.sha256(canonical_schema.encode("utf-8")).hexdigest()

        for registration in self._subjects.get(subject, []):
            if registration.fingerprint == fingerprint:
                return registration

        registration = SchemaRegistration(
            subject=subject,
            schema_id=self._next_schema_id,
            version=len(self._subjects.get(subject, [])) + 1,
            schema=schema,
            fingerprint=fingerprint,
        )
        self._next_schema_id += 1
        self._subjects.setdefault(subject, []).append(registration)
        self._schema_ids[registration.schema_id] = registration
        return registration

    def get_latest(self, subject: str) -> SchemaRegistration:
        registrations = self._subjects.get(subject, [])
        if not registrations:
            raise KeyError(f"No schema registered for subject {subject}")
        return registrations[-1]

    def get_by_id(self, schema_id: int) -> SchemaRegistration:
        if schema_id not in self._schema_ids:
            raise KeyError(f"Unknown schema id {schema_id}")
        return self._schema_ids[schema_id]

    def validate(self, schema: dict[str, Any], payload: dict[str, Any]) -> None:
        required = schema.get("required", [])
        missing = [field_name for field_name in required if field_name not in payload]
        if missing:
            raise ValueError(f"Payload missing required fields: {missing}")

        properties = schema.get("properties", {})
        additional_allowed = schema.get("additionalProperties", True)
        if not additional_allowed:
            unknown = [field_name for field_name in payload if field_name not in properties]
            if unknown:
                raise ValueError(f"Payload contains unknown fields: {unknown}")

    @staticmethod
    def _canonicalize(schema: dict[str, Any]) -> str:
        return json.dumps(schema, sort_keys=True, separators=(",", ":"))

import base64
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class DekRegistryRecord:
    dek_id: str
    subject: str
    schema_version: int
    kek_id: str
    algorithm: str
    wrapped_dek_b64: str
    created_at: str


class InMemoryDekRegistry:
    """Minimal DEK registry for local CSFLE demos.

    This stores wrapped DEKs separately from the event payload so the envelope
    carries only a `dek_id` reference.
    """

    def __init__(self) -> None:
        self._records: dict[str, DekRegistryRecord] = {}
        self._subject_counters: dict[str, int] = {}

    def register(self, subject: str, schema_version: int, kek_id: str, algorithm: str, wrapped_dek: bytes) -> DekRegistryRecord:
        next_index = self._subject_counters.get(subject, 0) + 1
        self._subject_counters[subject] = next_index
        dek_id = f"{subject}-v{schema_version}-dek-{next_index:04d}"

        record = DekRegistryRecord(
            dek_id=dek_id,
            subject=subject,
            schema_version=schema_version,
            kek_id=kek_id,
            algorithm=algorithm,
            wrapped_dek_b64=base64.b64encode(wrapped_dek).decode("ascii"),
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self._records[dek_id] = record
        return record

    def get(self, dek_id: str) -> DekRegistryRecord:
        if dek_id not in self._records:
            raise KeyError(f"Unknown DEK id {dek_id}")
        return self._records[dek_id]

import json
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from csfle_demo_runtime import DEMO_KEK, bootstrap_registries, build_demo_bundle, decrypt_record


def main() -> None:
    bundle = build_demo_bundle()
    schema_registry, dek_registry = bootstrap_registries(bundle)
    decrypted = decrypt_record(
        bundle["envelope"],
        kek=DEMO_KEK,
        schema_registry=schema_registry,
        dek_registry=dek_registry,
    )

    print("Original:")
    print(json.dumps(bundle["source_event"], indent=2))
    print("\nSchema registration:")
    print(json.dumps(bundle["schema_registration"], indent=2))
    print("\nDEK registry record:")
    print(json.dumps(bundle["dek_record"], indent=2))
    print("\nEncrypted envelope:")
    print(json.dumps(bundle["envelope"], indent=2))
    print("\nDecrypted:")
    print(json.dumps(decrypted, indent=2))


if __name__ == "__main__":
    main()

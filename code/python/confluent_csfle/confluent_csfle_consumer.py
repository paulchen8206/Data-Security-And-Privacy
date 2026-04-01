import argparse
import json
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from csfle_demo_runtime import DEMO_KEK, bootstrap_registries, decrypt_record, read_bundle


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Consume a CSFLE demo envelope and decrypt protected fields.")
    parser.add_argument(
        "--input-path",
        default="/tmp/confluent_csfle_demo/envelope_bundle.json",
        help="File path from which the consumer reads the demo bundle.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    bundle = read_bundle(args.input_path)
    schema_registry, dek_registry = bootstrap_registries(bundle)
    decrypted = decrypt_record(
        bundle["envelope"],
        kek=DEMO_KEK,
        schema_registry=schema_registry,
        dek_registry=dek_registry,
    )

    print("Consumer loaded bundle:")
    print(args.input_path)
    print("\nEncrypted envelope:")
    print(json.dumps(bundle["envelope"], indent=2))
    print("\nDecrypted payload:")
    print(json.dumps(decrypted, indent=2))


if __name__ == "__main__":
    main()

import argparse
import json
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from csfle_demo_runtime import build_demo_bundle, write_bundle


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Produce a CSFLE demo envelope and registry state bundle.")
    parser.add_argument(
        "--output-path",
        default="/tmp/confluent_csfle_demo/envelope_bundle.json",
        help="File path where the producer writes the demo bundle.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    bundle = build_demo_bundle()
    output_path = write_bundle(bundle, args.output_path)

    print("Producer wrote demo bundle:")
    print(output_path)
    print("\nSchema registration:")
    print(json.dumps(bundle["schema_registration"], indent=2))
    print("\nDEK registry record:")
    print(json.dumps(bundle["dek_record"], indent=2))
    print("\nEncrypted envelope:")
    print(json.dumps(bundle["envelope"], indent=2))


if __name__ == "__main__":
    main()

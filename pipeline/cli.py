import argparse
import logging
from pathlib import Path
from pipeline.etl import extract_csv, transform, load_csv, write_rejects

def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and publish a product CSV snapshot")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    source = extract_csv(args.input)
    accepted, rejected = transform(source)
    load_csv(accepted, args.output)
    write_rejects(rejected, args.output.with_name(f"{args.output.stem}.rejects.csv"))
    logging.info("processed=%d accepted=%d rejected=%d", len(source), len(accepted), len(rejected))
    if rejected:
        raise SystemExit(2)

if __name__ == "__main__":
    main()

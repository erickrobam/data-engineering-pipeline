from __future__ import annotations
import csv
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

REQUIRED = ("product_id", "sku", "name", "price")

@dataclass(frozen=True)
class Reject:
    row_number: int
    reason: str
    row: dict[str, str]

def extract_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))

def transform(rows: Iterable[dict[str, str]]) -> tuple[list[dict[str, str]], list[Reject]]:
    accepted: list[dict[str, str]] = []
    rejected: list[Reject] = []
    seen: set[str] = set()
    for number, source in enumerate(rows, start=2):
        row = {key: (value or "").strip() for key, value in source.items()}
        missing = [key for key in REQUIRED if not row.get(key)]
        if missing:
            rejected.append(Reject(number, f"missing fields: {', '.join(missing)}", row))
            continue
        if row["product_id"] in seen:
            rejected.append(Reject(number, "duplicate product_id", row))
            continue
        try:
            price = float(row["price"])
            if price < 0:
                raise ValueError
        except ValueError:
            rejected.append(Reject(number, "price must be a non-negative number", row))
            continue
        seen.add(row["product_id"])
        accepted.append({**row, "sku": row["sku"].upper(), "price": f"{price:.2f}"})
    return accepted, rejected

def load_csv(rows: list[dict[str, str]], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    fields = list(REQUIRED)
    fd, temporary = tempfile.mkstemp(prefix=f".{destination.name}.", dir=destination.parent, text=True)
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temporary, destination)
    except Exception:
        Path(temporary).unlink(missing_ok=True)
        raise

def write_rejects(rejects: list[Reject], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["row_number", "reason", *REQUIRED])
        writer.writeheader()
        for reject in rejects:
            writer.writerow({"row_number": reject.row_number, "reason": reject.reason, **reject.row})

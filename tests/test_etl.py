from pathlib import Path
from pipeline.etl import transform, load_csv

def test_transform_normalizes_and_rejects_bad_rows() -> None:
    rows = [
        {"product_id":"1","sku":"kb-1","name":"Keyboard","price":"12"},
        {"product_id":"1","sku":"kb-2","name":"Duplicate","price":"9"},
        {"product_id":"3","sku":"x","name":"Bad price","price":"free"},
    ]
    accepted, rejected = transform(rows)
    assert accepted[0]["sku"] == "KB-1"
    assert accepted[0]["price"] == "12.00"
    assert len(rejected) == 2

def test_load_publishes_csv(tmp_path: Path) -> None:
    destination = tmp_path / "out.csv"
    load_csv([{"product_id":"1","sku":"A","name":"Item","price":"1.00"}], destination)
    assert "product_id,sku,name,price" in destination.read_text()

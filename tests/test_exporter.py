import json
from legacy_dbf_toolkit.exporter import export_csv, export_json

def test_json_export(tmp_path):
    output = tmp_path / "records.json"
    export_json([{"ID": 1, "NAME": "Test"}], output)
    assert json.loads(output.read_text()) == [{"ID": 1, "NAME": "Test"}]

def test_csv_export(tmp_path):
    output = tmp_path / "records.csv"
    export_csv([{"ID": 1, "NAME": "Test"}], output)
    assert "ID,NAME" in output.read_text()


def test_csv_preserves_memo_text_and_unicode(tmp_path):
    import csv

    output = tmp_path / "nested" / "records.csv"
    records = [{"NAME": "Café", "MEMO": 'First, "quoted" line\nSecond line', "OPTIONAL": None}]
    export_csv(records, output)
    with output.open(encoding="utf-8", newline="") as handle:
        assert list(csv.DictReader(handle)) == [{**records[0], "OPTIONAL": ""}]


def test_json_preserves_dates_decimal_and_null(tmp_path):
    from datetime import date
    from decimal import Decimal

    output = tmp_path / "nested" / "records.json"
    export_json([{"NAME": "Café", "DATE": date(2024, 2, 29), "AMOUNT": Decimal("12.340"), "OPTIONAL": None}], output)
    assert json.loads(output.read_text(encoding="utf-8")) == [
        {"NAME": "Café", "DATE": "2024-02-29", "AMOUNT": "12.340", "OPTIONAL": None}
    ]


def test_empty_exports_replace_previous_contents(tmp_path):
    csv_output = tmp_path / "records.csv"
    json_output = tmp_path / "records.json"
    records = [{"ID": 1, "NAME": "Old record"}]
    export_csv(records, csv_output)
    export_json(records, json_output)

    export_csv([], csv_output)
    export_json([], json_output)

    # An empty source must not leave stale records in an existing export.
    assert csv_output.read_bytes() == b""
    assert json.loads(json_output.read_text(encoding="utf-8")) == []


def test_csv_preserves_formula_like_source_text(tmp_path):
    import csv

    output = tmp_path / "records.csv"
    records = [{"TEXT": value} for value in ("=1+1", "+123", "-ABC", "@NAME")]
    export_csv(records, output)
    with output.open(encoding="utf-8", newline="") as handle:
        assert list(csv.DictReader(handle)) == records

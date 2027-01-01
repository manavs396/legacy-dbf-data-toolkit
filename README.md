# Legacy DBF Data Toolkit

A small Python proof-of-concept for inspecting, validating, exporting, and incrementally modernizing legacy DBF data.

The goal is to demonstrate a practical modernization path for systems that still depend on Visual FoxPro / DBF storage without changing an existing production application.

## Features

- Read DBF tables
- Inspect schema and field metadata
- Compare two DBF schemas for added, removed, or changed fields
- Validate required fields and simple business rules
- Export records to CSV or JSON
- Migrate DBF records into SQLite for modernization experiments
- Produce validation summaries
- Structured logging
- Configuration-driven validation rules
- Unit tests for core validation and migration logic

## Why this project

Legacy FoxPro applications often contain valuable business logic but can be difficult to integrate with modern services. This toolkit shows how DBF data can be inspected and validated independently, then moved into a relational database as a low-risk modernization step.

The SQLite migration helper is intentionally lightweight. It demonstrates how legacy DBF data can be copied into a modern relational format without requiring a full rewrite of the source application.

## Quick start

From the repository root, use Python 3.10 or newer. Install the toolkit in editable mode so the CLI can import the package from the `src` layout.

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell (instead of source): .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
python -m legacy_dbf_toolkit.cli --help
python -m pytest
```

Inspect a DBF schema:

```bash
python -m legacy_dbf_toolkit.cli inspect path/to/customers.dbf
```

**Source-data caveat:** The DBF reader uses replacement decoding for invalid character sequences (`char_decode_errors="replace"`). As a result, malformed text may be represented by the Unicode replacement character (`�`) rather than causing an error. Before treating an export or SQLite migration as authoritative, verify the source code page and compare representative non-ASCII text and memo values against the original application. Keep an untouched copy of the DBF files and any companion memo files. A successful export or validation run does not establish that all source text was decoded losslessly.

**Dataset size:** The record reader loads the entire DBF table into memory and converts its records to a list of dictionaries. Validation and export therefore are not streaming operations. Start with a representative test copy before processing large tables or memo-heavy datasets, and monitor memory usage. Schema inspection uses `load=False` and does not materialize the record list.

Compare two DBF schemas before a migration:

```bash
python -m legacy_dbf_toolkit.cli schema-diff path/to/old.dbf path/to/new.dbf

# Save the JSON report as a CI/migration artifact:
python -m legacy_dbf_toolkit.cli schema-diff path/to/old.dbf path/to/new.dbf \
  --output output/schema-diff.json

# For CI checks, return exit code 1 when differences are found:
python -m legacy_dbf_toolkit.cli schema-diff path/to/old.dbf path/to/new.dbf \
  --output output/schema-diff.json \
  --fail-on-change
```

The JSON report contains `added`, `removed`, and `changed` fields, including before/after metadata for changes in type, length, or decimal precision. Field names are compared case-insensitively; column order and case-only name differences are ignored. By default, the report is printed to stdout. When `--output` is supplied, the same JSON is also written to the requested file, making it easy to retain schema comparisons as CI artifacts or migration-review evidence. `--fail-on-change` continues to return exit code 1 when differences are found. This checks field metadata only, not records, indexes, relationships, or FoxPro business logic. If either schema contains duplicate field names after case-insensitive normalization (for example, `Name` and `NAME`), schema comparison raises a `ValueError` rather than silently discarding one definition. Resolve the ambiguous schema before comparing.

Validate records:

```bash
python -m legacy_dbf_toolkit.cli validate path/to/customers.dbf --config config/example_rules.json
```

For an optional machine-readable summary on stderr (while preserving the existing JSON issue list on stdout), add `--summary` to `validate`. It reports `record_count`, `issue_count`, and `issues_by_field`; the validation exit status remains 1 when issues exist. For example:

```bash
python -m legacy_dbf_toolkit.cli validate path/to/customers.dbf \
  --config config/example_rules.json --summary
```

**Validation row numbers:** Issue `row_number` values are one-based positions in the extracted record list, not physical DBF record offsets. The reader iterates ordinary (non-deleted) records, so deleted records can cause these positions to differ from physical record numbers in the source file. Use a stable business key when reconciling individual records with the legacy application. An empty extracted dataset produces no record-level validation issues; this does not prove that the source schema contains all configured fields.

Validation field names are matched case-insensitively (as in FoxPro/DBF), so a `NAME` rule also matches a `Name` column. Issue reports retain the configured field spelling. If a transformed record contains ambiguous keys such as `Name` and `NAME` together, validation raises a `ValueError` instead of silently selecting one value; ordinary DBF schemas should not contain such duplicates.

Export to CSV:

```bash
python -m legacy_dbf_toolkit.cli export path/to/customers.dbf --format csv --output output/customers.csv
```

**CSV spreadsheet safety:** CSV export preserves source values, including text beginning with `=`, `+`, `-`, or `@`. Spreadsheet applications may interpret such text as formulas when opening a CSV. Treat exports from untrusted sources as data: import text columns explicitly as text, or inspect the JSON export instead. Keep the original export unchanged for migration reconciliation; any spreadsheet-specific sanitization should be performed on a separate copy.

Migrate a DBF table to SQLite:

```bash
python -m legacy_dbf_toolkit.cli migrate-sqlite path/to/customers.dbf --database output/legacy.db --table customers
```

SQLite migration stores DBF logical values (`True`/`False`) as SQLite integers (`1`/`0`), and preserves missing logical values as `NULL`. Other non-null values retain the toolkit's existing conversion behavior.

**Migration reruns:** Migration is append-only for an existing compatible destination table: it inserts all source records again, without deduplication or upsert. Use a fresh destination database or table for each trial unless appending is intentional. An empty source returns zero without creating a destination table. Before accepting a migration, compare source and destination record counts (accounting for any pre-existing rows).

SQLite migration normalizes DBF column names to SQL-safe identifiers. If two source columns normalize to the same name (including case-insensitive collisions, such as `Customer Name` and `Customer-Name`), migration stops with a clear error before writing the database; rename the conflicting source columns in a controlled preprocessing step before retrying.

## Modernization direction

A practical staged path could be:

1. Inspect and validate legacy DBF data.
2. Export or migrate selected tables into a relational store.
3. Compare migrated records against the legacy source.
4. Expose approved data through a small service/API.
5. Move business rules incrementally rather than rewriting the full system at once.

See `docs/modernization-notes.md` for more detail.

## Privacy

This repository is a standalone proof-of-concept and does not contain proprietary source code, production data, credentials, or employer-confidential information.

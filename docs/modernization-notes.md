# Modernization Notes

Potential next steps:

1. Wrap validation and export operations behind a small REST API.
2. Introduce scheduled extraction from approved DBF sources.
3. Store normalized output in a relational database.
4. Add reconciliation checks between legacy DBF data and migrated records.
5. Add metrics for validation failures and export durations.
6. Migrate business rules incrementally instead of rewriting the full application at once.

The principle is to make small, reversible changes around the legacy system.

## Reconciliation checklist

For each trial migration, record the source snapshot identifier, table name, extraction date, and expected active-record count. Use a consistent snapshot of the DBF and its companion memo files rather than copying files independently while the legacy application is writing to them.

- Compare the destination row-count increase with the number of extracted records, not just the total destination count.
- Check representative identifiers, null values, dates, decimal amounts, and memo text against the source.
- Where a business key is expected to be unique, check for duplicate keys on both sides.
- Record discrepancies and resolve them before treating the migrated data as authoritative.

These are manual acceptance checks, not automated guarantees provided by the toolkit. Matching row counts alone do not establish that values or business rules were preserved.

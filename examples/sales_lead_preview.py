"""Validate the CSV preview rules using local files and emit counts without contact data."""

import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path


def read_rows(path, *, require_contact=False):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        headers = [header.strip().lower() for header in next(reader, [])]
        if not headers or any(not header for header in headers) or len(headers) != len(set(headers)):
            raise ValueError("CSV must have unique, non-empty headers")
        if not {"source", "account_id", "lead_id"}.issubset(headers):
            raise ValueError("Map source, account_id and lead_id before previewing")
        if require_contact and not {"email", "phone"}.intersection(headers):
            raise ValueError("Map at least one contact column: email or phone")
        for row_number, fields in enumerate(reader, start=1):
            if len(fields) != len(headers):
                raise ValueError(f"Data row {row_number} has a different number of cells from the header")
            yield row_number, dict(zip(headers, (field.strip() for field in fields)))


def business_key(row):
    return row["source"].lower(), row["account_id"], row["lead_id"]


def flow_input(path):
    rows = []
    for number, row in read_rows(path, require_contact=True):
        if number > 50:
            raise ValueError("A Flow batch accepts at most 50 data rows. Split the file before preparing input")
        rows.append({"row": number, "source": row["source"], "accountId": row["account_id"], "leadId": row["lead_id"],
                     "email": row.get("email", ""), "phone": row.get("phone", "")})
    if not rows:
        raise ValueError("A Flow batch must contain at least one data row")
    canonical = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {"batchId": sha256(canonical).hexdigest(), "rows": rows}


def preview(path, existing_path=None):
    existing = set()
    if existing_path is not None:
        for row_number, row in read_rows(existing_path):
            key = business_key(row)
            if not all(key) or key in existing:
                raise ValueError(f"Existing ledger row {row_number} has an invalid or duplicate key")
            existing.add(key)

    groups = {status: [] for status in ("candidate", "duplicateInFile", "invalid")}
    if existing_path is not None:
        groups["duplicateInLedger"] = []
    seen = set()
    for row_number, row in read_rows(path, require_contact=True):
        key = business_key(row)
        issues = []
        if not all(key):
            issues.append("missing_source_account_or_lead_id")
        if not (row.get("email") or row.get("phone")):
            issues.append("missing_contact")
        if issues:
            groups["invalid"].append({"row": row_number, "issues": issues})
            continue

        if key in seen:
            groups["duplicateInFile"].append(row_number)
            continue
        seen.add(key)
        group = "duplicateInLedger" if key in existing else "candidate"
        groups[group].append(row_number)

    return {
        "ledgerChecked": existing_path is not None,
        "count": {group: len(rows) for group, rows in groups.items()},
        "rows": groups,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--existing", type=Path, help="Optional local ledger snapshot for preview fixtures")
    output.add_argument("--flow-input", type=Path, help="Write one private preview Flow input to a new file")
    args = parser.parse_args()
    try:
        if args.flow_input is not None:
            data = flow_input(args.csv)
            with open(args.flow_input, "x", encoding="utf-8", opener=lambda path, flags: os.open(path, flags, 0o600)) as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            return
        result = preview(args.csv, args.existing)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        parser.exit(2, f"Preview failed: {error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

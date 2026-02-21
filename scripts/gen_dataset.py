"""
JSON data egnerator
- Generate a jsonl file
- Each row is QueryCase's JSON format
- No need for human input for 50 rows, and still can run the evaluation pipeline
"""

from __future__ import annotations

import json
import random
import typer

app = typer.Typer()


TD = "teradata"
SS = "sqlserver"

CATEGORIES = [
    "limit_top",
    "date_time",
    "window",
    "qualify",
    "null_handling",
    "string",
    "cast",
    "joins",
]


def make_case(i: int) -> dict:
    dialect = TD if i % 2 == 0 else SS
    cat = random.choice(CATEGORIES)

    if dialect == TD and cat == "limit_top":
        n = random.choice([5, 10, 20])
        legacy = f"SELECT TOP {n} * FROM users;"
        expected = f"SELECT * FROM users LIMIT {n};"
    elif dialect == SS and cat == "null_handling":
        legacy = "SELECT ISNULL(a, 0) FROM t;"
        expected = "SELECT COALESCE(a, 0) FROM t;"
    elif cat == "date_time" and dialect == SS:
        legacy = "SELECT GETDATE();"
        expected = "SELECT CURRENT_TIMESTAMP();"
    elif cat == "qualify" and dialect == TD:
        legacy = "SELECT user_id, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY ts DESC) rn FROM events QUALIFY rn = 1;"
        # snowflake supports QUALIFY too; keep same
        expected = "SELECT user_id, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY ts DESC) rn FROM events QUALIFY rn = 1;"
    elif cat == "cast":
        legacy = "SELECT CAST(order_id AS VARCHAR(20)) FROM orders;"
        expected = None
    elif cat == "string":
        legacy = "SELECT 'a' || 'b' AS s;"
        expected = None
    elif cat == "joins":
        legacy = "SELECT a.id, b.val FROM a JOIN b ON a.id = b.id;"
        expected = None
    else:
        legacy = "SELECT CURRENT_DATE;"
        expected = "SELECT CURRENT_DATE;"  # safe

    return {
        "id": f"{dialect[:2]}_{i:03d}",
        "source_dialect": "teradata" if dialect == TD else "sqlserver",
        "target_dialect": "snowflake",
        "category": cat,
        "legacy_sql": legacy,
        "schema_context": "",
        "expected_sql": expected,
        "tags": ["generated"],
    }


@app.command()
def main(out: str = "data/golden/cases.jsonl", n: int = 60, seed: int = 7) -> None:
    random.seed(seed)
    rows = [make_case(i) for i in range(1, n + 1)]
    with open(out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} cases to {out}")


if __name__ == "__main__":
    app()
"""
Provide minimum SQL tool
- parse_sql(dialect, sql): parseable?
- normalize_sql(sql): weaken normalize for exact match
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import sqlglot
from sqlglot import Dialect


@dataclass(frozen=True)
class ParseOutcome:
    ok: bool
    error: str | None = None


def parse_sql(dialect: str, sql: str) -> ParseOutcome:
    try:
        # sqlglot uses "snowflake", "tsql" (SQL Server), "teradata"
        sqlglot.parse_one(sql, read=dialect)
        return ParseOutcome(ok=True)
    except Exception as e:  # noqa: BLE001
        return ParseOutcome(ok=False, error=str(e))


def normalize_sql(sql: str) -> str:
    # Lightweight normalization for Week1 matching (do NOT over-normalize)
    s = sql.strip()
    s = re.sub(r"\s+", " ", s)
    return s.lower()
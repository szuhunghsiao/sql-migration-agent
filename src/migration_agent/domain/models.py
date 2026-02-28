"""
Define the core schema
- QueryCase: testing samples
- MigrationResult: throughput (SQL + rule hits + assumptions)
- ValidationResult: validator result
- StepTrace: observable for each step
- CaseRunRecord: eval runner input per_case.jsonl structor
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from pydantic import BaseModel, Field


class QueryCase(BaseModel):
    id: str
    source_dialect: Literal["teradata", "sqlserver"]
    target_dialect: Literal["snowflake"] = "snowflake"
    category: str
    legacy_sql: str
    schema_context: str = ""
    expected_sql: str | None = None
    tags: list[str] = Field(default_factory=list)


class ValidationResult(BaseModel):
    syntax_pass: bool
    error: str | None = None


class MigrationResult(BaseModel):
    snowflake_sql: str
    engine: Literal["deterministic", "deterministic+llm_repair"] = "deterministic"
    rule_hits: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)


@dataclass(frozen=True)
class StepTrace:
    step: str
    data: dict[str, Any]


class CaseRunRecord(BaseModel):
    case: QueryCase
    result: MigrationResult
    validation: ValidationResult
    metrics: dict[str, float]
    trace: list[dict[str, Any]] = Field(default_factory=list)
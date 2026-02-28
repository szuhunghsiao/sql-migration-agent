"""
Deterministic translation pipeline's orchestrator
(not agent orchestrator, but core translation)
Two part
1. sqlglot transpile: baseline (cheap and stable)
2. rules: then do deterministic patches (your control, explanable)
"""
from __future__ import annotations

from dataclasses import dataclass

import sqlglot

from migration_agent.application.core.rules.base import RuleContext, RewriteRule
from migration_agent.domain.models import MigrationResult


@dataclass(frozen=True)
class TranslatorConfig:
    use_sqlglot_transpile: bool = True


class DeterministicTranslator:
    def __init__(self, rules: list[RewriteRule], cfg: TranslatorConfig | None = None) -> None:
        self.rules = rules
        self.cfg = cfg or TranslatorConfig()

    def translate(self, legacy_sql: str, source_dialect: str) -> MigrationResult:
        ctx = RuleContext(source_dialect=source_dialect, target_dialect="snowflake")
        sql = legacy_sql.strip()
        hits: list[str] = []

        # Step 1: sqlglot transpile as baseline (cheap, deterministic)
        if self.cfg.use_sqlglot_transpile:
            try:
                read = "teradata" if source_dialect == "teradata" else "tsql"
                out = sqlglot.transpile(sql, read=read, write="snowflake")
                if out and isinstance(out, list):
                    sql = out[0]
            except Exception:
                # If transpile fails, we continue with raw sql and let rules/validator handle it
                pass

        # Step 2: Apply rules (deterministic patches)
        for rule in self.rules:
            rr = rule.apply(sql, ctx)
            if rr.applied:
                sql = rr.sql
                hits.append(rr.rule_name or rule.name)

        # Ensure single trailing semicolon
        sql = sql.strip()
        if not sql.endswith(";"):
            sql = sql + ";"

        return MigrationResult(
            snowflake_sql=sql,
            engine="deterministic",
            rule_hits=hits,
            assumptions=[],
        )
from __future__ import annotations

import time
from dataclasses import dataclass

from migration_agent.adapters.sql.sqlglot_tools import parse_sql
from migration_agent.domain.models import MigrationResult, StepTrace, ValidationResult
from migration_agent.application.core.translator import DeterministicTranslator


@dataclass(frozen=True)
class OrchestratorConfig:
    enable_llm_repair: bool = False  # Week1 default: off
    max_attempts: int = 1


class MigrationOrchestrator:
    def __init__(self, translator: DeterministicTranslator, cfg: OrchestratorConfig | None = None) -> None:
        self.translator = translator
        self.cfg = cfg or OrchestratorConfig()

    def migrate(self, legacy_sql: str, source_dialect: str) -> tuple[MigrationResult, ValidationResult, list[StepTrace], dict[str, float]]:
        trace: list[StepTrace] = []

        t0 = time.time()
        result = self.translator.translate(legacy_sql, source_dialect=source_dialect)
        t1 = time.time()

        trace.append(StepTrace(step="deterministic_translate", data={"rule_hits": result.rule_hits}))
        parse_out = parse_sql("snowflake", result.snowflake_sql)
        validation = ValidationResult(syntax_pass=parse_out.ok, error=parse_out.error)

        metrics = {
            "latency_ms": (t1 - t0) * 1000.0,
            "syntax_pass": 1.0 if validation.syntax_pass else 0.0,
            "rule_hits_count": float(len(result.rule_hits)),
            "llm_cost_usd": 0.0,   # reserved for Phase2
            "llm_tokens_in": 0.0,
            "llm_tokens_out": 0.0,
        }
        return result, validation, trace, metrics
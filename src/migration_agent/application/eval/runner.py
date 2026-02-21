from __future__ import annotations

import json
import time
from pathlib import Path

from migration_agent.domain.models import CaseRunRecord, QueryCase
from migration_agent.adapters.sql.sqlglot_tools import normalize_sql


def load_cases(path: str) -> list[QueryCase]:
    cases: list[QueryCase] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                cases.append(QueryCase.model_validate_json(line))
    return cases


def run_eval(dataset_path: str, orchestrator, limit: int | None, run_root: str = "runs") -> str:
    run_id = f"run_{int(time.time())}"
    out_dir = Path(run_root) / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    cases = load_cases(dataset_path)
    if limit is not None:
        cases = cases[:limit]

    per_case_path = out_dir / "per_case.jsonl"
    totals = {
        "n": 0,
        "syntax_pass": 0,
        "avg_latency_ms": 0.0,
        "accuracy_exact_norm_n": 0,
        "accuracy_exact_norm_hit": 0,
        "total_rule_hits": 0,
    }

    with open(per_case_path, "w", encoding="utf-8") as w:
        for case in cases:
            result, validation, trace, metrics = orchestrator.migrate(case.legacy_sql, case.source_dialect)

            # accuracy (only if expected_sql provided)
            exact_norm = None
            if case.expected_sql:
                totals["accuracy_exact_norm_n"] += 1
                exact_norm = 1.0 if normalize_sql(case.expected_sql) == normalize_sql(result.snowflake_sql) else 0.0
                totals["accuracy_exact_norm_hit"] += int(exact_norm)

            rec = CaseRunRecord(
                case=case,
                result=result,
                validation=validation,
                metrics={**metrics, "exact_match_norm": float(exact_norm) if exact_norm is not None else -1.0},
                trace=[t.__dict__ for t in trace],
            )
            w.write(json.dumps(rec.model_dump(), ensure_ascii=False) + "\n")

            totals["n"] += 1
            totals["syntax_pass"] += 1 if validation.syntax_pass else 0
            totals["avg_latency_ms"] += metrics["latency_ms"]
            totals["total_rule_hits"] += int(metrics["rule_hits_count"])

    if totals["n"] > 0:
        totals["avg_latency_ms"] /= totals["n"]

    summary = {
        "run_id": run_id,
        "dataset_path": dataset_path,
        "n": totals["n"],
        "syntax_pass_rate": (totals["syntax_pass"] / totals["n"]) if totals["n"] else 0.0,
        "avg_latency_ms": totals["avg_latency_ms"],
        "avg_rule_hits": (totals["total_rule_hits"] / totals["n"]) if totals["n"] else 0.0,
        "accuracy_exact_norm_coverage": totals["accuracy_exact_norm_n"],
        "accuracy_exact_norm_rate": (
            totals["accuracy_exact_norm_hit"] / totals["accuracy_exact_norm_n"]
            if totals["accuracy_exact_norm_n"]
            else 0.0
        ),
    }

    with open(out_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # quick view
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return run_id
"""
Combine composition root
- Pick what rules?
- Build translator
- Build orchestrator
- Call eval runner
"""
from __future__ import annotations

import typer

from migration_agent.application.core.rules.functions import CommonFunctionRule
from migration_agent.application.core.rules.ss_isnull import SqlServerIsNullToCoalesceRule
from migration_agent.application.core.rules.td_top_limit import TeradataTopToLimitRule
from migration_agent.application.core.translator import DeterministicTranslator
from migration_agent.application.agent.orchestrator import MigrationOrchestrator, OrchestratorConfig
from migration_agent.application.eval.runner import run_eval

app = typer.Typer()


@app.command()
def main(dataset: str = "data/golden/cases.jsonl", limit: int = 10) -> None:
    rules = [
        TeradataTopToLimitRule(),
        SqlServerIsNullToCoalesceRule(),
        CommonFunctionRule(),
    ]
    translator = DeterministicTranslator(rules=rules)
    orch = MigrationOrchestrator(translator=translator, cfg=OrchestratorConfig(enable_llm_repair=False))
    run_eval(dataset_path=dataset, orchestrator=orch, limit=limit)


if __name__ == "__main__":
    app()
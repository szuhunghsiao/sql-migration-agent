from __future__ import annotations

import re

from migration_agent.application.core.rules.base import RuleContext, RuleResult, RewriteRule


class SqlServerIsNullToCoalesceRule(RewriteRule):
    name = "ss_isnull_to_coalesce"

    def apply(self, sql: str, ctx: RuleContext) -> RuleResult:
        if ctx.source_dialect != "sqlserver":
            return RuleResult(applied=False, sql=sql)

        # Replace ISNULL(a,b) -> COALESCE(a,b)
        # (simple regex for Week1; later we'll do AST-based)
        new_sql = re.sub(r"\bisnull\s*\(", "COALESCE(", sql, flags=re.I)
        if new_sql != sql:
            return RuleResult(applied=True, sql=new_sql, rule_name=self.name)
        return RuleResult(applied=False, sql=sql)
    
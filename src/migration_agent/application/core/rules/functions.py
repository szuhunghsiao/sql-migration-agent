from __future__ import annotations

import re

from migration_agent.application.core.rules.base import RuleContext, RuleResult, RewriteRule


class CommonFunctionRule(RewriteRule):
    """
    Week1: tiny set of function rewrites that often appear.
    Later we'll move to AST transforms.
    """
    name = "common_function_rewrites"

    def apply(self, sql: str, ctx: RuleContext) -> RuleResult:
        s = sql
        # Teradata: CURRENT_DATE is fine; keep.
        # SQL Server: GETDATE() -> CURRENT_TIMESTAMP
        if ctx.source_dialect == "sqlserver":
            s2 = re.sub(r"\bgetdate\s*\(\s*\)", "CURRENT_TIMESTAMP()", s, flags=re.I)
            s = s2
        if s != sql:
            return RuleResult(applied=True, sql=s, rule_name=self.name)
        return RuleResult(applied=False, sql=sql)
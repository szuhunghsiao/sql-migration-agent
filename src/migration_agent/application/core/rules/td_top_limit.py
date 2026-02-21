from __future__ import annotations

import re

from migration_agent.application.core.rules.base import RuleContext, RuleResult, RewriteRule


class TeradataTopToLimitRule(RewriteRule):
    name = "td_top_to_limit"

    def apply(self, sql: str, ctx: RuleContext) -> RuleResult:
        if ctx.source_dialect != "teradata":
            return RuleResult(applied=False, sql=sql)

        # Very common pattern: SELECT TOP 10 ... FROM ...
        m = re.match(r"^\s*select\s+top\s+(\d+)\s+(.*)$", sql, flags=re.I | re.S)
        if not m:
            return RuleResult(applied=False, sql=sql)

        n = m.group(1)
        rest = m.group(2).strip().rstrip(";")
        new_sql = f"SELECT {rest} LIMIT {n};"
        return RuleResult(applied=True, sql=new_sql, rule_name=self.name)
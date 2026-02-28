"""
Define rewrite rule's external tool
- RewriteRule.apply(sql, ctx) -> Ruleresult
- Recall if applied + new SQL + rule_name
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class RuleContext:
    source_dialect: str
    target_dialect: str = "snowflake"


@dataclass(frozen=True)
class RuleResult:
    applied: bool
    sql: str
    rule_name: str | None = None


class RewriteRule(ABC):
    name: str

    @abstractmethod
    def apply(self, sql: str, ctx: RuleContext) -> RuleResult:
        raise NotImplementedError
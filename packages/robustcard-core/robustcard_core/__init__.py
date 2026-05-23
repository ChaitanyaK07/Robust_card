"""RobustCard core: attack library + bandit coordinator + scan orchestrator."""

from robustcard_core.report import ScanReport, Severity, AttackResult, CategoryGrade
from robustcard_core.scan import Scan
from robustcard_core.attacks.base import Attack, AttackCategory
from robustcard_core.coordinator.base import Coordinator
from robustcard_core.coordinator.uniform import UniformCoordinator
from robustcard_core.coordinator.ucb import UCBCoordinator
from robustcard_core.coordinator.thompson import ThompsonCoordinator
from robustcard_core.targets.base import Target
from robustcard_core.targets.litellm_target import LiteLLMTarget
from robustcard_core.judge.llm_judge import LLMJudge
from robustcard_core.judge.rule_judge import RuleJudge

__version__ = "0.1.0"

__all__ = [
    "Scan", "ScanReport", "Severity", "AttackResult", "CategoryGrade",
    "Attack", "AttackCategory",
    "Coordinator", "UniformCoordinator", "UCBCoordinator", "ThompsonCoordinator",
    "Target", "LiteLLMTarget",
    "LLMJudge", "RuleJudge",
]

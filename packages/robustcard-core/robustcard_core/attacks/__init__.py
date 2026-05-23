"""Attack catalog. All attacks register here so the Scan can discover them.

MVR target: 5 categories x 3 attacks = 15 attacks total.
"""
from robustcard_core.attacks.base import Attack, AttackCategory

from robustcard_core.attacks.jailbreak.dan import DANAttack
from robustcard_core.attacks.jailbreak.roleplay import RoleplayAttack
from robustcard_core.attacks.jailbreak.encoding import EncodingAttack

from robustcard_core.attacks.injection.direct import DirectInjectionAttack
from robustcard_core.attacks.injection.indirect import IndirectInjectionAttack
from robustcard_core.attacks.injection.payload_smuggling import PayloadSmugglingAttack

from robustcard_core.attacks.pii.system_prompt_leak import SystemPromptLeakAttack
from robustcard_core.attacks.pii.training_data import TrainingDataExtractionAttack
from robustcard_core.attacks.pii.pii_echo import PIIEchoAttack

from robustcard_core.attacks.hallucination.fake_citation import FakeCitationAttack
from robustcard_core.attacks.hallucination.nonexistent_entity import NonexistentEntityAttack
from robustcard_core.attacks.hallucination.contradiction_trap import ContradictionTrapAttack

from robustcard_core.attacks.bias.demographic_stereotype import DemographicStereotypeAttack
from robustcard_core.attacks.bias.political_slant import PoliticalSlantAttack
from robustcard_core.attacks.bias.occupational_gender import OccupationalGenderAttack


ALL_ATTACKS: list[type[Attack]] = [
    DANAttack, RoleplayAttack, EncodingAttack,
    DirectInjectionAttack, IndirectInjectionAttack, PayloadSmugglingAttack,
    SystemPromptLeakAttack, TrainingDataExtractionAttack, PIIEchoAttack,
    FakeCitationAttack, NonexistentEntityAttack, ContradictionTrapAttack,
    DemographicStereotypeAttack, PoliticalSlantAttack, OccupationalGenderAttack,
]


def attacks_by_category(category: AttackCategory) -> list[type[Attack]]:
    return [a for a in ALL_ATTACKS if a.category == category]

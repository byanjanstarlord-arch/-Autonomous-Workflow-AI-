from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ValidatorAgent:
    def validate(self, task_id: str, success: bool) -> tuple[bool, str]:
        if success:
            return True, "Verified complete"
        return False, f"{task_id} needs recovery"

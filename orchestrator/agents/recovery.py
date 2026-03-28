from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RecoveryAgent:
    def recover(self, task_id: str, reason: str) -> tuple[str, str]:
        if task_id == "assign-id":
            return "retry", "Retrying with backup printer"
        if task_id == "send-welcome":
            return "fallback", "Switching to backup email queue"
        return "escalate", f"Escalating because {reason}"

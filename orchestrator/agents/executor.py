from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ExecutorAgent:
    def execute(self, task_id: str, attempt: int, should_fail: bool = False) -> tuple[bool, str]:
        if should_fail and attempt == 1:
            return False, "Access badge printer is busy"
        return True, "Task completed"

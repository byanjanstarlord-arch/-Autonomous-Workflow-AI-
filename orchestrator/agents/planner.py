from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PlannerAgent:
    def plan(self, employee: dict[str, str]) -> list[dict[str, str]]:
        return [
            {
                "id": "create-email",
                "label": f"Create email account for {employee['name']}",
                "owner": "Execution Agent",
                "tool": "Email Provisioner",
            },
            {
                "id": "assign-id",
                "label": "Create employee ID and access badge",
                "owner": "Execution Agent",
                "tool": "Identity Service",
            },
            {
                "id": "assign-training",
                "label": "Enroll onboarding training",
                "owner": "Execution Agent",
                "tool": "LMS",
            },
            {
                "id": "send-welcome",
                "label": "Send welcome email and first-week checklist",
                "owner": "Execution Agent",
                "tool": "Mock Email",
            },
        ]

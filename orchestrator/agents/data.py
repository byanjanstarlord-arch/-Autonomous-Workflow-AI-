from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any


DEFAULT_EMPLOYEE_DB: dict[str, dict[str, Any]] = {
    "John": {
        "department": "Engineering",
        "manager": "Priya Nair",
        "location": "Bengaluru",
        "startDate": "2026-04-06",
    },
    "Aditi": {
        "department": "Growth",
        "manager": "Neha Rao",
        "location": "Bengaluru",
        "startDate": "2026-04-06",
    },
    "Rahul": {
        "department": "Revenue",
        "manager": "Ishaan Kapoor",
        "location": "Remote",
        "startDate": "2026-04-06",
    },
}


@dataclass
class DataAgent:
    employee_db: dict[str, dict[str, Any]] = None

    def __post_init__(self) -> None:
        if self.employee_db is None:
            self.employee_db = DEFAULT_EMPLOYEE_DB

    def fetch(self, employee_name: str, role: str) -> dict[str, Any]:
        row = self.employee_db.get(employee_name, {})
        return {
            "name": employee_name,
            "role": role,
            "department": row.get("department", "Engineering"),
            "manager": row.get("manager", "Team Lead"),
            "location": row.get("location", "Remote"),
            "startDate": row.get("startDate", "2026-04-06"),
        }

    def _mailbox_alias(self, employee_name: str) -> str:
        parts = [part for part in re.split(r"\s+", employee_name.strip()) if part]
        if not parts:
            return "newhire"
        if len(parts) == 1:
            return parts[0].lower()
        first = parts[0].lower()
        last = parts[-1].lower()
        return f"{first}.{last[0]}"

    def _seed(self, employee: dict[str, Any]) -> int:
        token = f"{employee['name']}|{employee['role']}|{employee['department']}"
        return sum(ord(char) for char in token)

    def build_onboarding_package(self, employee: dict[str, Any]) -> dict[str, Any]:
        alias = self._mailbox_alias(employee["name"])
        seed = self._seed(employee)
        employee_id = f"EMP{1000 + seed % 9000:04d}"
        badge_id = f"BG{7000 + seed % 2000:04d}"
        time_saved_percent = 97
        manual_hours = 16
        automated_minutes = 30

        checklist = [
            {"label": "Laptop assigned", "status": "done"},
            {"label": "Slack workspace added", "status": "done"},
            {"label": "GitHub access granted", "status": "done"},
            {"label": "Training scheduled", "status": "done"},
        ]

        welcome_email = {
            "subject": f"Welcome to the company, {employee['name']}!",
            "preview": [
                f"Hi {employee['name']},",
                f"Welcome to the {employee['department']} team at Northstar Systems.",
                f"Your email, badge, and onboarding checklist are ready for day one.",
            ],
        }

        return {
            "mailbox": {
                "address": f"{alias}@company.com",
                "status": "Active",
                "initialPassword": "Welcome@2026!",
                "delivery": "Secure onboarding channel",
            },
            "identity": {
                "employeeId": employee_id,
                "badgeId": badge_id,
                "accessLevel": employee["department"],
                "badgeStatus": "Printed",
            },
            "checklist": checklist,
            "welcomeEmail": welcome_email,
            "impact": {
                "manualTime": f"{manual_hours} hours",
                "automatedTime": f"{automated_minutes} minutes",
                "timeSavedPercent": time_saved_percent,
                "agentsInvolved": 5,
                "tasksAutomated": len(checklist),
            },
        }

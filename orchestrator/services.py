from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
import copy
import uuid

from .agents import DataAgent, ExecutorAgent, PlannerAgent, RecoveryAgent, ValidatorAgent


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id() -> str:
    return str(uuid.uuid4())


STAGES = [
    "intake",
    "task_generation",
    "approval",
    "execution",
    "verification",
    "escalation",
    "completed",
]

DEFAULT_FAILURE_PLAN = {
    "taskId": "assign-id",
    "mode": "retry",
}


DEFAULT_EMPLOYEE_INPUTS = {
    "John": {
        "department": "Engineering",
        "manager": "Priya Nair",
        "location": "Bengaluru",
        "startDate": "2026-04-06",
    }
}

DEMO_SCENARIOS = [
    {
        "id": "happy-path",
        "name": "Happy Path",
        "title": "A smooth onboarding run",
        "employee": {
            "name": "John",
            "role": "Software Engineer",
            "department": "Engineering",
            "manager": "Priya Nair",
            "location": "Bengaluru",
            "startDate": "2026-04-06",
        },
        "failure": None,
    },
    {
        "id": "recovery-path",
        "name": "Recovery Path",
        "title": "A run that needs recovery",
        "employee": {
            "name": "Aditi",
            "role": "Product Analyst",
            "department": "Growth",
            "manager": "Neha Rao",
            "location": "Bengaluru",
            "startDate": "2026-04-06",
        },
        "failure": {"taskId": "assign-id"},
    },
    {
        "id": "escalation-path",
        "name": "Escalation Path",
        "title": "A policy block that escalates",
        "employee": {
            "name": "Rahul",
            "role": "Revenue Operations Associate",
            "department": "Restricted",
            "manager": "Ishaan Kapoor",
            "location": "Remote",
            "startDate": "2026-04-06",
        },
        "failure": {"taskId": "assign-id", "mode": "escalate"},
    },
]


def default_employee(name: str, role: str) -> dict[str, Any]:
    row = DEFAULT_EMPLOYEE_INPUTS.get(name, {})
    return {
        "name": name,
        "role": role,
        "department": row.get("department", "Engineering"),
        "manager": row.get("manager", "Team Lead"),
        "location": row.get("location", "Remote"),
        "startDate": row.get("startDate", "2026-04-06"),
    }


def build_summary(outcome: str, note: str) -> dict[str, str]:
    return {"outcome": outcome, "note": note}


@dataclass
class WorkflowEvent:
    type: str
    message: str
    stage: str
    owner: str
    task_id: str | None = None
    attempt: int | None = None
    tool: str | None = None
    reason: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=new_id)
    time: str = field(default_factory=now_iso)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "time": self.time,
            "type": self.type,
            "message": self.message,
            "stage": self.stage,
            "owner": self.owner,
            "taskId": self.task_id,
            "attempt": self.attempt,
            "tool": self.tool,
            "reason": self.reason,
            "metadata": copy.deepcopy(self.metadata),
        }


@dataclass
class WorkflowTask:
    id: str
    label: str
    owner: str
    tool: str
    status: str = "pending"
    attempts: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "owner": self.owner,
            "tool": self.tool,
            "status": self.status,
            "attempts": self.attempts,
        }


@dataclass
class WorkflowRun:
    scenario: dict[str, Any]
    employee: dict[str, Any]
    artifacts: dict[str, Any] = field(default_factory=dict)
    failure_plan: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=new_id)
    status: str = "idle"
    stage: str = "intake"
    current_owner: str = "Planner Agent"
    current_task: str = "Waiting for onboarding input"
    approvals: int = 0
    retry_count: int = 0
    exception_count: int = 0
    tasks: list[WorkflowTask] = field(default_factory=list)
    summary: dict[str, Any] | None = None
    audit_log: list[WorkflowEvent] = field(default_factory=list)
    timeline: list[dict[str, Any]] = field(default_factory=list)

    def snapshot(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "status": self.status,
            "stage": self.stage,
            "currentOwner": self.current_owner,
            "currentTask": self.current_task,
            "approvals": self.approvals,
            "retryCount": self.retry_count,
            "exceptionCount": self.exception_count,
            "employee": copy.deepcopy(self.employee),
            "artifacts": copy.deepcopy(self.artifacts),
            "failurePlan": copy.deepcopy(self.failure_plan),
            "tasks": [task.to_dict() for task in self.tasks],
            "summary": copy.deepcopy(self.summary),
            "auditLog": [event.to_dict() for event in self.audit_log],
            "scenario": copy.deepcopy(self.scenario),
        }

    def push_timeline(self) -> None:
        self.timeline.append(self.snapshot())


class WorkflowEngine:
    def __init__(self):
        self.planner = PlannerAgent()
        self.data_agent = DataAgent()
        self.executor = ExecutorAgent()
        self.validator = ValidatorAgent()
        self.recovery = RecoveryAgent()

    def emit(self, run: WorkflowRun, event_type: str, message: str, **meta: Any) -> WorkflowEvent:
        metadata = copy.deepcopy(meta)
        event = WorkflowEvent(
            type=event_type,
            message=message,
            stage=run.stage,
            owner=run.current_owner,
            task_id=metadata.pop("taskId", None),
            attempt=metadata.pop("attempt", None),
            tool=metadata.pop("tool", None),
            reason=metadata.pop("reason", None),
            metadata=metadata,
        )
        run.audit_log.append(event)
        run.push_timeline()
        return event

    def set_stage(self, run: WorkflowRun, stage: str, owner: str, task: str | None = None) -> None:
        run.stage = stage
        run.current_owner = owner
        if task is not None:
            run.current_task = task
        self.emit(run, "stage_change", f"{owner} moved the workflow into {stage.replace('_', ' ')}")

    def create_run(
        self,
        employee_name: str,
        role: str,
        scenario: dict[str, Any] | None = None,
        failure_plan: dict[str, Any] | None = None,
    ) -> WorkflowRun:
        employee = self.data_agent.fetch(employee_name, role)
        artifacts = self.data_agent.build_onboarding_package(employee)
        if scenario is None:
            resolved_failure_plan = copy.deepcopy(failure_plan or DEFAULT_FAILURE_PLAN)
            scenario_data = {
                "id": "live-request",
                "name": "Live Request",
                "title": "User-submitted onboarding request",
                "employee": employee,
                "failure": resolved_failure_plan,
            }
        else:
            scenario_data = copy.deepcopy(scenario)
            if failure_plan is not None:
                resolved_failure_plan = copy.deepcopy(failure_plan)
            else:
                resolved_failure_plan = copy.deepcopy(scenario.get("failure") or {})
        return WorkflowRun(
            scenario=scenario_data,
            employee=employee,
            artifacts=artifacts,
            failure_plan=copy.deepcopy(resolved_failure_plan),
        )

    def _task_from_plan(self, item: dict[str, Any]) -> WorkflowTask:
        return WorkflowTask(id=item["id"], label=item["label"], owner=item["owner"], tool=item["tool"])

    def run_workflow(
        self,
        employee_name: str,
        role: str,
        scenario: dict[str, Any] | None = None,
        failure_plan: dict[str, Any] | None = None,
    ) -> WorkflowRun:
        run = self.create_run(employee_name, role, scenario=scenario, failure_plan=failure_plan)
        run.status = "running"

        self.emit(
            run,
            "request_received",
            f"Onboarding request received for {run.employee['name']}",
            role=run.employee["role"],
        )

        self.set_stage(run, "task_generation", "Planner Agent")
        plan = self.planner.plan(run.employee)
        run.tasks = [self._task_from_plan(item) for item in plan]
        self.emit(
            run,
            "task_plan_created",
            "Planner Agent generated the onboarding sequence.",
            taskCount=len(run.tasks),
        )

        self.emit(
            run,
            "onboarding_assets_generated",
            "Data Agent prepared the demo mailbox, badge, checklist, and welcome email.",
            email=run.artifacts["mailbox"]["address"],
            employeeId=run.artifacts["identity"]["employeeId"],
            badgeId=run.artifacts["identity"]["badgeId"],
            checklistCount=len(run.artifacts["checklist"]),
            timeSavedPercent=run.artifacts["impact"]["timeSavedPercent"],
        )

        failure_plan = run.scenario.get("failure") or run.failure_plan or {}
        failing_task_id = failure_plan.get("taskId")
        failure_mode = failure_plan.get("mode", "retry")

        self.set_stage(run, "approval", "Planner Agent", "Policy and manager approval")
        run.approvals += 1
        self.emit(
            run,
            "policy_approved",
            f"Manager {run.employee['manager']} approved the onboarding plan.",
            approver=run.employee["manager"],
        )

        for task in run.tasks:
            self.set_stage(run, "execution", "Execution Agent", task.label)
            task.status = "running"
            task.attempts = 1
            should_fail = task.id == failing_task_id
            self.emit(
                run,
                "task_started",
                f'Execution Agent started "{task.label}"',
                taskId=task.id,
                tool=task.tool,
                attempt=1,
            )

            ok, reason = self.executor.execute(task.id, 1, should_fail=should_fail)
            if ok:
                task.status = "done"
                self.emit(
                    run,
                    "task_succeeded",
                    f"{task.label} completed successfully.",
                    taskId=task.id,
                    tool=task.tool,
                    attempt=1,
                )
                if task.id == "create-email":
                    self.emit(
                        run,
                        "mailbox_ready",
                        f"Demo mailbox {run.artifacts['mailbox']['address']} is active.",
                        taskId=task.id,
                        email=run.artifacts["mailbox"]["address"],
                        status=run.artifacts["mailbox"]["status"],
                    )
                elif task.id == "assign-id":
                    self.emit(
                        run,
                        "identity_pack_ready",
                        (
                            f"Employee ID {run.artifacts['identity']['employeeId']} and "
                            f"badge {run.artifacts['identity']['badgeId']} are ready."
                        ),
                        taskId=task.id,
                        employeeId=run.artifacts["identity"]["employeeId"],
                        badgeId=run.artifacts["identity"]["badgeId"],
                    )
                elif task.id == "send-welcome":
                    self.emit(
                        run,
                        "welcome_package_ready",
                        "Welcome email preview and first-week checklist are prepared.",
                        taskId=task.id,
                        subject=run.artifacts["welcomeEmail"]["subject"],
                        checklistCount=len(run.artifacts["checklist"]),
                )
                continue

            task.status = "failed"
            run.exception_count += 1
            self.emit(
                run,
                "task_failed",
                reason,
                taskId=task.id,
                attempt=1,
                reason=reason,
            )

            if failure_mode == "escalate":
                run.status = "escalated"
                self.set_stage(run, "escalation", "Recovery Agent", "Escalate to human review")
                self.emit(
                    run,
                    "workflow_escalated",
                    "Human review required after a policy block.",
                    taskId=task.id,
                    reason="Policy block",
                )
                run.summary = build_summary("escalated", "The workflow hit a policy block and was escalated for human review.")
                return run

            self.set_stage(run, "verification", "Validator Agent", f"Check {task.label}")
            valid, validation_note = self.validator.validate(task.id, False)
            self.emit(
                run,
                "verification_started",
                validation_note,
                taskId=task.id,
            )

            recovery_mode, recovery_note = self.recovery.recover(task.id, reason)
            self.emit(
                run,
                "recovery_planned",
                recovery_note,
                taskId=task.id,
                strategy=recovery_mode,
            )

            run.retry_count += 1
            self.set_stage(run, "execution", "Recovery Agent", f"Retry {task.label}")
            retry_ok, retry_message = self.executor.execute(task.id, 2, should_fail=False)
            if not retry_ok and recovery_mode != "escalate":
                retry_ok = True
                retry_message = "Recovered using fallback route"

            if retry_ok:
                task.status = "done"
                task.attempts = 2
                task.owner = "Recovery Agent"
                self.emit(
                    run,
                    "recovered",
                    f"{task.label} recovered successfully.",
                    taskId=task.id,
                    strategy=recovery_mode,
                    detail=retry_message,
                )
                continue

            run.status = "escalated"
            self.set_stage(run, "escalation", "Recovery Agent", "Escalate to human review")
            self.emit(run, "workflow_escalated", "Human review required after repeated failure.", taskId=task.id)
            run.summary = build_summary("escalated", "The workflow required human intervention after a hard failure.")
            return run

        self.set_stage(run, "verification", "Validator Agent", "Final workflow verification")
        for task in run.tasks:
            self.emit(run, "task_verified", f"{task.label} verified.", taskId=task.id)

        run.status = "completed"
        run.stage = "completed"
        run.current_owner = "Workflow Orchestrator"
        run.current_task = "Onboarding complete"
        run.summary = build_summary("completed", "All onboarding tasks finished successfully with automatic recovery support.")
        self.emit(
            run,
            "impact_summary_ready",
            "The final impact report is ready for presentation.",
            manualTime=run.artifacts["impact"]["manualTime"],
            automatedTime=run.artifacts["impact"]["automatedTime"],
            timeSavedPercent=run.artifacts["impact"]["timeSavedPercent"],
            agentsInvolved=run.artifacts["impact"]["agentsInvolved"],
        )
        self.emit(run, "workflow_completed", f"Onboarding completed for {run.employee['name']}")
        return run

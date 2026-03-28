import json

from django.test import Client, TestCase

from .models import WorkflowRunRecord
from .services import DEMO_SCENARIOS, WorkflowEngine


class WorkflowEngineTests(TestCase):
    def test_happy_path_completes(self):
        engine = WorkflowEngine()
        run = engine.run_workflow("John", "Software Engineer")

        self.assertEqual(run.status, "completed")
        self.assertEqual(run.stage, "completed")
        self.assertEqual(run.retry_count, 1)
        self.assertEqual(run.exception_count, 1)
        self.assertTrue(any(event.type == "workflow_completed" for event in run.audit_log))
        self.assertEqual(run.artifacts["mailbox"]["address"], "john@company.com")
        self.assertTrue(run.artifacts["identity"]["employeeId"].startswith("EMP"))
        self.assertEqual(len(run.artifacts["checklist"]), 4)

    def test_demo_happy_path_skips_recovery(self):
        engine = WorkflowEngine()
        scenario = next(item for item in DEMO_SCENARIOS if item["id"] == "happy-path")
        run = engine.run_workflow(scenario["employee"]["name"], scenario["employee"]["role"], scenario=scenario)

        self.assertEqual(run.status, "completed")
        self.assertEqual(run.retry_count, 0)
        self.assertEqual(run.exception_count, 0)
        self.assertTrue(any(event.type == "impact_summary_ready" for event in run.audit_log))

    def test_demo_escalation_path_escalates(self):
        engine = WorkflowEngine()
        scenario = next(item for item in DEMO_SCENARIOS if item["id"] == "escalation-path")
        run = engine.run_workflow(scenario["employee"]["name"], scenario["employee"]["role"], scenario=scenario)

        self.assertEqual(run.status, "escalated")
        self.assertEqual(run.summary["outcome"], "escalated")
        self.assertTrue(any(event.type == "workflow_escalated" for event in run.audit_log))

    def test_failure_recovery_happens(self):
        engine = WorkflowEngine()
        run = engine.run_workflow("John", "Software Engineer")

        self.assertEqual(run.status, "completed")
        self.assertTrue(any(event.type == "task_failed" for event in run.audit_log))
        self.assertTrue(any(event.type == "recovered" for event in run.audit_log))

    def test_audit_trail_contains_metadata(self):
        engine = WorkflowEngine()
        run = engine.run_workflow("John", "Software Engineer")

        first = run.audit_log[0]
        self.assertTrue(first.time)
        self.assertTrue(first.message)
        self.assertTrue(first.stage)
        self.assertTrue(first.owner)


class WorkflowApiTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_dashboard_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Workflow Orchestrator for employee onboarding")

    def test_scenarios_api(self):
        response = self.client.get("/api/scenarios/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload["scenarios"]), len(DEMO_SCENARIOS))

    def test_start_workflow_api_returns_timeline(self):
        response = self.client.post(
            "/api/start-workflow/",
            data=json.dumps({"employee_name": "John", "role": "Software Engineer"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["run"]["employee"]["name"], "John")
        self.assertGreater(len(payload["timeline"]), 0)
        self.assertIn("artifacts", payload["run"])
        self.assertIn("welcomeEmail", payload["run"]["artifacts"])
        self.assertTrue(WorkflowRunRecord.objects.exists())

    def test_demo_endpoint_returns_happy_path_assets(self):
        response = self.client.get("/api/demo/happy-path/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["run"]["status"], "completed")
        self.assertEqual(payload["run"]["retryCount"], 0)
        self.assertIn("impact", payload["run"]["artifacts"])
        self.assertEqual(payload["run"]["artifacts"]["impact"]["timeSavedPercent"], 97)

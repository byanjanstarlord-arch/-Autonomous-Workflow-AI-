import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from django.shortcuts import render

from .models import WorkflowRunRecord
from .services import DEMO_SCENARIOS, STAGES, WorkflowEngine


@require_GET
def dashboard(request):
    return render(request, "orchestrator/dashboard.html")


@require_GET
def scenarios_api(request):
    scenarios = [
        {
            "id": item["id"],
            "name": item["name"],
            "title": item["title"],
            "employee": item["employee"],
            "failure": bool(item.get("failure")),
        }
        for item in DEMO_SCENARIOS
    ]
    return JsonResponse({"scenarios": scenarios})


def _workflow_response(run):
    payload = {
        "run": run.snapshot(),
        "timeline": run.timeline,
        "stages": STAGES,
    }
    WorkflowRunRecord.objects.create(
        employee_name=run.employee["name"],
        role=run.employee["role"],
        status=run.status,
        run_payload=payload["run"],
        timeline=payload["timeline"],
    )
    return JsonResponse(payload)


@csrf_exempt
@require_POST
def start_workflow(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    employee_name = (payload.get("employee_name") or "").strip()
    role = (payload.get("role") or "").strip()
    if not employee_name or not role:
        return JsonResponse({"error": "employee_name and role are required"}, status=400)

    engine = WorkflowEngine()
    run = engine.run_workflow(employee_name, role)
    return _workflow_response(run)


@require_GET
def demo_run(request, scenario_id: str):
    engine = WorkflowEngine()
    scenario = next((item for item in DEMO_SCENARIOS if item["id"] == scenario_id), DEMO_SCENARIOS[0])
    run = engine.run_workflow(
        scenario["employee"]["name"],
        scenario["employee"]["role"],
        scenario=scenario,
    )
    return _workflow_response(run)

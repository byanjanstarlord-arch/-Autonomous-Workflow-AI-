from django.db import models


class WorkflowRunRecord(models.Model):
    employee_name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    status = models.CharField(max_length=32)
    run_payload = models.JSONField(default=dict)
    timeline = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.employee_name} - {self.role} - {self.status}"

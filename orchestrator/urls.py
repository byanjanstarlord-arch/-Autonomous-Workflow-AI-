from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/scenarios/", views.scenarios_api, name="api-scenarios"),
    path("api/start-workflow/", views.start_workflow, name="start-workflow"),
    path("api/demo/<str:scenario_id>/", views.demo_run, name="demo-run"),
]

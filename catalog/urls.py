from django.urls import path

from .views import (
    VehicleEngineListView,
    VehicleGenerationListView,
    VehicleModelListView,
)

app_name = "catalog"

urlpatterns = [
    path("models/", VehicleModelListView.as_view(), name="model-list"),
    path("generations/", VehicleGenerationListView.as_view(), name="generation-list"),
    path("engines/", VehicleEngineListView.as_view(), name="engine-list"),
]

from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpRequest, JsonResponse
from django.views import View

from .models import VehicleEngine, VehicleGeneration, VehicleModel


class VehicleModelListView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> JsonResponse:
        brand_id = request.GET.get("brand_id")

        try:
            brand_id = int(brand_id)

        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid brand_id"}, status=400)

        if brand_id <= 0:
            return JsonResponse({"error": "Invalid brand_id"}, status=400)

        vehicle_models = (
            VehicleModel.objects.filter(
                brand_id=brand_id,
            )
            .order_by(
                "name",
            )
            .values(
                "id",
                "name",
            )
        )

        return JsonResponse(list(vehicle_models), safe=False)


class VehicleGenerationListView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> JsonResponse:

        model_id = request.GET.get("model_id")

        try:
            model_id = int(model_id)

        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid model_id"}, status=400)

        if model_id <= 0:
            return JsonResponse({"error": "Invalid model_id"}, status=400)

        vehicle_generations = (
            VehicleGeneration.objects.filter(
                model_id=model_id,
            )
            .order_by(
                "name",
            )
            .values(
                "id",
                "name",
                "year_start",
                "year_end",
                "body_type",
            )
        )

        return JsonResponse(list(vehicle_generations), safe=False)


class VehicleEngineListView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> JsonResponse:

        generation_id = request.GET.get("generation_id")

        try:
            generation_id = int(generation_id)

        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid generation_id"}, status=400)

        if generation_id <= 0:
            return JsonResponse({"error": "Invalid generation_id"}, status=400)

        vehicle_engines = (
            VehicleEngine.objects.filter(
                generation_id=generation_id,
            )
            .order_by(
                "label",
            )
            .values(
                "id",
                "label",
                "fuel_type",
                "displacement_cc",
                "power_hp",
                "transmission",
                "drivetrain",
            )
        )

        return JsonResponse(list(vehicle_engines), safe=False)

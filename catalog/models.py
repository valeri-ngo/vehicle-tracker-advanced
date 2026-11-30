from django.db import models


class VehicleBrand(models.Model):
    """Represent a vehicle brand in the shared catalog."""

    source_id = models.BigIntegerField(
        unique=True,
    )

    name = models.TextField()
    group = models.TextField()
    country = models.TextField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ("name",)
        verbose_name_plural = "Vehicle Brands"

    def __str__(self) -> str:
        return self.name


class VehicleModel(models.Model):
    """Represent a vehicle model associated with a brand."""

    source_id = models.BigIntegerField(
        unique=True,
    )

    brand = models.ForeignKey(
        "VehicleBrand",
        on_delete=models.PROTECT,
        related_name="models",
    )

    name = models.TextField()
    year_start = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )
    year_end = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ("brand__name", "name")
        verbose_name_plural = "Vehicle Models"

    def __str__(self) -> str:
        return f"{self.brand} {self.name}"


class VehicleGeneration(models.Model):
    """Represent a production generation of a vehicle model."""

    source_id = models.BigIntegerField(
        unique=True,
    )

    model = models.ForeignKey(
        "VehicleModel",
        on_delete=models.PROTECT,
        related_name="generations",
    )

    name = models.TextField()

    year_start = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    year_end = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    body_type = models.TextField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ("model__brand__name", "model__name", "-year_start", "name")
        verbose_name_plural = "Vehicle Generations"

    def __str__(self) -> str:
        return f"{self.model.brand} {self.name}"


class VehicleEngine(models.Model):
    """Represent a production engine of a vehicle model."""

    source_id = models.BigIntegerField(
        unique=True,
    )

    generation = models.ForeignKey(
        "VehicleGeneration",
        on_delete=models.PROTECT,
        related_name="engines",
    )

    label = models.TextField()

    fuel_type = models.TextField(
        null=True,
        blank=True,
    )

    cylinders = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    displacement_cc = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    power_hp = models.FloatField(
        null=True,
        blank=True,
    )

    torque_nm = models.FloatField(
        null=True,
        blank=True,
    )

    transmission = models.TextField(
        null=True,
        blank=True,
    )

    drivetrain = models.TextField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ("generation", "label", "source_id")
        verbose_name_plural = "Vehicle Engines"

    def __str__(self) -> str:
        return f"{self.generation} {self.label}"

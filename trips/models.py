from django.db import models


class TravelProject(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name

    def has_visited_places(self):
        return self.places.filter(visited=True).exists()

    def refresh_completion_status(self):
        total_places = self.places.count()
        visited_places = self.places.filter(visited=True).count()

        should_be_completed = total_places > 0 and total_places == visited_places

        if self.completed != should_be_completed:
            self.completed = should_be_completed
            TravelProject.objects.filter(id=self.id).update(completed=should_be_completed)


class ProjectPlace(models.Model):
    project = models.ForeignKey(
        TravelProject,
        related_name="places",
        on_delete=models.CASCADE,
    )

    external_id = models.PositiveIntegerField()
    title = models.CharField(max_length=255)

    notes = models.TextField(blank=True)
    visited = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["project", "external_id"],
                name="unique_external_place_per_project",
            )
        ]

    def __str__(self):
        return f"{self.title} - {self.project.name}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.project.refresh_completion_status()
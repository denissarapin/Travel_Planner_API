from django.urls import path

from trips.views import (
    ProjectPlaceDetailView,
    ProjectPlaceListCreateView,
    TravelProjectDetailView,
    TravelProjectListCreateView,
)


urlpatterns = [
    path(
        "projects/",
        TravelProjectListCreateView.as_view(),
        name="project-list-create",
    ),
    path(
        "projects/<int:project_id>/",
        TravelProjectDetailView.as_view(),
        name="project-detail",
    ),
    path(
        "projects/<int:project_id>/places/",
        ProjectPlaceListCreateView.as_view(),
        name="project-place-list-create",
    ),
    path(
        "projects/<int:project_id>/places/<int:place_id>/",
        ProjectPlaceDetailView.as_view(),
        name="project-place-detail",
    ),
]
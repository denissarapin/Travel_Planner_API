from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response

from trips.models import ProjectPlace, TravelProject
from trips.serializers import (
    ProjectPlaceInputSerializer,
    ProjectPlaceSerializer,
    ProjectPlaceUpdateSerializer,
    TravelProjectCreateSerializer,
    TravelProjectSerializer,
    TravelProjectUpdateSerializer,
)


class TravelProjectListCreateView(generics.ListCreateAPIView):
    queryset = TravelProject.objects.prefetch_related("places")
    filterset_fields = ["completed"]
    search_fields = ["name", "description"]
    ordering_fields = ["id", "name", "start_date"]
    ordering = ["id"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return TravelProjectCreateSerializer

        return TravelProjectSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        project = serializer.save()
        response_data = TravelProjectSerializer(project).data

        return Response(response_data, status=status.HTTP_201_CREATED)


class TravelProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TravelProject.objects.prefetch_related("places")
    lookup_url_kwarg = "project_id"

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return TravelProjectUpdateSerializer

        return TravelProjectSerializer

    def update(self, request, *args, **kwargs):
        partial = request.method == "PATCH"
        project = self.get_object()

        serializer = self.get_serializer(
            project,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        project = serializer.save()

        return Response(TravelProjectSerializer(project).data)

    def destroy(self, request, *args, **kwargs):
        project = self.get_object()

        if project.has_visited_places():
            return Response(
                {
                    "detail": "Project cannot be deleted because at least one place is already visited."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        project.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProjectPlaceListCreateView(generics.ListCreateAPIView):
    filterset_fields = ["visited"]
    search_fields = ["title", "notes"]
    ordering_fields = ["id", "title"]
    ordering = ["id"]

    def get_project(self):
        return generics.get_object_or_404(
            TravelProject,
            id=self.kwargs["project_id"],
        )

    def get_queryset(self):
        project = self.get_project()
        return project.places.all()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ProjectPlaceInputSerializer

        return ProjectPlaceSerializer

    def create(self, request, *args, **kwargs):
        project = self.get_project()

        serializer = self.get_serializer(
            data=request.data,
            context={"project": project},
        )
        serializer.is_valid(raise_exception=True)

        place = serializer.save()
        response_data = ProjectPlaceSerializer(place).data

        return Response(response_data, status=status.HTTP_201_CREATED)


class ProjectPlaceDetailView(generics.RetrieveUpdateAPIView):
    lookup_url_kwarg = "place_id"

    def get_queryset(self):
        return ProjectPlace.objects.filter(project_id=self.kwargs["project_id"])

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return ProjectPlaceUpdateSerializer

        return ProjectPlaceSerializer

    def update(self, request, *args, **kwargs):
        partial = request.method == "PATCH"
        place = self.get_object()

        serializer = self.get_serializer(
            place,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)

        place = serializer.save()

        return Response(ProjectPlaceSerializer(place).data)

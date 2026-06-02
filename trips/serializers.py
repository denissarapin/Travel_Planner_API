from django.db import transaction
from rest_framework import serializers

from trips.art_api import get_artwork_from_api
from trips.models import ProjectPlace, TravelProject


MAX_PLACES_PER_PROJECT = 10


class ProjectPlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = [
            "id",
            "external_id",
            "title",
            "notes",
            "visited",
        ]
        read_only_fields = [
            "id",
            "external_id",
            "title",
        ]


class ProjectPlaceInputSerializer(serializers.Serializer):
    external_id = serializers.IntegerField(min_value=1)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_external_id(self, external_id):
        project = self.context.get("project")

        if project and project.places.filter(external_id=external_id).exists():
            raise serializers.ValidationError(
                "This place is already added to this project."
            )

        return external_id

    def validate(self, data):
        project = self.context.get("project")

        if project and project.places.count() >= MAX_PLACES_PER_PROJECT:
            raise serializers.ValidationError(
                f"Project cannot have more than {MAX_PLACES_PER_PROJECT} places."
            )

        return data

    def create(self, validated_data):
        project = self.context["project"]
        artwork_data = get_artwork_from_api(validated_data["external_id"])

        return ProjectPlace.objects.create(
            project=project,
            notes=validated_data.get("notes", ""),
            **artwork_data,
        )


class ProjectPlaceUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = ["notes", "visited"]


class TravelProjectSerializer(serializers.ModelSerializer):
    places = ProjectPlaceSerializer(many=True, read_only=True)
    places_count = serializers.SerializerMethodField()

    class Meta:
        model = TravelProject
        fields = [
            "id",
            "name",
            "description",
            "start_date",
            "completed",
            "places_count",
            "places",
        ]

    def get_places_count(self, project):
        return project.places.count()


class TravelProjectCreateSerializer(serializers.ModelSerializer):
    places = ProjectPlaceInputSerializer(many=True)

    class Meta:
        model = TravelProject
        fields = ["name", "description", "start_date", "places"]

    def validate_places(self, places):
        if not places:
            raise serializers.ValidationError("Project must have at least one place.")

        if len(places) > MAX_PLACES_PER_PROJECT:
            raise serializers.ValidationError(
                f"Project cannot have more than {MAX_PLACES_PER_PROJECT} places."
            )

        external_ids = [place["external_id"] for place in places]

        if len(external_ids) != len(set(external_ids)):
            raise serializers.ValidationError(
                "Request contains duplicate external_id values."
            )

        return places

    @transaction.atomic
    def create(self, validated_data):
        places_data = validated_data.pop("places")
        project = TravelProject.objects.create(**validated_data)

        for place_data in places_data:
            artwork_data = get_artwork_from_api(place_data["external_id"])

            ProjectPlace.objects.create(
                project=project,
                notes=place_data.get("notes", ""),
                **artwork_data,
            )

        project.refresh_completion_status()
        return project


class TravelProjectUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TravelProject
        fields = ["name", "description", "start_date"]
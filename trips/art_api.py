import requests
from django.conf import settings
from django.core.cache import cache
from rest_framework import serializers


ARTWORK_FIELDS = "id,title"


def get_artwork_from_api(external_id):
    cache_key = f"artwork:{external_id}"

    cached_artwork = cache.get(cache_key)
    if cached_artwork:
        return cached_artwork

    url = f"{settings.ART_INSTITUTE_API_BASE_URL}/artworks/{external_id}"

    try:
        response = requests.get(
            url,
            params={"fields": ARTWORK_FIELDS},
            timeout=5,
        )
    except requests.RequestException:
        raise serializers.ValidationError(
            {"external_id": "Art Institute API is not available right now."}
        )

    if response.status_code == 404:
        raise serializers.ValidationError(
            {"external_id": "Artwork with this external_id was not found."}
        )

    if response.status_code != 200:
        raise serializers.ValidationError(
            {"external_id": "Could not validate artwork in Art Institute API."}
        )

    payload = response.json()
    artwork = payload.get("data")

    if not artwork:
        raise serializers.ValidationError(
            {"external_id": "Art Institute API returned empty artwork data."}
        )

    artwork_data = {
        "external_id": artwork["id"],
        "title": artwork.get("title") or "Untitled",
    }

    cache.set(
        cache_key,
        artwork_data,
        timeout=settings.ARTWORK_CACHE_TIMEOUT,
    )

    return artwork_data
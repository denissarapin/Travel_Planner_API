# Travel Planner API

Django REST Framework API for managing travel projects and places to visit.

A project contains places imported from the Art Institute of Chicago API. Users can add notes to places, mark them as visited, and the project is automatically marked as completed when all places are visited.

## Tech Stack

* Python
* Django
* Django REST Framework
* SQLite
* django-filter
* Docker
* Postman

## Features

* Create, list, retrieve, update and delete travel projects
* Create a project with places in one request
* Add places to an existing project
* Validate places using the Art Institute of Chicago API
* Cache successful Art Institute of Chicago API responses
* Add and update notes for project places
* Mark places as visited
* Automatically mark a project as completed when all places are visited
* Prevent deleting a project if any place is already visited
* Prevent adding the same external place twice to the same project
* Limit projects to a maximum of 10 places
* Pagination and filtering for list endpoints
* Docker setup for local running
* Postman collection for API testing

## Requirements

* Python 3.12+
* pip
* Docker and Docker Compose, optional

## Local Setup

Clone the repository:

```bash
git clone <repository-url>
cd <repository-folder>
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

For Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run migrations:

```bash
python manage.py migrate
```

Start the server:

```bash
python manage.py runserver
```

The API will be available at:

```text
http://127.0.0.1:8000/api/
```

## Docker Setup

Build and run the application:

```bash
docker compose up --build
```

The API will be available at:

```text
http://127.0.0.1:8000/api/
```

Stop containers:

```bash
docker compose down
```

## Environment Variables

No environment variables are required for local setup.

The application uses SQLite by default.

The Art Institute of Chicago API base URL is configured in Django settings:

```text
https://api.artic.edu/api/v1
```

## API Endpoints

### Projects

| Method | Endpoint                      | Description                |
| ------ | ----------------------------- | -------------------------- |
| GET    | `/api/projects/`              | List projects              |
| POST   | `/api/projects/`              | Create project with places |
| GET    | `/api/projects/{project_id}/` | Get project details        |
| PUT    | `/api/projects/{project_id}/` | Replace project data       |
| PATCH  | `/api/projects/{project_id}/` | Update project data        |
| DELETE | `/api/projects/{project_id}/` | Delete project             |

### Project Places

| Method | Endpoint                                        | Description                    |
| ------ | ----------------------------------------------- | ------------------------------ |
| GET    | `/api/projects/{project_id}/places/`            | List project places            |
| POST   | `/api/projects/{project_id}/places/`            | Add place to project           |
| GET    | `/api/projects/{project_id}/places/{place_id}/` | Get project place              |
| PUT    | `/api/projects/{project_id}/places/{place_id}/` | Replace place data             |
| PATCH  | `/api/projects/{project_id}/places/{place_id}/` | Update notes or visited status |

## Example Requests

### Create project with places

```bash
curl -X POST http://127.0.0.1:8000/api/projects/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Chicago trip",
    "description": "Museum places I want to visit",
    "start_date": "2026-07-10",
    "places": [
      {
        "external_id": 16568,
        "notes": "Visit first"
      }
    ]
  }'
```

Example response:

```json
{
  "id": 1,
  "name": "Chicago trip",
  "description": "Museum places I want to visit",
  "start_date": "2026-07-10",
  "completed": false,
  "places_count": 1,
  "places": [
    {
      "id": 1,
      "external_id": 16568,
      "title": "Water Lilies",
      "notes": "Visit first",
      "visited": false
    }
  ]
}
```

### Add place to project

```bash
curl -X POST http://127.0.0.1:8000/api/projects/1/places/ \
  -H "Content-Type: application/json" \
  -d '{
    "external_id": 4,
    "notes": "Visit second"
  }'
```

### Update place notes

```bash
curl -X PATCH http://127.0.0.1:8000/api/projects/1/places/1/ \
  -H "Content-Type: application/json" \
  -d '{
    "notes": "Visit first in the morning"
  }'
```

### Mark place as visited

```bash
curl -X PATCH http://127.0.0.1:8000/api/projects/1/places/1/ \
  -H "Content-Type: application/json" \
  -d '{
    "visited": true
  }'
```

When all places in a project are visited, the project becomes completed automatically.

## Pagination and Filtering

Projects:

```text
GET /api/projects/?page=1
GET /api/projects/?completed=true
GET /api/projects/?completed=false
GET /api/projects/?search=Chicago
GET /api/projects/?ordering=name
```

Project places:

```text
GET /api/projects/1/places/?page=1
GET /api/projects/1/places/?visited=true
GET /api/projects/1/places/?visited=false
GET /api/projects/1/places/?search=Water
GET /api/projects/1/places/?ordering=title
```

## Caching

Successful responses from the Art Institute of Chicago API are cached for 1 hour using Django's local memory cache.

This reduces repeated external API calls when the same `external_id` is validated more than once.


## Postman Collection

A Postman collection is included in the repository:

[Postman collection](Postman/Travel_Planner_API.postman_collection.json)

To use it:

1. Open Postman
2. Click `Import`
3. Select `postman/Travel_Planner_API.postman_collection.json`
4. Start the Django server
5. Run the collection

The collection covers the main CRUD endpoints and common validation cases.

## Validation Rules

* A project must be created with at least one place
* A project can have a maximum of 10 places
* A place must exist in the Art Institute of Chicago API before saving
* The same external place cannot be added twice to the same project
* A project cannot be deleted if any of its places are visited
* A project is completed when all its places are visited

## Running Checks

```bash
python manage.py check
```

## Notes

* SQLite database file `db.sqlite3` is not committed
* No authentication is required
* Only fields required by the assessment are exposed in API responses
* Successful Art Institute API responses are cached for 1 hour

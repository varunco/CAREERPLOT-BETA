# PrepPilot architecture

The repository has one active FastAPI application and a React frontend. The backend is organized around features: route handlers live under `app/api/v1`, shared database models live under `app/models`, input validation lives under `app/schemas`, and reusable business rules live under `app/services`. `app/main.py` creates the FastAPI application and registers the routers.

```text
app/
  main.py                 FastAPI app setup and router registration
  core/
    config.py             Environment-backed settings
    database.py           SQLAlchemy engine, base class, IDs, request sessions
    security.py           Password hashing, JWT handling, user/admin dependencies
  models/
    accounts.py           User and profile tables
    catalogue.py          Skills, resources, and assessment questions
    learning.py           Attempts, roadmaps, and roadmap tasks
    career.py             Resume documents, analyses, and interviews
    tracking.py           Study sessions and saved study guidance
  schemas/                Pydantic request and response shapes by feature
  api/v1/                 HTTP routes by feature
  services/roadmaps.py    Roadmap scheduling rules shared by routes
  ai.py                   Optional OpenRouter client
frontend/src/
  App.jsx                 Login state, navigation, and application shell
  api.js                  Shared HTTP client
  components/ui.jsx       Shared page, button, empty-state, and plan components
  features/               One folder for each student-facing feature
alembic/                  Versioned database migrations
scripts/                  Maintenance and catalogue-seeding commands
tests/                    Automated logic checks
```

## Request flow

The browser page calls `frontend/src/api.js`. The helper sends the HTTP request to a route in `app/api/v1`. FastAPI validates request data with the matching schema. Protected routes use `current_user` to verify the bearer token and load the account. The handler then reads or changes SQLAlchemy model records, often through a shared service, and returns JSON. The browser updates its component state from that response.

## Run the application

From the repository root, start the API with `python -m uvicorn app.main:app --reload`. The old `backend/src/backend` package remains only as a compatibility launcher; it is not a second application or database layer. Project setup, dependencies, and deployment configuration are maintained at the repository root.

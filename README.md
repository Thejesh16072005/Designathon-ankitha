<<<<<<< HEAD
# AI Disruption Recovery & Asset Response Orchestrator

Enterprise multi-agent platform for disruption detection, cascading impact analysis, explainable recovery planning, controller approval, maintenance coordination, traveler notifications, and dynamic replanning.

## Quick Start

### Docker Compose

```bash
docker compose up --build
```

Open:

- Command center: http://localhost:5173
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs

### Local Development

Backend:

```bash
python -m pip install -r requirements.txt
uvicorn src.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Demo Login

- Controller: `controller` / `controller`
- Maintenance: `maintenance` / `maintenance`
- Passenger: `passenger` / `passenger`
- Admin: `admin` / `admin`

Start with **Start Chennai Demo**. The scenario generates a severe-storm runway closure, 17 affected flights, 650 affected travelers, 46 crew members, 83 missed connections, three recovery plans, a maintenance work order, and multilingual notifications.

## Implementation

- FastAPI backend with JWT/RBAC, Pydantic schemas, SQLAlchemy/Alembic and LangGraph workflow
- React/TypeScript/Vite/Tailwind command center with Redux Toolkit, React Query and Recharts
- PostgreSQL and Redis deployment through Docker Compose
- Deterministic demo dataset for 100 flights, 5,000 passengers, 500 crew and 50 assets
- CI/CD workflow for backend and frontend validation

See `docs/DEMO_SCRIPT.md`, `docs/ARCHITECTURE.md`, `docs/HLD_LLD.md`, `docs/SECURITY.md`, and `docs/SAMPLE_API.md`.
=======
# Designathon-ankitha
>>>>>>> aa3d43f1a8008e3b72da9553c91d207212e3a18f

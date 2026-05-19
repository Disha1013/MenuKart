# MenuKart Backend

FastAPI + PostgreSQL + SQLAlchemy 2 (async) + Alembic.

## Prerequisites

- Python 3.11+ (you already have 3.13)
- Docker Desktop running (for Postgres + Redis)

## One-time setup

Your `.venv` already exists with all deps installed. If not:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Make sure `.env` exists (copy from `.env.example`):

```powershell
Copy-Item .env.example .env
```

## Run the stack

All commands assume you are inside `backend/` and using PowerShell.

### 1. Start Postgres + Redis

```powershell
docker compose up -d
```

Check they are healthy:

```powershell
docker compose ps
```

### 2. Generate the initial Alembic migration (one time)

```powershell
.venv\Scripts\python.exe -m alembic revision --autogenerate -m "initial"
```

This creates a file in `alembic/versions/` containing all 23 tables.

### 3. Apply migrations

```powershell
.venv\Scripts\python.exe -m alembic upgrade head
```

### 4. Seed sample data (1 recipe: Chicken Biryani, 8 ingredients, 1 supplier)

```powershell
.venv\Scripts\python.exe -m scripts.seed
```

Copy the printed `recipe_id` — you'll need it below.

### 5. Start the API

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

Open OpenAPI docs at http://127.0.0.1:8001/docs

## Manual API tests

Replace `RECIPE_ID` with the UUID printed by the seed script.

```powershell
# Health
curl http://127.0.0.1:8001/health

# List recipes
curl http://127.0.0.1:8001/api/v1/recipes

# Filter by diet
curl "http://127.0.0.1:8001/api/v1/recipes?diet=halal&cuisine=north-indian"

# List ingredients
curl http://127.0.0.1:8001/api/v1/ingredients

# Generate a bundle for 6 servings (was 4 base)
curl -X POST http://127.0.0.1:8001/api/v1/bundles/generate `
  -H "Content-Type: application/json" `
  -d '{\"recipe_id\":\"RECIPE_ID\",\"servings\":6}'
```

For the bundle generate call you should see:
- `total_calories = 620 * 6 = 3720`
- Every ingredient quantity scaled by `6/4 = 1.5`
- `total_price` matching the sum of (quantity × supplier price)
- Each item carries a `supplier_id`

## Useful housekeeping

```powershell
# Reset Postgres (wipe data)
docker compose down -v

# Drop and re-create schema (no data loss safety net)
.venv\Scripts\python.exe -m alembic downgrade base
.venv\Scripts\python.exe -m alembic upgrade head
```

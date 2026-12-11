# Wiremit Transfers Service

A small FastAPI/PostgreSQL service for creating, listing, and cancelling USD transfers to saved recipients. It includes a vanilla JavaScript UI served by the API.

## Start with Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

Open http://localhost:8000. PostgreSQL initializes `db/schema.sql` and `db/seed.sql` automatically.

## Run tests

```bash
python -m pip install -r requirements.txt
pytest -q
```

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Database-backed health check |
| POST | `/transfers` | Create a PENDING transfer |
| GET | `/transfers/{id}` | Fetch one transfer |
| PATCH | `/transfers/{id}/cancel` | Cancel a PENDING transfer |
| GET | `/customers/{id}/transfers?status=PENDING` | List newest transfers, optionally filtered |

Example calls:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/transfers -H 'Content-Type: application/json' \
  -d '{"customerId":1,"recipientId":1,"amount":"100.00"}'
curl http://localhost:8000/transfers/1
curl -X PATCH http://localhost:8000/transfers/1/cancel
curl 'http://localhost:8000/customers/1/transfers?status=PENDING'
```

## Design decisions

- Money uses `Decimal`, not float, and `ROUND_HALF_UP` to two decimal places.
- PostgreSQL constraints enforce status, amount bounds, and `total = amount + fee`; application checks provide clear API messages.
- Status codes: `400` for invalid input or ownership, `404` for missing resources, `409` for cancelling a non-PENDING transfer, `503` for database failure.
- API errors use `{"error":"clear message"}` and API fields use camelCase.

## Where I focused and why

Backend + Data, since that is the strongest fit for this project: transaction rules, database constraints, clear HTTP semantics, and a small testable service.

## Not finished / what I'd do next

- Authentication and authorization for customer-scoped access.
- Idempotency keys for safe retries.
- Pagination and filtering for larger transfer lists.
- Paid/failed status-update flow and audit history.
- Alembic migrations for production schema evolution.
- Structured logging, metrics, tracing, and alerting.
- Replace development-time compose password placeholders with a secrets manager.

## 10-minute demo talking points

1. The database schema protects transfer status, amount bounds, and total calculations independently of Python.
2. Fee logic uses Decimal and half-up rounding, with the 3% and USD 2 minimum rules.
3. The API validates ownership and produces consistent JSON errors and HTTP statuses.
4. Docker Compose starts PostgreSQL and the API with an initialization sequence and healthcheck.
5. The same API serves a simple UI that previews fees, lists transfers, and cancels PENDING transfers.

## Final validation status

- `pytest -q`: **13 passed**.
- Local API smoke tests: `GET /health` 200, `POST /transfers` 201, `GET /transfers/{id}` 200, `PATCH /transfers/{id}/cancel` 200, `GET /customers/{id}/transfers` 200, and PAID cancellation 409.
- Docker and `docker compose` could not be executed in this environment because Docker is not installed. The Dockerfile and Compose configuration are complete and ready to run with `docker compose up --build` on a Docker-enabled host.

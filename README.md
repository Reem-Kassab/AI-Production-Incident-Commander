# AI Production Incident Commander

Local E-commerce microservices and controlled incident simulation environment.

## Included
- Orders, Payments, and Inventory FastAPI services
- PostgreSQL schema and seed data
- Prometheus metrics scraping
- JSON logs to container stdout
- Scenario-based failure injection CLI
- Starter tests

The AI investigation agent, distributed tracing, persistent repositories, remediation workflow, and dashboard are intentionally left for the next phase.

## Architecture
```text
Failure Simulator -> Orders Service -> Inventory Service
                                |----> Payments Service
                                      |
                                  PostgreSQL

Prometheus scrapes metrics from all services.
Services emit structured JSON logs to stdout.
```

## Run (PowerShell)
```powershell
Copy-Item .env.example .env
docker compose up --build -d
```

Check:
- http://localhost:8001/health (Orders)
- http://localhost:8002/health (Payments)
- http://localhost:8003/health (Inventory)
- http://localhost:9090 (Prometheus)
- /docs on each service for API docs

Create an order:
```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8001/orders -ContentType "application/json" -Body '{"customer_id":"CUS-001","sku":"LAPTOP-001","quantity":1,"amount":1200.00}'
```

List and run scenarios:
```powershell
uv run python -m app.simulator.cli list
uv run python -m app.simulator.cli run payment_latency
uv run python -m app.simulator.cli reset payments
```

Available scenarios: `payment_latency`, `payment_errors`, `inventory_db_pressure`, `orders_dependency_timeout`.

## Important limitations
- Order records are currently in-memory; PostgreSQL schema and seed data are provided for the persistence phase.
- Payments and inventory are simulated endpoints; no stock decrement or transaction persistence yet.
- Failure state is in-memory and resets when a service restarts.
- `orders_dependency_timeout` is a placeholder scenario; dynamic timeout injection is not wired yet.
- Admin failure endpoints are unauthenticated and MUST remain local-only.
- Delays and HTTP 503s are controlled app-level simulations, not destructive infrastructure faults.

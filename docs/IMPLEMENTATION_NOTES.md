# Engineering notes / known limitations

1. Orders are currently stored in process memory. PostgreSQL schema and seed records are provided, but persistence is a follow-up task.
2. Payment and inventory endpoints currently return simulated responses; they do not persist transactions or decrement stock.
3. Failure state is in-memory per service and resets on container restart.
4. `orders_dependency_timeout` is a placeholder: the timeout value is recorded but not dynamically applied yet.
5. Metrics are Prometheus process metrics. Distributed tracing is not implemented yet.
6. Failure injection endpoints have no authentication and must remain local-only.
7. The simulator injects a failure; it does not yet trigger the business request automatically. The scenario includes the trigger request for the next iteration.

Recommended next:
- Add SQLAlchemy repositories and persist business transactions.
- Propagate request/trace IDs across downstream HTTP calls.
- Add OpenTelemetry tracing and trace export.
- Implement dynamic dependency timeout injection.
- Make scenario runner inject -> trigger -> collect evidence -> reset in finally.
- Add scenario assertions and baseline/incident snapshots.

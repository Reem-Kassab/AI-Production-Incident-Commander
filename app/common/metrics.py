from prometheus_client import Counter, Gauge, Histogram, make_asgi_app

REQUESTS = Counter("http_requests_total", "Total HTTP requests", ["service", "method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "HTTP request duration", ["service", "endpoint"])
DEPENDENCY_ERRORS = Counter("dependency_errors_total", "Downstream dependency errors", ["service", "dependency", "error_type"])
ACTIVE_FAILURE = Gauge("injected_failure_active", "Active injected failure mode", ["service", "failure_mode"])
metrics_app = make_asgi_app()

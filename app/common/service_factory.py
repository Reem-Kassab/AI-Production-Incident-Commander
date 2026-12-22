from fastapi import FastAPI
from app.common.middleware import ObservabilityMiddleware
from app.common.metrics import metrics_app

def create_service_app(service_name):
    app = FastAPI(title=f"{service_name.title()} Service", version="0.1.0")
    app.add_middleware(ObservabilityMiddleware, service_name=service_name)
    app.mount("/metrics", metrics_app)
    return app

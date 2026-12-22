from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+psycopg://incident_user:change_me_local@localhost:5432/incident_commander"
    payments_service_url: str = "http://localhost:8002"
    inventory_service_url: str = "http://localhost:8003"
    payment_timeout_seconds: float = 3.0
    inventory_timeout_seconds: float = 3.0

settings = Settings()

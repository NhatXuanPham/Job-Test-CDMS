from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    CDMS_API_URL: str = "http://127.0.0.1:8000"
    EMULATOR_INITIAL_PRODUCTS: int = 100
    EMULATOR_MUTATE_INTERVAL_SECONDS: int = 10
    VIETFUL_API_URL: str = "http://127.0.0.1:8001/api/v1/Products"
    POLL_INTERVAL_SECONDS: int = 10
    POLL_PAGE_SIZE: int = 50

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str

    EMULATOR_INITIAL_PRODUCTS: int = 100
    EMULATOR_MUTATE_INTERVAL_SECONDS: int = 10
    VIETFUL_API_URL: str = "http://127.0.0.1:8001/api/v1/Products"
    CDMS_API_URL: str = "http://127.0.0.1:8000"
    POLL_INTERVAL_SECONDS: int = 10
    POLL_PAGE_SIZE: int = 50

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

settings = Settings()
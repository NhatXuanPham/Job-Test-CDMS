from pydantic_settings import BaseSettings, SettingsConfigDict

class EmulatorSettings(BaseSettings):
    EMULATOR_INITIAL_PRODUCTS: int = 100
    EMULATOR_MUTATE_INTERVAL_SECONDS: int = 10

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

emulator_settings = EmulatorSettings()
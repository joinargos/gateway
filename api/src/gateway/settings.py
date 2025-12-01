from enum import Enum
from pathlib import Path

from pydantic import HttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class BuildEnv(str, Enum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    CI = "ci"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GATEWAY_")

    BUILD_ENV: BuildEnv

    API_HOST: str
    API_PORT: int
    API_URL: HttpUrl
    API_JWT_SECRET: SecretStr

    DATABASE_PATH: Path

    @property
    def is_development(self) -> bool:
        return self.BUILD_ENV == BuildEnv.DEVELOPMENT

    @property
    def is_production(self) -> bool:
        return self.BUILD_ENV == BuildEnv.PRODUCTION


settings = Settings.model_validate({})

from typing import Literal

from pydantic import AnyHttpUrl, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):  # Шаблон класса настроек данных для доступа к модели
    llm_api_key: SecretStr = Field(
        validation_alias="LLM_API_KEY",
    )  # API ключ для доступа
    base_url: AnyHttpUrl = Field(
        default="https://api.proxyapi.ru/openai/v1",
        validation_alias="BASE_URL",
    )  # Точка доступа
    model: str = Field(
        default="gpt-4.1",
        min_length=1,
        validation_alias="MODEL",
    )  # Тип модели
    temperature: float = Field(
        default=0.2,
        ge=0.0,
        le=1.0,
        validation_alias="TEMPERATURE",
    )  # Температура ответа модели
    max_output_tokens: int = Field(
        default=80,
        gt=0,
        validation_alias="MAX_OUTPUT_TOKENS",
    )  # Ограничение максимального кол-во токенов ответа модели
    request_timeout_seconds: float = Field(
        default=30.0,
        gt=0.0,
        validation_alias="REQUEST_TIMEOUT_SECONDS",
    )  # Максимальное время ожидание ответа модели
    max_retries: int = Field(
        default=2,
        ge=0,
        le=5,
        validation_alias="MAX_RETRIES"
    )  # Число повторов запросов к модели в случае определенных ошибок
    app_env: Literal["development", "test", "production"] = Field(
        default="development",
        validation_alias="APP_ENV",
    )  # Название окружения

    model_config = SettingsConfigDict(
        env_file=".env",  # "../.env"
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )  # Считывание конфигурационного файла .env

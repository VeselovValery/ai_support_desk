from dataclasses import dataclass

import openai
from openai import OpenAI

from app.config import Settings
from app.llm.errors import (
    LLMAccessError,
    LLMBalanceError,
    LLMConnectionError,
    LLMProviderError,
    LLMRateLimitError,
    LLMRequestError,
    LLMTimeoutError,
)


Message = dict[str, str]  # Шаблон сообщения


@dataclass(frozen=True)
class LLMResult:  # Шаблон класса выдачи данных моделью
    text: str | None  # Текст ответа
    model: str  # Версия модели
    finish_reason: str | None  # Причина завершения
    prompt_tokens: int | None  # Кол-во входных токенов
    completion_tokens: int | None  # Кол-во выходных токенов
    total_tokens: int | None  # Общее кол-во токенов
    response_id: str  # ID запроса в модель


class LLMClient:  # Шаблон класса клиента модели
    def __init__(self, settings: Settings) -> None:
        self._settings = settings  # Передается экземпляр класса Settings с данными для доступа к модели
        self._client = OpenAI(
            base_url=str(settings.base_url),
            api_key=settings.llm_api_key.get_secret_value(),
            timeout=settings.request_timeout_seconds,
            max_retries=settings.max_retries
        )  # Создается экземпляр класса клиента модели из библиотеки openai с пользовательскими данными

    def generate(self, messages: list[Message]) -> LLMResult:
        try:
            return self._generate_once(messages)  # Возвращаем результат выполнения функции self._generate_once(messages)
        except openai.AuthenticationError as error:  # Если возникла ошибка openai.AuthenticationError
            raise LLMAccessError(
                "Провайдер отклонил API-ключ.",
                request_id=error.request_id,
            ) from error
        except openai.PermissionDeniedError as error:  # Если возникла ошибка openai.PermissionDeniedError
            raise LLMAccessError(
                "Недостаточно прав для обращения к модели.",
                request_id=error.request_id,
            ) from error
        except (
            openai.BadRequestError,
            openai.NotFoundError,
            openai.UnprocessableEntityError,
        ) as error:  # Если возникли ошибки openai.BadRequestError, openai.NotFoundError, openai.UnprocessableEntityError
            raise LLMRequestError(
                "Провайдер отклонил модель или параметры запроса.",
                request_id=error.request_id,
            ) from error
        except openai.RateLimitError as error:  # Если возникла ошибка openai.RateLimitError
            raise LLMRateLimitError(
                "Достигнуто ограничение частоты или квоты.",
                request_id=error.request_id,
            ) from error
        except openai.APITimeoutError as error:  # Если возникла ошибка openai.APITimeoutError
            raise LLMTimeoutError("Провайдер не ответил за отведенное время.") from error
        except openai.APIConnectionError as error:  # Если возникла ошибка openai.APIConnectionError
            raise LLMConnectionError("Не удалось соединиться с провайдером.") from error
        except openai.APIResponseValidationError as error:  # Если возникла ошибка openai.APIResponseValidationError
            raise LLMProviderError(
                "Провайдер вернул ответ неожиданного формата."
            ) from error
        except openai.APIStatusError as error:  # Если возникла ошибка openai.APIStatusError
            if error.status_code == 402:  # Если статус ошибки равен 402
                raise LLMBalanceError(
                    "Недостаточно средств на балансе ProxyAPI.",
                    request_id=error.request_id,
                ) from error
            raise LLMProviderError(
                f"Провайдер вернул HTTP {error.status_code}.",
                request_id=error.request_id,
            ) from error
        except openai.APIError as error:  # Если возникла ошибка openai.APIError
            raise LLMProviderError(
                "SDK сообщил о неизвестной ошибке провайдера."
            ) from error

    def _generate_once(self, messages: list[Message]) -> LLMResult:
        response = self._client.chat.completions.create(
            model=self._settings.model,
            messages=messages,
            temperature=self._settings.temperature,
            max_completion_tokens=self._settings.max_output_tokens,
        )  # Получаем данные ответа от модели

        if not response.choices:  # Если список ответов модели пуст
            raise LLMProviderError("Провайдер вернул ответ без вариантов продолжения.")
        choice = response.choices[0]  # Выбираем первый ответ модели из списка ответов
        usage = response.usage  # Получаем  данные о потраченных моделью токенах

        return LLMResult(
            text=choice.message.content,  # Текстовый ответ модели
            model=response.model,  # Тип модели
            finish_reason=choice.finish_reason,  # Причина завершения
            prompt_tokens=usage.prompt_tokens if usage is not None else None,  # Потраченные входные токены
            completion_tokens=usage.completion_tokens if usage is not None else None,  # Потраченные выходные токены
            total_tokens=usage.total_tokens if usage is not None else None,  # Общее кол-во потраченных токенов
            response_id=response.id,  # ID ответа модели
        )  # Возращаем результат в виде экземпляря класса LLMResult

    def close(self) -> None:
        self._client.close()  # Закрываем сеанс клиента модели

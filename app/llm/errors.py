class LLMClientError(RuntimeError):
    def __init__(self, message: str, request_id: str | None = None) -> None:
        super().__init__(message)
        self.request_id = request_id  # Сохраняем ID ответа модели

    def __str__(self) -> str:
        message = super().__str__()
        if self.request_id is None:  # Если ID ответа модели равен None
            return message  # Возвращаем только текст ошибки
        return f"{message} ID запроса: {self.request_id}"  # Возвращаем только текст ошибки и ID ответа модели


class LLMAccessError(LLMClientError):
    pass


class LLMBalanceError(LLMClientError):
    pass


class LLMRequestError(LLMClientError):
    pass


class LLMRateLimitError(LLMClientError):
    pass


class LLMTimeoutError(LLMClientError):
    pass


class LLMConnectionError(LLMClientError):
    pass


class LLMProviderError(LLMClientError):
    pass

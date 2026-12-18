from app.prompts.support_chat.registry import (
    get_support_chat_prompt,
    list_support_chat_versions,
)

SUPPORT_CHAT_PROMPT = get_support_chat_prompt()  # Записываем в переменную необходимую версию (в данном случае по умолчанию) версию промпта

__all__ = [
    "SUPPORT_CHAT_PROMPT",
    "get_support_chat_prompt",
    "list_support_chat_versions",
]

from app.prompts.template import (
    PromptTemplate,
    PromptTemplateError,
)
from app.prompts.support_summary.v1_0_0 import (
    SUPPORT_SUMMARY_PROMPT_V1_0_0,
)
from app.prompts.support_summary.v1_1_0 import (
    SUPPORT_SUMMARY_PROMPT_V1_1_0,
)


ACTIVE_SUPPORT_SUMMARY_VERSION = "1.1.0"  # Текущая версия промпта (версия по умолчанию)


_SUPPORT_SUMMARY_PROMPTS: dict[str, PromptTemplate] = {
    SUPPORT_SUMMARY_PROMPT_V1_0_0.version: SUPPORT_SUMMARY_PROMPT_V1_0_0,
    SUPPORT_SUMMARY_PROMPT_V1_1_0.version: SUPPORT_SUMMARY_PROMPT_V1_1_0,
}  # Словарь с номером версии (ключ) и классом PromptTemplate (значение)


def get_support_summary_prompt(
    version: str | None = None,
) -> PromptTemplate:
    selected_version = (
        ACTIVE_SUPPORT_SUMMARY_VERSION
        if version is None
        else version.strip()
    )  # Выбираем версию пропта, если версия не указана, то берем версию по умолчанию (активную)

    try:
        return _SUPPORT_SUMMARY_PROMPTS[selected_version]  # Из словаря возвращаем нужный класс PromptTemplate соответсвующих необходимой версии промпта
    except KeyError as error:  # Если в словаре нет такого ключа (версии нужного промпта)
        available = ", ".join(_SUPPORT_SUMMARY_PROMPTS)  # Создаем список доступных ключей (версий)
        raise PromptTemplateError(
            f"Неизвестная версия support_summary: "
            f"{selected_version}. "
            f"Доступны: {available}."
        ) from error  # Выбрасваем ошибку о неизвестной версии промпта и списком доступных ключей (версий)


def list_support_summary_versions() -> tuple[str, ...]:
    return tuple(_SUPPORT_SUMMARY_PROMPTS)  # Возвращаем все версии промптов на текущий момент (ключ - версия промпта, значение - класс PromptTemplate)
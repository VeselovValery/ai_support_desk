from dataclasses import dataclass
from string import Template


class PromptTemplateError(ValueError):
    pass


@dataclass(frozen=True)
class PromptTemplate:
    prompt_id: str
    version: str
    body: str
    required_variables: frozenset[str]
    optional_variables: frozenset[str] = frozenset()

    def __post_init__(self) -> None:  # Проверяется при инициализации обекта класса
        if not self.prompt_id.strip():  # Если идентификатор промпта пустой
            raise PromptTemplateError("Идентификатор промпта не должен быть пустым.")
        if not self.version.strip():  # Если версия промпта пустой
            raise PromptTemplateError("Версия промпта не должна быть пустой.")

        duplicated = self.required_variables & self.optional_variables  # Ищем одинаковые переменные в обоих списках переменных
        if duplicated:  # Если есть дубликаты
            names = ", ".join(sorted(duplicated))  # Находим имена переменных дубликатов
            raise PromptTemplateError(
                f"Переменные одновременно обязательные "
                f"и необязательные: {names}."
            )

        template = Template(self.body)  # Создаем объект класса Template
        if not template.is_valid():  # Проверям текст шаблона промпта на содержание корректных переменных
            raise PromptTemplateError("Текст содержит некорректную переменную шаблона.")

        placeholders = frozenset(template.get_identifiers())  # Получаем множество переменных, которые содержаться в тексте шалблона промпта
        declared = self.required_variables | self.optional_variables  # Обединяем два списка переменных и делаем один общий список
        if placeholders != declared:  # Если общий список переменных не равен полученному множеству переменных из текста
            expected = ", ".join(sorted(declared)) or "нет"  # Строка переменных полученных при создании обекта класса
            actual = ", ".join(sorted(placeholders)) or "нет"  # Строка переменных которые содержаться в тексте
            raise PromptTemplateError(
                "Переменные body не совпадают с объявленными. "
                f"Объявлены: {expected}. Найдены: {actual}."
            )

    def render(self, **variables: str) -> str:
        provided = frozenset(variables)  # Получаем множетсво всех аргументов переданных в функцию
        missing = self.required_variables - provided  # Получаем множетсво обязательных переменных шаблона, которые не переданы в функцию
        if missing:  # Если в этом множетсве есть элементы
            names = ", ".join(sorted(missing))  # Делаем строку из названий недостающих обязательных переменных шаблона
            raise PromptTemplateError(f"Не переданы обязательные переменные: {names}.")

        allowed = self.required_variables | self.optional_variables  # Обединяем множетсов обязательных и опциональных переменных шаблона
        unexpected = provided - allowed  # Получаем множество излишне переданных переменных шаблона
        if unexpected:  # Если в этом множестве есть элементы
            names = ", ".join(sorted(unexpected))  # Делаем строку из названий излишне переданных переменных шаблона
            raise PromptTemplateError(f"Переданы неизвестные переменные: {names}.")

        invalid = sorted(
            name
            for name, value in variables.items()
            if not isinstance(value, str)
        )  # Проверяем что значения аргументов переданных в функцию является строкой (делаем список)
        if invalid:  # Если в этом списке есть элементы
            names = ", ".join(invalid)  # Делаем строку из названий аргументов функции, значения которых не является строкой
            raise PromptTemplateError(f"Значения должны быть строками: {names}.")

        values = {name: "" for name in self.optional_variables}  # Делаем словарь с пустыми значениями опциональных переменных шаблона
        values.update(variables)  # Обновляем словарь недостающими значениями из аргументов переданных функции

        return Template(self.body).substitute(values).strip()  # Возвращаем шаблон промпта с подставленными переменными



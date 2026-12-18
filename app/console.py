from app.support_service import SupportService, SupportServiceError, SupportSummary


def print_usage(result: SupportSummary) -> None:  # Функция, которая распечатывает данные по используемым токенам
    if result.total_tokens is None:  # Если модель не вернула данные по токенам
        print("Провайдер не вернул статистику токенов.")
        return

    print(f"Входные токены: {result.prompt_tokens}")
    print(f"Выходные токены: {result.completion_tokens}")
    print(f"Всего токенов: {result.total_tokens}")


def run_console(service: SupportService, app_env: str, configured_model: str) -> None:  # Функция вывода данных ответа модели
    print(f"Окружение: {app_env}")
    print(f"Настроенная модель: {configured_model}")

    user_text = input("Введите текст обращения: ")  # Получение сообщения от пользователя

    try:
        result = service.summarize(user_text)  # Получение данных от модели через экземпляр класса SupportService
    except SupportServiceError as error:
        print(f"Не удалось создать резюме: {error}")
        return

    print("\nРезюме обращения:")
    print(result.text)
    print("\nМетрики запроса:")
    print(f"Промпт: {result.prompt_id}@{result.prompt_version}")
    print(f"Модель ответа: {result.model}")
    print(f"Время ответа: {result.elapsed_seconds:.2f} с")
    print_usage(result)
    print(f"ID ответа: {result.response_id}")

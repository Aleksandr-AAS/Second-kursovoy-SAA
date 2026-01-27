import requests


def test_hh_connection():
    """Тестирование подключения к HH API"""

    # Варианты заголовков (попробуйте разные)
    headers_list = [
        {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        },
        {
            "User-Agent": "MyJobBot/1.0 (myemail@example.com)",
            "Accept": "application/json",
            "HH-User-Agent": "MyApp/1.0 (contact@example.com)",
        },
    ]

    params = {"text": "Python", "area": 113, "per_page": 1, "page": 0}

    successful_connection = False
    working_headers = None

    for i, headers in enumerate(headers_list, 1):
        try:
            response = requests.get(
                "https://api.hh.ru/vacancies",
                headers=headers,
                params=params,
                timeout=10,
            )

            if response.status_code == 200:
                data = response.json()
                # Проверяем, что ответ содержит ожидаемые данные
                assert "found" in data, "Ответ API не содержит ключ 'found'"
                assert isinstance(
                    data["found"], int
                ), "Ключ 'found' должен быть целым числом"

                # Если нужны дополнительные проверки
                if data.get("items"):
                    assert "name" in data["items"][0], "Вакансия не содержит названия"

                successful_connection = True
                working_headers = headers
                print(
                    f" Тест {i} прошел успешно! Найдено вакансий: {data.get('found', 0)}"
                )
                break  # Останавливаем тестирование при первом успехе
            else:
                print(f"  Тест {i}: Ошибка {response.status_code}")

        except requests.exceptions.Timeout:
            print(f"  Тест {i}: Таймаут подключения")
        except requests.exceptions.ConnectionError:
            print(f"  Тест {i}: Ошибка подключения")
        except Exception as e:
            print(f"  Тест {i}: Исключение - {e}")

    # Основной assert теста
    assert (
        successful_connection
    ), "Не удалось установить соединение с HH API ни с одним набором заголовков"

    # Дополнительная информация (опционально)
    if working_headers:
        print(f"\n Успешные заголовки: {working_headers}")


if __name__ == "__main__":
    working_headers = test_hh_connection()
    if working_headers:
        print("\n Рабочие заголовки найдены!")
        print("Используйте их в своем коде.")
    else:
        print("\n Не удалось подключиться ни с одними заголовками.")
        print("Попробуйте:")
        print("1. Отключить VPN/прокси")
        print("2. Проверить интернет-соединение")
        print("3. Подождать некоторое время")

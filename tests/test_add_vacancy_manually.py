import pytest
from unittest.mock import MagicMock
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def test_add_single_vacancy_manually_success(mock_user_input, mock_print):
    """Тест успешного добавления вакансии"""
    # Настраиваем входные данные
    input_values = [
        "test_id_123",  # ID вакансии
        "Python Developer",  # Название вакансии
        "TechCorp",  # Компания
        "100000",  # Зарплата от
        "150000",  # Зарплата до
        "RUB",  # Валюта
        "1-3 года",  # Опыт
        "Москва",  # Город
        "Разработка на Python",  # Описание
        "https://example.com",  # Ссылка
    ]

    # Создаем моки
    mock_file_handler = MagicMock()
    mock_file_handler.add_vacancy.return_value = True

    mock_vacancy = MagicMock()
    mock_vacancy.name = "Python Developer"
    mock_vacancy.average_salary = 125000
    mock_vacancy.salary_currency = "RUB"
    mock_vacancy.to_dict.return_value = {"name": "Python Developer"}

    # Патчим импорты в модуле support_func
    with mock_user_input(input_values), pytest.MonkeyPatch.context() as mp:
        mp.setattr("supp_func.support_func.DataFileHandler", lambda: mock_file_handler)
        mp.setattr("supp_func.support_func.Vacancy", lambda **kwargs: mock_vacancy)

        # Импортируем и вызываем функцию
        from supp_func.support_func import add_single_vacancy_manually

        add_single_vacancy_manually()

    # Проверяем вызовы
    mock_file_handler.add_vacancy.assert_called_once()

    # Проверяем вывод успешного сообщения
    success_message = False
    for call_args in mock_print.call_args_list:
        args = call_args[0]
        if args and len(args) > 0:
            if "успешно добавлена" in str(args[0]):
                success_message = True
                break

    assert success_message, "Должно выводиться сообщение об успешном добавлении"


def test_add_single_vacancy_manually_without_salary(mock_user_input, mock_print):
    """Тест добавления вакансии без зарплаты"""
    input_values = [
        "test_id_456",
        "Intern",
        "Startup",
        "",  # Зарплата от (пусто)
        "",  # Зарплата до (пусто)
        "RUB",  # Валюта
        "Без опыта",
        "Удаленно",
        "Стажировка",
        "",  # Ссылка (пусто)
    ]

    mock_file_handler = MagicMock()
    mock_file_handler.add_vacancy.return_value = True

    mock_vacancy = MagicMock()
    mock_vacancy.name = "Intern"
    mock_vacancy.average_salary = 0
    mock_vacancy.salary_currency = "RUB"
    mock_vacancy.to_dict.return_value = {"name": "Intern"}

    with mock_user_input(input_values), pytest.MonkeyPatch.context() as mp:
        mp.setattr("supp_func.support_func.DataFileHandler", lambda: mock_file_handler)
        mp.setattr("supp_func.support_func.Vacancy", lambda **kwargs: mock_vacancy)

        from supp_func.support_func import add_single_vacancy_manually

        add_single_vacancy_manually()

    # Проверяем, что функция не упала с ошибкой при пустых зарплатах
    mock_file_handler.add_vacancy.assert_called_once()


def test_add_single_vacancy_manually_invalid_salary(mock_user_input, mock_print):
    """Тест с некорректным вводом зарплаты (не число)"""
    input_values = [
        "test_id_789",
        "Test Job",
        "Test Company",
        "не число",  # Неправильная зарплата
        "150000",
        "RUB",
        "1-3 года",
        "Москва",
        "Описание",
        "https://example.com",
    ]

    mock_file_handler = MagicMock()

    with mock_user_input(input_values), pytest.MonkeyPatch.context() as mp:
        mp.setattr("supp_func.support_func.DataFileHandler", lambda: mock_file_handler)

        from supp_func.support_func import add_single_vacancy_manually

        add_single_vacancy_manually()

    # Проверяем вывод ошибки валидации
    error_message = False
    for call_args in mock_print.call_args_list:
        args = call_args[0]
        if args and len(args) > 0:
            if "Ошибка валидации" in str(args[0]):
                error_message = True
                break

    assert error_message, "Должно выводиться сообщение об ошибке валидации"
    assert (
        not mock_file_handler.add_vacancy.called
    ), "При ошибке не должно вызываться add_vacancy"


def test_add_single_vacancy_manually_duplicate(mock_user_input, mock_print):
    """Тест при попытке добавить дубликат"""
    input_values = [
        "test_id_999",
        "Duplicate Job",
        "Test Company",
        "100000",
        "150000",
        "RUB",
        "1-3 года",
        "Москва",
        "Описание",
        "https://example.com",
    ]

    mock_file_handler = MagicMock()
    mock_file_handler.add_vacancy.return_value = False  # Симуляция дубликата

    mock_vacancy = MagicMock()
    mock_vacancy.name = "Duplicate Job"
    mock_vacancy.average_salary = 125000
    mock_vacancy.salary_currency = "RUB"
    mock_vacancy.to_dict.return_value = {"name": "Duplicate Job"}

    with mock_user_input(input_values), pytest.MonkeyPatch.context() as mp:
        mp.setattr("supp_func.support_func.DataFileHandler", lambda: mock_file_handler)
        mp.setattr("supp_func.support_func.Vacancy", lambda **kwargs: mock_vacancy)

        from supp_func.support_func import add_single_vacancy_manually

        add_single_vacancy_manually()

    # Проверяем вывод сообщения о дубликате
    duplicate_message = False
    for call_args in mock_print.call_args_list:
        args = call_args[0]
        if args and len(args) > 0:
            if (
                "Не удалось добавить" in str(args[0])
                and "дубликат" in str(args[0]).lower()
            ):
                duplicate_message = True
                break

    assert (
        duplicate_message
    ), "Должно выводиться сообщение о неудачном добавлении (дубликат)"
    mock_file_handler.add_vacancy.assert_called_once()


def test_add_single_vacancy_manually_empty_required_fields(mock_user_input, mock_print):
    """Тест с пустыми обязательными полями (должны использоваться значения по умолчанию)"""
    input_values = [
        "test_id_111",
        "Test Job",  # Обязательное поле
        "Test Company",  # Обязательное поле
        "",  # Зарплата от (пусто)
        "",  # Зарплата до (пусто)
        "",  # Валюта (должно стать RUB)
        "",  # Опыт (должно стать "Не указан")
        "",  # Город (должно стать "Не указан")
        "",  # Описание (должно стать "Описание отсутствует")
        "",  # Ссылка (должно стать None)
    ]

    mock_file_handler = MagicMock()
    mock_file_handler.add_vacancy.return_value = True

    captured_kwargs = {}

    def create_vacancy(**kwargs):
        captured_kwargs.update(kwargs)
        mock_vacancy = MagicMock()
        mock_vacancy.name = kwargs.get("name", "")
        mock_vacancy.to_dict.return_value = kwargs
        return mock_vacancy

    with mock_user_input(input_values), pytest.MonkeyPatch.context() as mp:
        mp.setattr("supp_func.support_func.DataFileHandler", lambda: mock_file_handler)
        mp.setattr("supp_func.support_func.Vacancy", create_vacancy)

        from supp_func.support_func import add_single_vacancy_manually

        add_single_vacancy_manually()

    # Проверяем значения по умолчанию
    assert captured_kwargs.get("salary_currency") == "RUB"
    assert captured_kwargs.get("experience") == "Не указан"
    assert captured_kwargs.get("area") == "Не указан"
    assert captured_kwargs.get("description") == "Описание отсутствует"
    assert captured_kwargs.get("url") is None

    mock_file_handler.add_vacancy.assert_called_once()

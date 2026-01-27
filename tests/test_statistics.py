from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def test_statistics_empty_database(mock_dependencies):
    """Тест статистики с пустой базой"""
    mock_file_handler, mock_vacancy_manager = mock_dependencies

    # Настраиваем
    mock_file_handler.get_vacancies.return_value = []
    mock_vacancy_manager.__len__.return_value = 0

    from supp_func.support_func import show_vacancy_statistics

    with patch("builtins.print") as mock_print:
        show_vacancy_statistics()

        # Проверяем вывод
        empty_message_printed = False
        for call_args in mock_print.call_args_list:
            args = call_args[0]
            if args and "База данных пуста" in str(args[0]):
                empty_message_printed = True
                break

        assert empty_message_printed, "Должно выводиться сообщение о пустой базе"


def test_statistics_with_vacancies(mock_dependencies):
    """Тест статистики с вакансиями"""
    mock_file_handler, mock_vacancy_manager = mock_dependencies

    # Настраиваем данные
    mock_file_handler.get_vacancies.return_value = [
        {"name": "Python Dev", "salary_from": 100000},
        {"name": "Java Dev", "salary_from": 90000},
    ]

    mock_vacancy_manager.__len__.return_value = 2
    mock_vacancy_manager.get_statistics.return_value = {
        "total": 2,
        "with_salary": 2,
        "companies": 2,
        "avg_salary": 95000,
        "max_salary": 100000,
        "min_salary": 90000,
    }

    # Создаем мок вакансии для топа
    vacancy_mock = MagicMock()
    vacancy_mock.name = "Python Dev"
    vacancy_mock.company = "Test Corp"
    vacancy_mock.average_salary = 100000

    mock_vacancy_manager.get_top_n_by_salary.return_value = [vacancy_mock]

    from supp_func.support_func import show_vacancy_statistics

    with patch("builtins.print"):
        show_vacancy_statistics()

        # Проверяем вызовы
        mock_file_handler.get_vacancies.assert_called_once()
        mock_vacancy_manager.add_vacancies_from_dicts.assert_called_once()
        mock_vacancy_manager.get_statistics.assert_called_once()
        mock_vacancy_manager.get_top_n_by_salary.assert_called_once_with(3)

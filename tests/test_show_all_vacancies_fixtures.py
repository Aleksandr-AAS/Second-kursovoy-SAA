from unittest.mock import MagicMock


def test_show_all_vacancies_with_fixtures(patched_support_func, mock_print):
    """Тест показа вакансий с использованием фикстур"""
    mock_file_handler, mock_vacancy_manager = patched_support_func

    # Настраиваем вакансии
    vacancy1 = MagicMock()
    vacancy1.name = "Test Job 1"
    vacancy1.company = "Company A"
    vacancy1.salary_info = "100 000 RUB"
    vacancy1.experience = "1 год"
    vacancy1.area = "Москва"
    vacancy1.url = "http://test1.com"
    vacancy1.published_at = "2024-01-10"

    vacancy2 = MagicMock()
    vacancy2.name = "Test Job 2"
    vacancy2.company = "Company B"
    vacancy2.salary_info = "80 000 RUB"
    vacancy2.experience = "Без опыта"
    vacancy2.area = "СПб"
    vacancy2.url = None
    vacancy2.published_at = ""

    # Настраиваем возвращаемые значения
    mock_file_handler.get_vacancies.return_value = [{"test": "data"}]
    mock_vacancy_manager.__len__.return_value = 2
    mock_vacancy_manager.vacancies = [vacancy1, vacancy2]

    # Импортируем и вызываем функцию
    from supp_func.support_func import show_all_vacancies

    show_all_vacancies()

    # Проверяем вывод заголовка
    header_found = False
    total_found = False

    for call_args in mock_print.call_args_list:
        args = call_args[0]
        if args:
            output = str(args[0])
            if "ВСЕ ВАКАНСИИ В БАЗЕ" in output:
                header_found = True
            if "Всего вакансий:" in output and "2" in output:
                total_found = True

    assert header_found, "Должен выводиться заголовок"
    assert total_found, "Должно выводиться общее количество вакансий"

    # Проверяем вызовы методов
    mock_file_handler.get_vacancies.assert_called_once()
    mock_vacancy_manager.add_vacancies_from_dicts.assert_called_once()


def test_show_all_vacancies_basic(patched_support_func, mock_print):
    """Базовый тест функции show_all_vacancies"""
    mock_file_handler, mock_vacancy_manager = patched_support_func

    # Создаем 5 вакансий
    vacancies = []
    for i in range(5):
        vacancy = MagicMock()
        vacancy.name = f"Job {i + 1}"
        vacancy.company = f"Company {i + 1}"
        vacancy.salary_info = "100000 RUB"
        vacancy.experience = "1 год"
        vacancy.area = "Москва"
        vacancy.url = f"http://job{i + 1}.com"
        vacancy.published_at = f"2024-01-{10 + i}"
        vacancies.append(vacancy)

    # Настраиваем
    mock_file_handler.get_vacancies.return_value = [{"test": "data"}]
    mock_vacancy_manager.__len__.return_value = 5
    mock_vacancy_manager.vacancies = vacancies

    # Импортируем и вызываем
    from supp_func.support_func import show_all_vacancies

    show_all_vacancies()

    # Собираем весь вывод
    all_output = []
    for call_args in mock_print.call_args_list:
        if call_args[0]:
            all_output.append(str(call_args[0][0]))

    full_output = "\n".join(all_output)

    # Базовые проверки (без учета точного порядка)
    assert "ВСЕ ВАКАНСИИ В БАЗЕ" in full_output, "Должен быть заголовок"
    assert "Всего вакансий:" in full_output, "Должно быть общее количество"

    # Проверяем, что все вакансии выведены (независимо от порядка)
    for i in range(1, 6):
        assert f"Job {i}" in full_output, f"Должна выводиться вакансия Job {i}"
        assert f"Company {i}" in full_output, f"Должна выводиться компания Company {i}"

    # Проверяем наличие нумерации (должны быть числа от 1 до 5 с точкой)
    has_numbering = False
    for line in all_output:
        if any(f"{i}." in line for i in range(1, 6)):
            has_numbering = True
            break

    assert has_numbering, "Должна быть нумерация вакансий"

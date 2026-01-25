"""
Тесты для класса DataFileHandler
"""

import pytest
import json
from unittest.mock import patch
import sys
import os as os_module

sys.path.insert(
    0,
    os_module.path.abspath(os_module.path.join(os_module.path.dirname(__file__), "..")),
)
# ===========================================
# ТЕСТЫ ИНИЦИАЛИЗАЦИИ
# ===========================================


def test_data_handler_initialization(data_handler):
    """Тест инициализации DataFileHandler"""
    assert data_handler.filename == "test_vacancies"
    assert hasattr(data_handler, "data_dir")

    # Проверяем, что файлы созданы
    json_path = os_module.path.join(data_handler.data_dir, "test_vacancies.json")
    excel_path = os_module.path.join(data_handler.data_dir, "test_vacancies.xlsx")

    assert os_module.path.exists(json_path)
    assert os_module.path.exists(excel_path)

    # Проверяем, что JSON файл пустой
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert data == []


def test_data_handler_init_files_creates_directory(data_handler, temp_data_dir):
    """Тест, что _init_files создает директорию"""
    # Директория должна существовать
    assert os_module.path.exists(temp_data_dir)

    # Файлы должны быть созданы
    json_file = os_module.path.join(temp_data_dir, "test_vacancies.json")
    excel_file = os_module.path.join(temp_data_dir, "test_vacancies.xlsx")

    assert os_module.path.exists(json_file)
    assert os_module.path.exists(excel_file)


def test_data_handler_property_filename(data_handler):
    """Тест свойства filename (только для чтения)"""
    assert data_handler.filename == "test_vacancies"

    # Попытка изменить должно вызывать ошибку
    with pytest.raises(AttributeError):
        data_handler.filename = "new_name"


# ===========================================
# ТЕСТЫ ДОБАВЛЕНИЯ ВАКАНСИЙ
# ===========================================


def test_add_vacancy_success(data_handler, sample_vacancy):
    """Тест успешного добавления вакансии"""
    with patch("builtins.print") as mock_print:
        result = data_handler.add_vacancy(sample_vacancy)

    assert result is True

    # Проверяем, что вакансия добавлена
    vacancies = data_handler.get_vacancies()
    assert len(vacancies) == 1
    assert vacancies[0]["id"] == "test_id_123"
    assert vacancies[0]["name"] == "Python Developer"

    # Проверяем вывод
    assert any("добавлена" in str(call[0][0]) for call in mock_print.call_args_list)


def test_add_vacancy_duplicate(data_handler, sample_vacancy):
    """Тест добавления дубликата вакансии"""
    # Первое добавление
    data_handler.add_vacancy(sample_vacancy)

    # Второе добавление той же вакансии
    with patch("builtins.print") as mock_print:
        result = data_handler.add_vacancy(sample_vacancy)

    assert result is False

    # Должна быть только одна вакансия
    vacancies = data_handler.get_vacancies()
    assert len(vacancies) == 1

    # Проверяем вывод об ошибке
    assert any(
        "уже существует" in str(call[0][0]) for call in mock_print.call_args_list
    )


def test_add_vacancy_empty(data_handler):
    """Тест добавления пустой вакансии"""
    with patch("builtins.print") as mock_print:
        result = data_handler.add_vacancy({})

    assert result is False
    assert any("Нет данных" in str(call[0][0]) for call in mock_print.call_args_list)


def test_add_vacancy_no_id(data_handler):
    """Тест добавления вакансии без ID"""
    vacancy_without_id = {"name": "Test", "company": "Test Corp"}

    with patch("builtins.print") as mock_print:
        result = data_handler.add_vacancy(vacancy_without_id)

    assert result is False
    assert any(
        "не содержит ID" in str(call[0][0]) for call in mock_print.call_args_list
    )


def test_add_vacancies_success(data_handler, sample_vacancies):
    """Тест успешного добавления нескольких вакансий"""
    with patch("builtins.print") as mock_print:
        data_handler.add_vacancies(sample_vacancies)

    # Проверяем, что все вакансии добавлены
    vacancies = data_handler.get_vacancies()
    assert len(vacancies) == 3

    # Проверяем вывод
    assert any(
        "Добавлено 3 новых вакансий" in str(call[0][0])
        for call in mock_print.call_args_list
    )


def test_add_vacancies_duplicates(data_handler, sample_vacancies):
    """Тест добавления вакансий с дубликатами"""
    # Добавляем вакансии первый раз
    data_handler.add_vacancies(sample_vacancies)

    # Пытаемся добавить те же вакансии еще раз
    with patch("builtins.print") as mock_print:
        data_handler.add_vacancies(sample_vacancies)

    # Должно быть только 3 вакансии (без дубликатов)
    vacancies = data_handler.get_vacancies()
    assert len(vacancies) == 3

    # Проверяем вывод о дубликатах
    assert any(
        "Нет новых вакансий" in str(call[0][0]) for call in mock_print.call_args_list
    )


def test_add_vacancies_empty(data_handler):
    """Тест добавления пустого списка вакансий"""
    with patch("builtins.print") as mock_print:
        data_handler.add_vacancies([])

    assert any("Нет данных" in str(call[0][0]) for call in mock_print.call_args_list)


# ===========================================
# ТЕСТЫ ПОЛУЧЕНИЯ ВАКАНСИЙ
# ===========================================


def test_get_vacancies_empty(data_handler):
    """Тест получения вакансий из пустой базы"""
    vacancies = data_handler.get_vacancies()
    assert vacancies == []


def test_get_vacancies_with_data(data_handler, sample_vacancies):
    """Тест получения всех вакансий"""
    data_handler.add_vacancies(sample_vacancies)
    vacancies = data_handler.get_vacancies()

    assert len(vacancies) == 3
    assert vacancies[0]["id"] == "1"
    assert vacancies[1]["id"] == "2"
    assert vacancies[2]["id"] == "3"


def test_get_vacancies_with_keyword_filter(data_handler, sample_vacancies):
    """Тест фильтрации по ключевому слову"""
    data_handler.add_vacancies(sample_vacancies)

    # Фильтр по "Python"
    python_vacancies = data_handler.get_vacancies(keyword="Python")
    assert len(python_vacancies) == 1
    assert python_vacancies[0]["name"] == "Python Developer"

    # Фильтр по "Developer"
    dev_vacancies = data_handler.get_vacancies(keyword="Developer")
    assert len(dev_vacancies) == 2

    # Фильтр по компании
    company_vacancies = data_handler.get_vacancies(company="Company")
    assert len(company_vacancies) == 2


def test_get_vacancies_with_experience_filter(data_handler):
    """Тест фильтрации по опыту"""
    vacancies = [
        {"id": "1", "name": "Junior", "experience": "Нет опыта"},
        {"id": "2", "name": "Middle", "experience": "1-3 года"},
        {"id": "3", "name": "Senior", "experience": "Более 6 лет"},
    ]

    data_handler.add_vacancies(vacancies)

    exp_vacancies = data_handler.get_vacancies(experience="опыта")
    assert len(exp_vacancies) == 1
    assert exp_vacancies[0]["name"] == "Junior"


def test_get_vacancy_by_id(data_handler, sample_vacancies):
    """Тест получения вакансии по ID"""
    data_handler.add_vacancies(sample_vacancies)

    vacancy = data_handler.get_vacancy_by_id("2")
    assert vacancy is not None
    assert vacancy["name"] == "Java Developer"
    assert vacancy["company"] == "Company B"

    # Несуществующий ID
    not_found = data_handler.get_vacancy_by_id("999")
    assert not_found is None


# ===========================================
# ТЕСТЫ УДАЛЕНИЯ ВАКАНСИЙ
# ===========================================


def test_remove_vacancy_success(data_handler, sample_vacancies):
    """Тест успешного удаления вакансии"""
    data_handler.add_vacancies(sample_vacancies)

    with patch("builtins.print") as mock_print:
        result = data_handler.remove_vacancy("2")

    assert result is True

    # Проверяем, что вакансия удалена
    vacancies = data_handler.get_vacancies()
    assert len(vacancies) == 2
    assert all(v["id"] != "2" for v in vacancies)

    # Проверяем вывод
    assert any("удалена" in str(call[0][0]) for call in mock_print.call_args_list)


def test_remove_vacancy_not_found(data_handler, sample_vacancies):
    """Тест удаления несуществующей вакансии"""
    data_handler.add_vacancies(sample_vacancies)

    with patch("builtins.print") as mock_print:
        result = data_handler.remove_vacancy("999")

    assert result is False

    # Все вакансии должны остаться
    vacancies = data_handler.get_vacancies()
    assert len(vacancies) == 3

    # Проверяем вывод об ошибке
    assert any("не найдена" in str(call[0][0]) for call in mock_print.call_args_list)


# ===========================================
# ТЕСТЫ СТАТИСТИКИ
# ===========================================


def test_get_stats_empty(data_handler):
    """Тест статистики пустой базы"""
    stats = data_handler.get_stats()

    assert stats["total"] == 0
    assert stats["with_salary"] == 0
    assert stats["companies"] == 0
    assert stats["avg_salary"] == 0


def test_get_stats_with_data(data_handler, sample_vacancies):
    """Тест статистики с данными"""
    data_handler.add_vacancies(sample_vacancies)
    stats = data_handler.get_stats()

    assert stats["total"] == 3
    assert stats["with_salary"] == 2  # Только Python и Java Developer имеют зарплату
    assert stats["companies"] == 3  # Company A, Company B, Startup
    assert stats["avg_salary"] == pytest.approx(115000)  # (100+150+90+120)/4 = 115000


def test_get_stats_partial_salary(data_handler):
    """Тест статистики с частичными данными о зарплате"""
    vacancies = [
        {"id": "1", "salary_from": 100000, "salary_to": None},
        {"id": "2", "salary_from": None, "salary_to": 120000},
        {"id": "3", "salary_from": None, "salary_to": None},
    ]

    data_handler.add_vacancies(vacancies)
    stats = data_handler.get_stats()

    assert stats["total"] == 3
    assert stats["with_salary"] == 2  # ID 1 и 2 имеют хотя бы одну часть зарплаты
    assert stats["avg_salary"] == pytest.approx(110000)  # (100000 + 120000) / 2


# ===========================================
# ТЕСТЫ ЭКСПОРТА
# ===========================================


def test_save_to_json(data_handler, sample_vacancies, temp_data_dir):
    """Тест экспорта в JSON"""
    data_handler.add_vacancies(sample_vacancies)

    with patch("builtins.print"):
        filepath = data_handler.save_to_json(sample_vacancies, "export_test")

    # Проверяем, что файл создан
    assert os_module.path.exists(filepath)
    assert filepath.endswith(".json")

    # Проверяем содержимое
    with open(filepath, "r", encoding="utf-8") as f:
        exported_data = json.load(f)

    assert len(exported_data) == 3
    assert exported_data[0]["id"] == "1"


# ===========================================
# ТЕСТЫ ОЧИСТКИ
# ===========================================


def test_clear_all(data_handler, sample_vacancies):
    """Тест очистки всех данных"""
    data_handler.add_vacancies(sample_vacancies)

    # Проверяем, что данные есть
    vacancies_before = data_handler.get_vacancies()
    assert len(vacancies_before) == 3

    # Очищаем
    with patch("builtins.print") as mock_print:
        data_handler.clear_all()

    # Проверяем, что данные удалены
    vacancies_after = data_handler.get_vacancies()
    assert len(vacancies_after) == 0

    # Проверяем вывод
    assert any("очищены" in str(call[0][0]) for call in mock_print.call_args_list)


# ===========================================
# ТЕСТЫ УДАЛЕНИЯ ДУБЛИКАТОВ
# ===========================================


def test_remove_duplicates(data_handler):
    """Тест удаления дубликатов"""

    # Создаем данные с дубликатами
    data_with_duplicates = [
        {"id": "1", "name": "Job 1"},
        {"id": "1", "name": "Job 1 Duplicate"},  # Дубликат по ID
        {"id": "2", "name": "Job 2"},
        {"id": "3", "name": "Job 3"},
        {"id": "3", "name": "Job 3 Duplicate"},  # Дубликат по ID
    ]

    # Вызываем приватный метод через отражение
    unique_data = data_handler._remove_duplicates(data_with_duplicates)

    # Проверяем, что дубликаты удалены
    assert len(unique_data) == 3
    assert len([d for d in unique_data if d["id"] == "1"]) == 1
    assert len([d for d in unique_data if d["id"] == "2"]) == 1
    assert len([d for d in unique_data if d["id"] == "3"]) == 1


# ===========================================
# ТЕСТЫ ЗАГРУЗКИ И СОХРАНЕНИЯ
# ===========================================


def test_load_json_empty(data_handler):
    """Тест загрузки пустого JSON"""
    data = data_handler._load_json()
    assert data == []


def test_save_and_load_json(data_handler):
    """Тест сохранения и загрузки JSON"""
    test_data = [{"id": "1", "name": "Test"}]
    data_handler._save_json(test_data)

    loaded_data = data_handler._load_json()
    assert loaded_data == test_data


def test_load_excel_empty(data_handler):
    """Тест загрузки пустого Excel"""
    data = data_handler._load_excel()
    assert data == []


# ===========================================
# ТЕСТЫ НАСЛЕДОВАНИЯ ОТ АБСТРАКТНОГО КЛАССА
# ===========================================


def test_inherits_from_file_saver(data_handler):
    """Тест, что DataFileHandler наследуется от FileSaver"""
    from storage_file.sf_abc import FileSaver

    assert isinstance(data_handler, FileSaver)


def test_implements_required_methods(data_handler):
    """Тест, что класс реализует все абстрактные методы"""
    assert hasattr(data_handler, "add_vacancy")
    assert hasattr(data_handler, "add_vacancies")
    assert hasattr(data_handler, "get_vacancies")
    assert hasattr(data_handler, "remove_vacancy")
    assert hasattr(data_handler, "save_to_json")
    assert hasattr(data_handler, "save_to_excel")
    assert hasattr(data_handler, "clear_all")

    assert callable(data_handler.add_vacancy)
    assert callable(data_handler.add_vacancies)
    assert callable(data_handler.get_vacancies)

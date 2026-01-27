from pathlib import Path
import tempfile
import pytest
from unittest.mock import MagicMock, patch
import sys
import os
import os as os_module

# Добавляем корневую директорию проекта в sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture
def mock_dependencies():
    """Фикстура для моков зависимостей"""
    with (
        patch("supp_func.support_func.DataFileHandler") as mock_data_handler,
        patch("supp_func.support_func.VacancyManager") as mock_vacancy_manager,
    ):
        mock_file_handler = MagicMock()
        mock_vacancy_manager_instance = MagicMock()

        mock_data_handler.return_value = mock_file_handler
        mock_vacancy_manager.return_value = mock_vacancy_manager_instance

        yield mock_file_handler, mock_vacancy_manager_instance


@pytest.fixture
def patched_support_func():
    """Фикстура с патчами для модуля support_func"""
    with (
        patch("supp_func.support_func.DataFileHandler") as mock_data_handler,
        patch("supp_func.support_func.VacancyManager") as mock_vacancy_manager,
    ):
        # Создаем моки
        mock_file_handler = MagicMock()
        mock_vacancy_manager_instance = MagicMock()

        # Настраиваем
        mock_file_handler.get_vacancies.return_value = []
        mock_vacancy_manager_instance.__len__.return_value = 0

        # Привязываем моки к классам
        mock_data_handler.return_value = mock_file_handler
        mock_vacancy_manager.return_value = mock_vacancy_manager_instance

        yield mock_file_handler, mock_vacancy_manager_instance


@pytest.fixture
def mock_user_input():
    """Фикстура для мокирования пользовательского ввода"""

    def _mock_input(values):
        """Создает мок для input с заданными значениями"""
        values_iter = iter(values)

        def input_mock(prompt=""):
            try:
                return next(values_iter)
            except StopIteration:
                return ""

        return patch("builtins.input", side_effect=input_mock)

    return _mock_input


@pytest.fixture
def mock_print():
    """Фикстура для мокирования вывода в консоль"""
    with patch("builtins.print") as mock_print:
        yield mock_print


@pytest.fixture
def hh_api_instance():
    """Фикстура для создания экземпляра HeadHunterAPI"""
    from src.hh_api import HeadHunterAPI

    return HeadHunterAPI()


@pytest.fixture
def mock_session():
    """Фикстура для мока сессии requests"""
    with patch("src.hh_api.requests.Session") as mock_session_class:
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        yield mock_session


@pytest.fixture
def sample_raw_vacancy():
    """Фикстура с сырыми данными вакансии из API"""
    return {
        "id": "test_id_123",
        "name": "Python Developer",
        "alternate_url": "https://hh.ru/vacancy/123",
        "employer": {"name": "TechCorp", "alternate_url": "https://hh.ru/employer/456"},
        "salary": {"from": 100000, "to": 150000, "currency": "RUB", "gross": True},
        "experience": {"name": "1-3 года"},
        "employment": {"name": "Полная занятость"},
        "schedule": {"name": "Полный день"},
        "description": "<p>Разработка <strong>Python</strong> приложений</p>",
        "snippet": {"requirement": "Знание Python"},
        "area": {"name": "Москва"},
        "published_at": "2024-01-15T10:30:00+0300",
    }


@pytest.fixture
def sample_api_response():
    """Фикстура с ответом API hh.ru"""
    return {
        "items": [
            {
                "id": "1",
                "name": "Python Developer",
                "salary": {"from": 100000, "to": 150000, "currency": "RUB"},
            },
            {
                "id": "2",
                "name": "Java Developer",
                "salary": {"from": 90000, "to": 120000, "currency": "RUB"},
            },
        ],
        "found": 2,
        "pages": 1,
        "page": 0,
        "per_page": 100,
    }


@pytest.fixture
def temp_data_dir():
    """Фикстура для создания временной директории данных"""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield temp_dir


@pytest.fixture
def data_handler(temp_data_dir):
    """Фикстура для создания DataFileHandler с временной директорией"""
    from storage_file.sf_work import DataFileHandler

    # Подменяем data_dir на временную директорию
    handler = DataFileHandler("test_vacancies")

    # Используем monkeypatch для изменения data_dir
    import pytest as pytest_module

    with pytest_module.MonkeyPatch.context() as mp:
        mp.setattr(handler, "data_dir", temp_data_dir)

        # Пересчитываем пути к файлам
        mp.setattr(
            handler,
            "_DataFileHandler__json_filepath",
            os_module.path.join(temp_data_dir, "test_vacancies.json"),
        )
        mp.setattr(
            handler,
            "_DataFileHandler__excel_filepath",
            os_module.path.join(temp_data_dir, "test_vacancies.xlsx"),
        )

        # Переинициализируем файлы
        handler._init_files()

        yield handler


@pytest.fixture
def sample_vacancy():
    """Фикстура с тестовой вакансией"""
    return {
        "id": "test_id_123",
        "name": "Python Developer",
        "company": "TechCorp",
        "salary_from": 100000,
        "salary_to": 150000,
        "salary_currency": "RUB",
        "experience": "1-3 года",
        "area": "Москва",
    }


@pytest.fixture
def sample_vacancies():
    """Фикстура с тестовыми вакансиями"""
    return [
        {
            "id": "1",
            "name": "Python Developer",
            "company": "Company A",
            "salary_from": 100000,
            "salary_to": 150000,
        },
        {
            "id": "2",
            "name": "Java Developer",
            "company": "Company B",
            "salary_from": 90000,
            "salary_to": 120000,
        },
        {
            "id": "3",
            "name": "Intern",
            "company": "Startup",
            "salary_from": None,
            "salary_to": None,
        },
    ]

import json
import sys
import os
from unittest.mock import Mock, patch
from src.hh_api import HeadHunterAPI

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


# ===========================================
# ТЕСТЫ ИНИЦИАЛИЗАЦИИ И БАЗОВЫХ МЕТОДОВ
# ===========================================


def test_hh_api_initialization(hh_api_instance):
    """Тест инициализации класса HeadHunterAPI"""
    assert hh_api_instance.base_url == "https://api.hh.ru"
    assert hh_api_instance.connected is False
    assert hasattr(hh_api_instance, "session")


def test_connect_success(mock_session):
    """Тест успешного подключения к API"""
    from src.hh_api import HeadHunterAPI

    # Настраиваем мок ответа
    mock_response = Mock()
    mock_response.status_code = 200
    mock_session.get.return_value = mock_response

    api = HeadHunterAPI()
    api.session = mock_session

    result = api.connect()

    assert result is True
    assert api.connected is True
    mock_session.get.assert_called_once_with("https://api.hh.ru/", timeout=10)


def test_connect_failure_status_code(mock_session):
    """Тест неудачного подключения (неверный статус-код)"""
    # Мокаем ответ с ошибкой
    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.text = "Internal Server Error"

    # Мокаем json метод, если он вызывается в методе connect
    mock_response.json.side_effect = ValueError("Invalid JSON")

    mock_session.get.return_value = mock_response

    api = HeadHunterAPI()
    api.session = mock_session

    # Вызываем метод connect
    result = api.connect()

    # Проверяем результат
    assert result is False, "Метод connect должен возвращать False при ошибке 500"
    assert api.connected is False, "Флаг connected должен быть False"

    # Проверяем, что запрос был выполнен с правильными параметрами
    mock_session.get.assert_called_once_with("https://api.hh.ru/", timeout=10)


# ===========================================
# ТЕСТЫ ПОЛУЧЕНИЯ ВАКАНСИЙ
# ===========================================


def test_get_vacancies_success(mock_session, sample_api_response):
    """Тест успешного получения вакансий"""
    from src.hh_api import HeadHunterAPI

    # Настраиваем моки
    mock_connect = Mock(return_value=True)
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = sample_api_response
    mock_session.get.return_value = mock_response

    api = HeadHunterAPI()
    api.session = mock_session
    api.connect = mock_connect

    with patch("builtins.print"):
        vacancies = api.get_vacancies("Python разработчик", per_page=50, area=1)

    assert len(vacancies) == 2
    assert vacancies[0]["name"] == "Python Developer"
    assert vacancies[1]["name"] == "Java Developer"

    # Проверяем параметры запроса
    mock_session.get.assert_called_once()
    call_args = mock_session.get.call_args
    assert call_args[0][0] == "https://api.hh.ru/vacancies"
    assert call_args[1]["params"]["text"] == "Python разработчик"
    assert call_args[1]["params"]["area"] == 1
    assert call_args[1]["params"]["per_page"] == 50


def test_get_vacancies_connect_failure(mock_session):
    """Тест получения вакансий при неудачном подключении"""
    from src.hh_api import HeadHunterAPI

    mock_connect = Mock(return_value=False)

    api = HeadHunterAPI()
    api.session = mock_session
    api.connect = mock_connect

    with patch("builtins.print"):
        vacancies = api.get_vacancies("Python")

    assert vacancies == []
    mock_connect.assert_called_once()


def test_get_vacancies_api_error(mock_session):
    """Тест получения вакансий при ошибке API"""
    # Мокаем connect метод
    mock_connect = Mock(return_value=True)

    # Мокаем ответ с ошибкой 500
    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.ok = False
    mock_response.text = "Internal Server Error"

    # Мокаем json() метод с исключением (если он будет вызван)
    mock_response.json.side_effect = ValueError("Invalid JSON response")

    # Настраиваем mock сессии
    mock_session.get.return_value = mock_response

    # Создаем экземпляр API
    api = HeadHunterAPI()
    api.session = mock_session
    api.connect = mock_connect

    # Патчим print для захвата вывода
    with patch("builtins.print") as mock_print:
        vacancies = api.get_vacancies("Python")

    # Проверяем результат
    assert vacancies == [], "При ошибке API должен возвращаться пустой список"

    # Проверяем, что connect был вызван
    mock_connect.assert_called_once_with()

    # Проверяем, что был выполнен запрос с правильными параметрами
    mock_session.get.assert_called_once()

    # Проверяем аргументы вызова get
    call_args = mock_session.get.call_args
    args, kwargs = call_args

    # Проверяем URL
    assert args[0] == "https://api.hh.ru/vacancies"

    # Проверяем параметры запроса
    assert kwargs["params"]["text"] == "Python"
    assert kwargs["params"]["area"] == 113  # или другой код региона по умолчанию
    assert kwargs["params"]["per_page"] == 100  # или другое значение по умолчанию

    # Проверяем, что был вызван print с сообщением об ошибке (если это ожидается)
    error_printed = any(
        "500" in str(call)
        or "ошибка" in str(call).lower()
        or "error" in str(call).lower()
        for call in mock_print.call_args_list
    )
    assert error_printed, "Должно быть выведено сообщение об ошибке"


def test_get_vacancies_json_decode_error(mock_session):
    """Тест получения вакансий при ошибке парсинга JSON"""
    from src.hh_api import HeadHunterAPI

    mock_connect = Mock(return_value=True)
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.side_effect = json.JSONDecodeError("Error", "doc", 0)
    mock_session.get.return_value = mock_response

    api = HeadHunterAPI()
    api.session = mock_session
    api.connect = mock_connect

    with patch("builtins.print"):
        vacancies = api.get_vacancies("Python")

    assert vacancies == []
    mock_session.get.assert_called_once()


def test_get_vacancies_with_salary_filter(mock_session, sample_api_response):
    """Тест получения вакансий с фильтром по зарплате"""
    from src.hh_api import HeadHunterAPI

    mock_connect = Mock(return_value=True)
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = sample_api_response
    mock_session.get.return_value = mock_response

    api = HeadHunterAPI()
    api.session = mock_session
    api.connect = mock_connect

    with patch("builtins.print"):
        vacancies = api.get_vacancies("Python", salary=100000, only_with_salary=True)

    # Проверяем параметры запроса с зарплатой
    call_args = mock_session.get.call_args
    assert call_args[1]["params"]["salary"] == 100000
    assert call_args[1]["params"]["only_with_salary"] is True


# ===========================================
# ТЕСТЫ ПАРСИНГА ВАКАНСИЙ
# ===========================================


def test_parse_vacancies(hh_api_instance, sample_raw_vacancy):
    """Тест парсинга сырых данных вакансий"""
    raw_vacancies = [sample_raw_vacancy]
    parsed = hh_api_instance._parse_vacancies(raw_vacancies)

    assert len(parsed) == 1
    vacancy = parsed[0]

    # Проверяем основные поля
    assert vacancy["id"] == "test_id_123"
    assert vacancy["name"] == "Python Developer"
    assert vacancy["url"] == "https://hh.ru/vacancy/123"
    assert vacancy["company"] == "TechCorp"

    # Проверяем зарплату
    assert vacancy["salary_from"] == 100000
    assert vacancy["salary_to"] == 150000
    assert vacancy["salary_currency"] == "RUB"
    assert vacancy["salary_gross"] is True

    # Проверяем опыт и местоположение
    assert vacancy["experience"] == "1-3 года"
    assert vacancy["area"] == "Москва"

    # Проверяем, что HTML очищен
    assert "<" not in vacancy["description"]
    assert "strong" not in vacancy["description"]
    assert vacancy["description"] == "Разработка Python приложений"

    # Проверяем дату публикации
    assert "2024-01-15" in vacancy["published_at"]


# ===========================================
# ТЕСТЫ ПАРСИНГА ЗАРПЛАТЫ
# ===========================================


def test_parse_salary(hh_api_instance):
    """Тест парсинга данных о зарплате"""
    salary_data = {"from": 100000, "to": 150000, "currency": "RUB", "gross": True}

    result = hh_api_instance._parse_salary(salary_data)

    assert result["from"] == 100000
    assert result["to"] == 150000
    assert result["currency"] == "RUB"
    assert result["gross"] is True


def test_parse_salary_empty(hh_api_instance):
    """Тест парсинга пустых данных о зарплате"""
    result = hh_api_instance._parse_salary(None)
    assert result == {}

    result = hh_api_instance._parse_salary({})
    assert result == {}


def test_parse_salary_partial_data(hh_api_instance):
    """Тест парсинга частичных данных о зарплате"""
    salary_data = {"from": 100000}
    result = hh_api_instance._parse_salary(salary_data)

    assert result["from"] == 100000
    assert result["to"] is None
    assert result["currency"] is None
    assert result["gross"] is None


# ===========================================
# ТЕСТЫ ОЧИСТКИ HTML
# ===========================================


def test_clean_html(hh_api_instance):
    """Тест очистки HTML тегов"""
    html_text = "<p>Hello <strong>World</strong>!</p>"
    cleaned = hh_api_instance._clean_html(html_text)

    assert cleaned == "Hello World!"
    assert "<" not in cleaned
    assert ">" not in cleaned
    assert "strong" not in cleaned


def test_clean_html_empty(hh_api_instance):
    """Тест очистки пустого текста"""
    assert hh_api_instance._clean_html("") == ""
    assert hh_api_instance._clean_html(None) == ""


def test_clean_html_with_multiple_spaces(hh_api_instance):
    """Тест удаления лишних пробелов"""
    html_text = "Hello    World   !"
    cleaned = hh_api_instance._clean_html(html_text)

    assert cleaned == "Hello World !"


# ===========================================
# ТЕСТЫ НАСЛЕДОВАНИЯ ОТ АБСТРАКТНОГО КЛАССА
# ===========================================


def test_inherits_from_job_api(hh_api_instance):
    """Тест, что HeadHunterAPI наследуется от JobAPI"""
    from src.hh_abc import JobAPI

    assert isinstance(hh_api_instance, JobAPI)


def test_implements_required_methods(hh_api_instance):
    """Тест, что класс реализует все абстрактные методы"""
    assert hasattr(hh_api_instance, "connect")
    assert hasattr(hh_api_instance, "get_vacancies")
    assert callable(hh_api_instance.connect)
    assert callable(hh_api_instance.get_vacancies)

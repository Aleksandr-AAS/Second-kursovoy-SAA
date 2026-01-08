import requests
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
import re
from src.hh_abc import JobAPI


class HeadHunterAPI(JobAPI):
    """Класс для работы с API HeadHunter"""

    def __init__(self):
        self.base_url = "https://api.hh.ru"
        self.session = requests.Session()
        self.connected = False

    def connect(self) -> bool:
        """
        Подключение к API hh.ru с проверкой статус-кода
        Returns:
            bool: True если подключение успешно (статус-код 200), False в противном случае
        """
        try:
            response = self.session.get(f"{self.base_url}/", timeout=10)

            # Явная проверка статус-кода
            if response.status_code == 200:
                self.connected = True
                # print("✅ Успешно подключено к API hh.ru")
                return True
            else:
                print(f"Ошибка подключения к API hh.ru. Статус-код: {response.status_code}")
                self.connected = False
                return False

        except requests.RequestException as e:
            print(f" Ошибка подключения к API hh.ru: {e}")
            self.connected = False
            return False

    def get_vacancies(self, search_query: str, **kwargs) -> List[Dict[str, Any]]:
        """
        Получение вакансий с hh.ru по поисковому запросу

        Args:
            search_query: Поисковый запрос (вводится пользователем)
            **kwargs: Дополнительные параметры:
                - area: Регион (по умолчанию 113 - Россия)
                - per_page: Количество вакансий на странице (по умолчанию 100)
                - page: Номер страницы (по умолчанию 0)
                - only_with_salary: Только с указанием зарплаты (по умолчанию False)
                - salary: Минимальная зарплата

        Returns:
            List[Dict[str, Any]]: Список вакансий
        """
        # Вызываем метод подключения перед отправкой запроса
        if not self.connect():
            print(" Не удалось подключиться к API hh.ru")
            return []

        # Параметры запроса
        params = {
            'text': search_query,
            'area': kwargs.get('area', 113),  # 113 - Россия
            'per_page': kwargs.get('per_page', 100),
            'page': kwargs.get('page', 0),
            'only_with_salary': kwargs.get('only_with_salary', False),
            'locale': 'RU',
            'host': 'hh.ru'
        }

        # Добавляем параметр зарплаты, если указан
        if kwargs.get('salary'):
            params['salary'] = kwargs.get('salary')

        try:
            response = self.session.get(
                f"{self.base_url}/vacancies",
                params=params,
                headers={'User-Agent': 'Mozilla/5.0'},
                timeout=15
            )

            # Проверяем статус-код ответа
            if response.status_code != 200:
                print(f" Ошибка при получении вакансий. Статус-код: {response.status_code}")
                return []

            data = response.json()

            # Преобразуем вакансии в удобный формат
            vacancies = self._parse_vacancies(data.get('items', []))

            print(f" Получено {len(vacancies)} вакансий по запросу '{search_query}'")
            return vacancies

        except requests.RequestException as e:
            print(f" Ошибка при получении вакансий: {e}")
            return []
        except json.JSONDecodeError as e:
            print(f" Ошибка при обработке JSON: {e}")
            return []

    def _parse_vacancies(self, raw_vacancies: List[Dict]) -> List[Dict[str, Any]]:
        """
        Преобразование сырых данных вакансий в структурированный формат

        Args:
            raw_vacancies: Сырые данные вакансий из API

        Returns:
            List[Dict[str, Any]]: Структурированные данные вакансий
        """
        parsed_vacancies = []

        for vacancy in raw_vacancies:
            # Обработка зарплаты
            salary = self._parse_salary(vacancy.get('salary'))

            # Обработка даты публикации
            published_at = vacancy.get('published_at', '')
            if published_at:
                try:
                    published_at = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                    published_at = published_at.strftime("%Y-%m-%d %H:%M:%S")
                except (ValueError, AttributeError):
                    published_at = ''

            # Создание структурированной вакансии
            parsed_vacancy = {
                'id': vacancy.get('id'),
                'name': vacancy.get('name', ''),
                'url': vacancy.get('alternate_url', ''),
                'company': vacancy.get('employer', {}).get('name', ''),
                'company_url': vacancy.get('employer', {}).get('alternate_url', ''),
                'salary_from': salary.get('from'),
                'salary_to': salary.get('to'),
                'salary_currency': salary.get('currency'),
                'salary_gross': salary.get('gross'),
                'experience': vacancy.get('experience', {}).get('name', ''),
                'employment': vacancy.get('employment', {}).get('name', ''),
                'schedule': vacancy.get('schedule', {}).get('name', ''),
                'description': self._clean_html(vacancy.get('description', '')),
                'snippet': vacancy.get('snippet', {}),
                'area': vacancy.get('area', {}).get('name', ''),
                'published_at': published_at
            }

            # Удаляем None значения для чистоты JSON
            parsed_vacancy = {k: v for k, v in parsed_vacancy.items() if v is not None}
            parsed_vacancies.append(parsed_vacancy)

        return parsed_vacancies

    def _parse_salary(self, salary_data: Optional[Dict]) -> Dict[str, Any]:
        """Парсинг данных о зарплате"""
        if not salary_data:
            return {}

        return {
            'from': salary_data.get('from'),
            'to': salary_data.get('to'),
            'currency': salary_data.get('currency'),
            'gross': salary_data.get('gross')
        }

    def _clean_html(self, text: str) -> str:
        """Очистка HTML тегов из текста"""
        if not text:
            return ''

        # Удаляем HTML теги
        clean = re.sub('<[^<]+?>', '', text)
        # Заменяем HTML сущности
        clean = clean.replace('&nbsp;', ' ').replace('&quot;', '"').replace('&amp;', '&')
        # Удаляем лишние пробелы
        clean = ' '.join(clean.split())
        return clean
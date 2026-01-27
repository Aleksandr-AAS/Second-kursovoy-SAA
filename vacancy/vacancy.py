import re
from typing import Any, Dict, Optional
from datetime import datetime
from vacancy.vacancy_abc import VacancyBase


class Vacancy(VacancyBase):
    """Класс для представления вакансии"""

    __slots__ = (
        "_id",
        "_name",
        "_salary_from",
        "_salary_to",
        "_salary_currency",
        "_company",
        "_url",
        "_experience",
        "_description",
        "_area",
        "_published_at",
    )

    def __init__(self, **kwargs):
        """
        Инициализация вакансии с валидацией

        Args:
            **kwargs: Параметры вакансии:
                - id: ID вакансии (обязательно)
                - name: Название вакансии (обязательно)
                - salary_from: Зарплата от
                - salary_to: Зарплата до
                - salary_currency: Валюта зарплаты
                - company: Название компании (обязательно)
                - url: Ссылка на вакансию
                - experience: Требуемый опыт
                - description: Описание вакансии
                - area: Город/регион
                - published_at: Дата публикации
        """
        # Валидация обязательных полей
        self._id = self.__validate_id(kwargs.get("id"))
        self._name = self.__validate_name(kwargs.get("name"))
        self._company = self.__validate_company(kwargs.get("company"))

        # Валидация необязательных полей
        self._salary_from = self.__validate_salary(kwargs.get("salary_from"))
        self._salary_to = self.__validate_salary(kwargs.get("salary_to"))
        self._salary_currency = self.__validate_currency(kwargs.get("salary_currency"))

        self._url = self.__validate_url(kwargs.get("url"))
        self._experience = self.__validate_experience(kwargs.get("experience"))
        self._description = self.__validate_description(kwargs.get("description"))
        self._area = self.__validate_area(kwargs.get("area"))
        self._published_at = self.__validate_date(kwargs.get("published_at"))

    # ============ ПРИВАТНЫЕ МЕТОДЫ ВАЛИДАЦИИ ============

    def __validate_id(self, value: Any) -> str:
        """Валидация ID вакансии"""
        if not value:
            raise ValueError("ID вакансии не может быть пустым")

        value_str = str(value).strip()
        if not value_str:
            raise ValueError("ID вакансии не может быть пустой строкой")

        return value_str

    def __validate_name(self, value: Any) -> str:
        """Валидация названия вакансии"""
        if not value:
            raise ValueError("Название вакансии не может быть пустым")

        value_str = str(value).strip()
        if len(value_str) < 2:
            raise ValueError("Название вакансии должно содержать минимум 2 символа")

        return value_str

    def __validate_company(self, value: Any) -> str:
        """Валидация названия компании"""
        if not value:
            raise ValueError("Название компании не может быть пустым")

        value_str = str(value).strip()
        if len(value_str) < 2:
            raise ValueError("Название компании должно содержать минимум 2 символа")

        return value_str

    def __validate_salary(self, value: Any) -> Optional[int]:
        """Валидация зарплаты"""
        if value is None:
            return None

        try:
            salary = int(value)
            if salary < 0:
                raise ValueError("Зарплата не может быть отрицательной")
            return salary
        except (ValueError, TypeError):
            raise ValueError("Зарплата должна быть целым числом")

    def __validate_currency(self, value: Any) -> str:
        """Валидация валюты"""
        if not value:
            return "RUB"

        value_str = str(value).strip().upper()
        valid_currencies = ["RUB", "USD", "EUR", "KZT", "BYN"]

        return value_str if value_str in valid_currencies else "RUB"

    def __validate_url(self, value: Any) -> Optional[str]:
        """Валидация URL"""
        if not value:
            return None

        value_str = str(value).strip()
        url_pattern = re.compile(
            r"^(https?://)"  # Протокол
            r"([a-zA-Z0-9.-]+)"  # Домен
            r"(\.[a-zA-Z]{2,})"  # Домен верхнего уровня
            r"(/.*)?$"  # Путь
        )

        if url_pattern.match(value_str):
            return value_str
        else:
            raise ValueError("Некорректный URL")

    def __validate_experience(self, value: Any) -> str:
        """Валидация опыта работы"""
        if not value:
            return "Не указан"

        value_str = str(value).strip()
        return value_str if value_str else "Не указан"

    def __validate_description(self, value: Any) -> str:
        """Валидация описания"""
        if not value:
            return "Описание отсутствует"

        value_str = str(value).strip()
        if len(value_str) > 10000:
            value_str = value_str[:10000] + "..."

        return value_str

    def __validate_area(self, value: Any) -> str:
        """Валидация региона"""
        if not value:
            return "Не указан"

        value_str = str(value).strip()
        return value_str if value_str else "Не указан"

    def __validate_date(self, value: Any) -> Optional[str]:
        """Валидация даты"""
        if not value:
            return None

        try:
            # Пробуем распарсить дату в различных форматах
            if isinstance(value, str):
                # Убираем временную зону, если есть
                value = value.replace("Z", "+00:00")

                # Пробуем разные форматы дат
                formats = [
                    "%Y-%m-%dT%H:%M:%S%z",
                    "%Y-%m-%d %H:%M:%S",
                    "%Y-%m-%d",
                    "%d.%m.%Y %H:%M:%S",
                    "%d.%m.%Y",
                ]

                for fmt in formats:
                    try:
                        dt = datetime.strptime(value, fmt)
                        return dt.strftime("%Y-%m-%d %H:%M:%S")
                    except ValueError:
                        continue

                raise ValueError(f"Некорректный формат даты: {value}")
            else:
                return str(value)
        except Exception:
            return None

    # ============ СВОЙСТВА (GETTERS) ============

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def salary_from(self) -> Optional[int]:
        return self._salary_from

    @property
    def salary_to(self) -> Optional[int]:
        return self._salary_to

    @property
    def salary_currency(self) -> str:
        return self._salary_currency

    @property
    def company(self) -> str:
        return self._company

    @property
    def url(self) -> Optional[str]:
        return self._url

    @property
    def experience(self) -> str:
        return self._experience

    @property
    def description(self) -> str:
        return self._description

    @property
    def area(self) -> str:
        return self._area

    @property
    def published_at(self) -> Optional[str]:
        return self._published_at

    @property
    def average_salary(self) -> float:
        """
        Расчет средней зарплаты

        Returns:
            float: Средняя зарплата (среднее между from и to)
                  Если указана только одна граница - используется она
                  Если зарплата не указана - возвращается 0
        """
        if self._salary_from is not None and self._salary_to is not None:
            return (self._salary_from + self._salary_to) / 2
        elif self._salary_from is not None:
            return float(self._salary_from)
        elif self._salary_to is not None:
            return float(self._salary_to)
        else:
            return 0.0

    # ============ МАГИЧЕСКИЕ МЕТОДЫ ============

    def __str__(self) -> str:
        """Строковое представление для пользователя"""
        salary_info = self.__get_salary_info()

        lines = [
            f"Вакансия: {self._name}",
            f"Компания: {self._company}",
            f"Зарплата: {salary_info}",
            f"Опыт: {self._experience}",
            f"Город: {self._area}",
        ]

        if self._url:
            lines.append(f"Ссылка: {self._url}")

        if self._published_at:
            lines.append(f"Опубликована: {self._published_at}")

        return "\n".join(lines)

    def __repr__(self) -> str:
        """Техническое представление"""
        return (
            f"Vacancy(id='{self._id}', name='{self._name}', "
            f"company='{self._company}', salary={self.__get_salary_info()})"
        )

    def __lt__(self, other: Any) -> bool:
        """Меньше (<) по средней зарплате"""
        if not isinstance(other, Vacancy):
            raise TypeError(f"Нельзя сравнить Vacancy с {type(other).__name__}")
        return self.average_salary < other.average_salary

    def __le__(self, other: Any) -> bool:
        """Меньше или равно (<=) по средней зарплате"""
        if not isinstance(other, Vacancy):
            raise TypeError(f"Нельзя сравнить Vacancy с {type(other).__name__}")
        return self.average_salary <= other.average_salary

    def __eq__(self, other: Any) -> bool:
        """Равно (==) по ID вакансии"""
        if not isinstance(other, Vacancy):
            return False
        return self._id == other._id

    def __ne__(self, other: Any) -> bool:
        """Не равно (!=) по ID вакансии"""
        if not isinstance(other, Vacancy):
            return True
        return self._id != other._id

    def __gt__(self, other: Any) -> bool:
        """Больше (>) по средней зарплате"""
        if not isinstance(other, Vacancy):
            raise TypeError(f"Нельзя сравнить Vacancy с {type(other).__name__}")
        return self.average_salary > other.average_salary

    def __ge__(self, other: Any) -> bool:
        """Больше или равно (>=) по средней зарплате"""
        if not isinstance(other, Vacancy):
            raise TypeError(f"Нельзя сравнить Vacancy с {type(other).__name__}")
        return self.average_salary >= other.average_salary

    # ============ ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ============
    @property
    def salary_info(self) -> str:
        """Свойство для получения информации о зарплате"""
        return self.__get_salary_info()

    def __get_salary_info(self) -> str:
        """Получение строки с информацией о зарплате"""
        if self._salary_from is not None and self._salary_to is not None:
            return (
                f"{self._salary_from:,} - {self._salary_to:,} {self._salary_currency}"
            )
        elif self._salary_from is not None:
            return f"от {self._salary_from:,} {self._salary_currency}"
        elif self._salary_to is not None:
            return f"до {self._salary_to:,} {self._salary_currency}"
        else:
            return "не указана"

    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для сохранения"""
        return {
            "id": self._id,
            "name": self._name,
            "salary_from": self._salary_from,
            "salary_to": self._salary_to,
            "salary_currency": self._salary_currency,
            "company": self._company,
            "url": self._url,
            "experience": self._experience,
            "description": self._description,
            "area": self._area,
            "published_at": self._published_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Vacancy":
        """Создание вакансии из словаря"""
        return cls(**data)

    def has_salary(self) -> bool:
        """Проверка, указана ли зарплата"""
        return self._salary_from is not None or self._salary_to is not None

    def matches_keyword(self, keyword: str) -> bool:
        """Проверка соответствия ключевому слову"""
        keyword_lower = keyword.lower()

        fields_to_check = [self._name, self._company, self._description, self._area]

        return any(
            keyword_lower in str(field).lower() for field in fields_to_check if field
        )

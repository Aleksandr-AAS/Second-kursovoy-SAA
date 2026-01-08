from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class VacancyBase(ABC):
    """Абстрактный базовый класс для работы с вакансиями"""

    @abstractmethod
    def __init__(self, **kwargs):
        """Инициализация вакансии"""
        pass

    @abstractmethod
    def __str__(self) -> str:
        """Строковое представление вакансии"""
        pass

    @abstractmethod
    def __repr__(self) -> str:
        """Техническое строковое представление"""
        pass

    @abstractmethod
    def __lt__(self, other: Any) -> bool:
        """Меньше (<) по средней зарплате"""
        pass

    @abstractmethod
    def __le__(self, other: Any) -> bool:
        """Меньше или равно (<=) по средней зарплате"""
        pass

    @abstractmethod
    def __eq__(self, other: Any) -> bool:
        """Равно (==) по ID вакансии"""
        pass

    @abstractmethod
    def __ne__(self, other: Any) -> bool:
        """Не равно (!=) по ID вакансии"""
        pass

    @abstractmethod
    def __gt__(self, other: Any) -> bool:
        """Больше (>) по средней зарплате"""
        pass

    @abstractmethod
    def __ge__(self, other: Any) -> bool:
        """Больше или равно (>=) по средней зарплате"""
        pass

    @property
    @abstractmethod
    def average_salary(self) -> float:
        """Средняя зарплата вакансии"""
        pass

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для сохранения"""
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VacancyBase':
        """Создание вакансии из словаря"""
        pass
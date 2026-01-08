import abc
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any, Optional

from abc import ABC, abstractmethod
from typing import List, Dict, Any


class FileSaver(ABC):
    """Абстрактный класс для работы с файлами"""

    @abstractmethod
    def add_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """Добавление вакансий в файл"""
        pass

    @abstractmethod
    def get_vacancies(self, **filters) -> List[Dict[str, Any]]:
        """Получение вакансий из файла"""
        pass

    @abstractmethod
    def remove_vacancy(self, vacancy_id: str) -> bool:
        """Удаление вакансии по ID"""
        pass

    @abstractmethod
    def save_to_json(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """Сохранение данных в JSON файл"""
        pass

    @abstractmethod
    def save_to_excel(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """Сохранение данных в Excel файл"""
        pass
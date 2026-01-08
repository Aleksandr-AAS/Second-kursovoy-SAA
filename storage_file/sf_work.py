import json
import pandas as pd
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from storage_file.sf_abc import FileSaver


class DataFileHandler(FileSaver):
    """Класс для работы с файлами (JSON и Excel)"""

    def __init__(self, filename: str = "vacancies"):
        """
        Инициализация обработчика файлов

        Args:
            filename: Имя файла (без расширения)
        """
        self.__filename = filename  # Приватный атрибут
        self.data_dir = "data"

        # Полные пути к файлам
        self.__json_filepath = os.path.join(self.data_dir, f"{self.__filename}.json")
        self.__excel_filepath = os.path.join(self.data_dir, f"{self.__filename}.xlsx")

        # Создаем файлы, если они не существуют
        self._init_files()

    def _init_files(self) -> None:
        """Инициализация файлов (создание пустых, если не существуют)"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

        # Создаем пустой JSON файл, если не существует
        if not os.path.exists(self.__json_filepath):
            with open(self.__json_filepath, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)

        # Создаем пустой Excel файл, если не существует
        if not os.path.exists(self.__excel_filepath):
            df = pd.DataFrame()
            df.to_excel(self.__excel_filepath, index=False, engine='openpyxl')

    def _load_json(self) -> List[Dict[str, Any]]:
        """Загрузка данных из JSON файла"""
        try:
            with open(self.__json_filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_json(self, data: List[Dict[str, Any]]) -> None:
        """Сохранение данных в JSON файл"""
        with open(self.__json_filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    def _load_excel(self) -> List[Dict[str, Any]]:
        """Загрузка данных из Excel файла"""
        try:
            if os.path.exists(self.__excel_filepath):
                df = pd.read_excel(self.__excel_filepath, engine='openpyxl')
                return df.replace({pd.NaT: None, pd.NaN: None}).to_dict('records')
            return []
        except Exception:
            return []

    def _save_excel(self, data: List[Dict[str, Any]]) -> None:
        """Сохранение данных в Excel файл"""
        if data:
            df = pd.DataFrame(data)
            # Убеждаемся, что все значения строковые для корректного сохранения
            for col in df.columns:
                df[col] = df[col].astype(str).replace({'nan': '', 'None': ''})
            df.to_excel(self.__excel_filepath, index=False, engine='openpyxl')
        else:
            # Создаем пустой DataFrame с правильными колонками
            df = pd.DataFrame()
            df.to_excel(self.__excel_filepath, index=False, engine='openpyxl')

    def _remove_duplicates(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Удаление дубликатов вакансий по ID"""
        seen_ids = set()
        unique_data = []

        for item in data:
            vacancy_id = item.get('id')
            if vacancy_id and vacancy_id not in seen_ids:
                seen_ids.add(vacancy_id)
                unique_data.append(item)

        return unique_data

    def add_vacancy(self, vacancy: Dict[str, Any]) -> bool:
        """
        Добавление одной вакансии в файлы (без дубликатов)

        Args:
            vacancy: Словарь с данными вакансии

        Returns:
            bool: True если вакансия добавлена, False если дубликат
        """
        if not vacancy:
            print("⚠️ Нет данных для добавления")
            return False

        vacancy_id = vacancy.get('id')
        if not vacancy_id:
            print("❌ Вакансия не содержит ID")
            return False

        # Загружаем существующие данные
        existing_data = self._load_json()

        # Проверяем на дубликат
        for existing_vacancy in existing_data:
            if existing_vacancy.get('id') == vacancy_id:
                print(f"⚠️ Вакансия с ID {vacancy_id} уже существует")
                return False

        # Добавляем новую вакансию
        existing_data.append(vacancy)

        # Сохраняем в JSON
        self._save_json(existing_data)

        # Обновляем Excel файл
        self._update_excel_from_json()

        print(f"✅ Вакансия '{vacancy.get('name', 'Без названия')}' добавлена")
        return True

    def _update_excel_from_json(self) -> None:
        """Обновление Excel файла на основе данных из JSON"""
        json_data = self._load_json()
        self._save_excel(json_data)

    def add_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """
        Добавление вакансий в файлы (без дубликатов)

        Args:
            vacancies: Список словарей с данными вакансий
        """
        if not vacancies:
            print("⚠️ Нет данных для добавления")
            return

        # Загружаем существующие данные
        existing_json_data = self._load_json()

        # Собираем ID существующих вакансий
        existing_ids = {v.get('id') for v in existing_json_data if v.get('id')}

        # Фильтруем новые вакансии (без дубликатов)
        new_vacancies = []
        for vacancy in vacancies:
            vacancy_id = vacancy.get('id')
            if vacancy_id and vacancy_id not in existing_ids:
                new_vacancies.append(vacancy)
                existing_ids.add(vacancy_id)

        if not new_vacancies:
            print("⚠️ Нет новых вакансий для добавления (все дубликаты)")
            return

        # Добавляем новые вакансии
        updated_data = existing_json_data + new_vacancies

        # Сохраняем в JSON
        self._save_json(updated_data)

        # Обновляем Excel файл
        self._update_excel_from_json()

        print(f"✅ Добавлено {len(new_vacancies)} новых вакансий")
        print(f"📁 Всего в базе: {len(updated_data)} вакансий")

    def get_vacancies(self, **filters) -> List[Dict[str, Any]]:
        """
        Получение вакансий из файла с возможностью фильтрации

        Args:
            **filters: Параметры фильтрации:
                - keyword: Ключевое слово для поиска в названии или описании
                - min_salary: Минимальная зарплата
                - max_salary: Максимальная зарплата
                - company: Название компании
                - experience: Требуемый опыт

        Returns:
            List[Dict[str, Any]]: Отфильтрованный список вакансий
        """
        vacancies = self._load_json()

        if not filters:
            return vacancies

        filtered_vacancies = []

        for vacancy in vacancies:
            match = True

            # Фильтр по ключевому слову
            if 'keyword' in filters and filters['keyword']:
                keyword = filters['keyword'].lower()
                name = vacancy.get('name', '').lower()
                description = vacancy.get('description', '').lower()
                company = vacancy.get('company', '').lower()

                if (keyword not in name and
                        keyword not in description and
                        keyword not in company):
                    match = False

            # Фильтр по зарплате
            if 'min_salary' in filters and filters['min_salary'] is not None:
                min_salary = filters['min_salary']
                salary_from = vacancy.get('salary_from')
                salary_to = vacancy.get('salary_to')

                # Если указана зарплата "от", проверяем её
                if salary_from and salary_from < min_salary:
                    # Если также указана зарплата "до", проверяем диапазон
                    if salary_to and salary_to < min_salary:
                        match = False
                elif not salary_from and salary_to and salary_to < min_salary:
                    match = False

            if 'max_salary' in filters and filters['max_salary'] is not None:
                max_salary = filters['max_salary']
                salary_from = vacancy.get('salary_from')
                salary_to = vacancy.get('salary_to')

                # Если указана зарплата "от", проверяем её
                if salary_from and salary_from > max_salary:
                    match = False
                # Если указана только зарплата "до", проверяем её
                elif not salary_from and salary_to and salary_to > max_salary:
                    match = False

            # Фильтр по компании
            if 'company' in filters and filters['company']:
                company_filter = filters['company'].lower()
                vacancy_company = vacancy.get('company', '').lower()
                if company_filter not in vacancy_company:
                    match = False

            # Фильтр по опыту
            if 'experience' in filters and filters['experience']:
                experience_filter = filters['experience'].lower()
                vacancy_experience = vacancy.get('experience', '').lower()
                if experience_filter not in vacancy_experience:
                    match = False

            if match:
                filtered_vacancies.append(vacancy)

        return filtered_vacancies

    def remove_vacancy(self, vacancy_id: str) -> bool:
        """
        Удаление вакансии по ID

        Args:
            vacancy_id: ID вакансии для удаления

        Returns:
            bool: True если удаление успешно, False если вакансия не найдена
        """
        # Загружаем данные из JSON
        json_data = self._load_json()

        # Находим индекс вакансии
        for i, vacancy in enumerate(json_data):
            if vacancy.get('id') == vacancy_id:
                # Удаляем вакансию
                removed_vacancy = json_data.pop(i)

                # Сохраняем обновленные данные в JSON
                self._save_json(json_data)

                # Обновляем Excel файл
                self._update_excel_from_json()

                print(f"✅ Вакансия '{removed_vacancy.get('name')}' удалена")
                return True

        print(f"❌ Вакансия с ID {vacancy_id} не найдена")
        return False

    def save_to_json(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """
        Сохранение данных в отдельный JSON файл

        Args:
            data: Список словарей с данными
            filename: Имя файла (без расширения или с .json)

        Returns:
            str: Полный путь к сохраненному файлу
        """
        if filename is None:
            filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Добавляем расширение .json если его нет
        if not filename.endswith('.json'):
            filename = f"{filename}.json"

        # Формируем полный путь
        filepath = os.path.join(self.data_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

        print(f"✅ Данные экспортированы в JSON: {filepath}")
        return filepath

    def save_to_excel(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """
        Сохранение данных в отдельный Excel файл

        Args:
            data: Список словарей с данными
            filename: Имя файла (без расширения или с .xlsx)

        Returns:
            str: Полный путь к сохраненному файлу
        """
        if filename is None:
            filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Добавляем расширение .xlsx если его нет
        if not filename.endswith('.xlsx'):
            filename = f"{filename}.xlsx"

        # Формируем полный путь
        filepath = os.path.join(self.data_dir, filename)

        # Преобразуем данные в DataFrame и сохраняем
        df = pd.DataFrame(data)
        df.to_excel(filepath, index=False, engine='openpyxl')

        print(f"✅ Данные экспортированы в Excel: {filepath}")
        return filepath

    def get_vacancy_by_id(self, vacancy_id: str) -> Optional[Dict[str, Any]]:
        """Получение вакансии по ID"""
        vacancies = self._load_json()
        for vacancy in vacancies:
            if vacancy.get('id') == vacancy_id:
                return vacancy
        return None

    def clear_all(self) -> None:
        """Очистка всех данных"""
        self._save_json([])
        self._save_excel([])
        print("✅ Все данные очищены")

    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики по вакансиям"""
        vacancies = self._load_json()

        if not vacancies:
            return {
                'total': 0,
                'with_salary': 0,
                'companies': 0,
                'avg_salary': 0
            }

        # Статистика по зарплатам
        salaries = []
        for v in vacancies:
            if v.get('salary_from'):
                salaries.append(v['salary_from'])
            if v.get('salary_to'):
                salaries.append(v['salary_to'])

        avg_salary = sum(salaries) / len(salaries) if salaries else 0

        # Количество вакансий с зарплатой
        with_salary = sum(1 for v in vacancies if v.get('salary_from') or v.get('salary_to'))

        # Уникальные компании
        companies = set(v.get('company', '') for v in vacancies)

        return {
            'total': len(vacancies),
            'with_salary': with_salary,
            'companies': len(companies),
            'avg_salary': round(avg_salary, 2)
        }

    @property
    def filename(self) -> str:
        """Геттер для имени файла (только для чтения)"""
        return self.__filename

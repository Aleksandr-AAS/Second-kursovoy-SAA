from typing import List, Dict, Any, Optional
from vacancy.vacancy import Vacancy


class VacancyManager:
    """Менеджер для работы со списком вакансий"""

    def __init__(self):
        self.vacancies: List[Vacancy] = []

    def add_vacancy(self, vacancy: Vacancy) -> None:
        """Добавление вакансии (без дубликатов)"""
        if vacancy not in self.vacancies:
            self.vacancies.append(vacancy)

    def add_vacancies_from_dicts(self, vacancies_dicts: List[Dict[str, Any]]) -> None:
        """Добавление вакансий из списка словарей"""
        for data in vacancies_dicts:
            try:
                vacancy = Vacancy.from_dict(data)
                self.add_vacancy(vacancy)
            except ValueError as e:
                print(f"⚠️ Не удалось создать вакансию: {e}")

    def get_vacancies(self, **filters) -> List[Vacancy]:
        """Получение вакансий с фильтрацией"""
        filtered_vacancies = self.vacancies.copy()

        # Фильтр по ключевому слову
        if 'keyword' in filters and filters['keyword']:
            keyword = filters['keyword']
            filtered_vacancies = [
                v for v in filtered_vacancies
                if v.matches_keyword(keyword)
            ]

        # Фильтр по минимальной зарплате
        if 'min_salary' in filters and filters['min_salary'] is not None:
            min_salary = filters['min_salary']
            filtered_vacancies = [
                v for v in filtered_vacancies
                if v.average_salary >= min_salary
            ]

        # Фильтр по максимальной зарплате
        if 'max_salary' in filters and filters['max_salary'] is not None:
            max_salary = filters['max_salary']
            filtered_vacancies = [
                v for v in filtered_vacancies
                if v.average_salary <= max_salary
            ]

        # Фильтр по компании
        if 'company' in filters and filters['company']:
            company = filters['company'].lower()
            filtered_vacancies = [
                v for v in filtered_vacancies
                if company in v.company.lower()
            ]

        # Фильтр по опыту
        if 'experience' in filters and filters['experience']:
            experience = filters['experience'].lower()
            filtered_vacancies = [
                v for v in filtered_vacancies
                if experience in v.experience.lower()
            ]

        return filtered_vacancies

    def sort_by_salary(self, descending: bool = True) -> None:
        """Сортировка вакансий по зарплате"""
        self.vacancies.sort(reverse=descending)

    def get_top_n_by_salary(self, n: int) -> List[Vacancy]:
        """Получение топ-N вакансий по зарплате"""
        sorted_vacancies = sorted(self.vacancies, reverse=True)
        return sorted_vacancies[:n]

    def get_vacancy_by_id(self, vacancy_id: str) -> Optional[Vacancy]:
        """Получение вакансии по ID"""
        for vacancy in self.vacancies:
            if vacancy.id == vacancy_id:
                return vacancy
        return None

    def remove_vacancy_by_id(self, vacancy_id: str) -> bool:
        """Удаление вакансии по ID"""
        for i, vacancy in enumerate(self.vacancies):
            if vacancy.id == vacancy_id:
                self.vacancies.pop(i)
                return True
        return False

    def get_statistics(self) -> Dict[str, Any]:
        """Получение статистики по вакансиям"""
        if not self.vacancies:
            return {
                'total': 0,
                'with_salary': 0,
                'avg_salary': 0,
                'max_salary': 0,
                'min_salary': 0
            }

        # Вакансии с указанной зарплатой
        vacancies_with_salary = [v for v in self.vacancies if v.has_salary()]

        # Зарплаты для расчета статистики
        salaries = [v.average_salary for v in vacancies_with_salary]

        return {
            'total': len(self.vacancies),
            'with_salary': len(vacancies_with_salary),
            'avg_salary': sum(salaries) / len(salaries) if salaries else 0,
            'max_salary': max(salaries) if salaries else 0,
            'min_salary': min(salaries) if salaries else 0,
            'companies': len(set(v.company for v in self.vacancies))
        }

    def to_dict_list(self) -> List[Dict[str, Any]]:
        """Преобразование всех вакансий в список словарей"""
        return [v.to_dict() for v in self.vacancies]

    def clear(self) -> None:
        """Очистка списка вакансий"""
        self.vacancies.clear()

    def __len__(self) -> int:
        """Количество вакансий"""
        return len(self.vacancies)

    def __iter__(self):
        """Итерация по вакансиям"""
        return iter(self.vacancies)

    def __str__(self) -> str:
        """Строковое представление менеджера"""
        stats = self.get_statistics()
        return (f"VacancyManager: {stats['total']} вакансий, "
                f"средняя зарплата: {stats['avg_salary']:,.0f}")
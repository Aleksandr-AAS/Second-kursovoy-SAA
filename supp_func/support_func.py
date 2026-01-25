from storage_file.sf_work import DataFileHandler
from src.hh_api import HeadHunterAPI
from vacancy.vacancy_manager import VacancyManager
from vacancy.vacancy import Vacancy


import sys
import os

# Добавляем путь к корневой директории проекта
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)


def get_search_params():
    """
    Получение параметров поиска от пользователя

    Returns:
        tuple: (поисковый запрос, минимальная зарплата, количество вакансий)
    """
    print("\n" + "=" * 50)
    print("ПАРАМЕТРЫ ПОИСКА ВАКАНСИЙ")
    print("=" * 50)

    # Запрашиваем поисковый запрос
    while True:
        search_query = input("Введите ключевые слова для поиска: ").strip()
        if search_query:
            break
        print(" Поисковый запрос не может быть пустым. Попробуйте снова.")

    min_salary = None
    per_page = 100

    return search_query, min_salary, per_page


def search_and_save_vacancies():
    """Функция поиска и сохранения вакансий"""
    # Получаем параметры поиска
    search_query, min_salary, per_page = get_search_params()

    # Создаем экземпляры классов
    hh_api = HeadHunterAPI()
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    # Формируем параметры запроса
    params = {
        "area": 113,  # Россия
        "per_page": min(per_page, 100),  # API hh ограничивает 100 на страницу
    }

    if min_salary:
        params["salary"] = min_salary  # передаем как есть
        params["only_with_salary"] = True

    print(f"Параметры API: {params}")

    # Получаем вакансии
    vacancies_dicts = hh_api.get_vacancies(search_query, **params)

    if not vacancies_dicts:
        print(f"\n  По запросу '{search_query}' не найдено подходящих вакансий.")
        print("   Попробуйте изменить параметры поиска.")
        return

    print(f"\n  Найдено {len(vacancies_dicts)} вакансий")

    # Фильтрация по минимальной зарплате (если указана)
    if min_salary:
        filtered_vacancies = []
        for vacancy in vacancies_dicts:
            salary = vacancy.get("salary")
            if salary:
                # Проверяем зарплату от и до
                salary_from = salary.get("from")
                salary_to = salary.get("to")

                if (salary_from and salary_from >= min_salary) or (
                    salary_to and salary_to >= min_salary
                ):
                    filtered_vacancies.append(vacancy)

        vacancies_dicts = filtered_vacancies
        print(f"   После фильтрации по зарплате: {len(vacancies_dicts)} вакансий")

    if vacancies_dicts:
        # Добавляем вакансии в менеджер
        vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

        # Сохраняем вакансии в файлы
        file_handler.add_vacancies(vacancies_dicts)


def show_vacancy_statistics():
    """Показать статистику по вакансиям в базе"""
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    print("\n" + "=" * 50)
    print(" СТАТИСТИКА ВАКАНСИЙ В БАЗЕ")
    print("=" * 50)

    # Загружаем вакансии из файла
    vacancies_dicts = file_handler.get_vacancies()
    vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

    if len(vacancy_manager) == 0:
        print("База данных пуста.")
        return

    stats = vacancy_manager.get_statistics()

    print(f" Всего вакансий: {stats['total']}")
    print(f" С указанием зарплаты: {stats['with_salary']}")
    print(f" Уникальных компаний: {stats['companies']}")
    print(f" Средняя зарплата: {stats['avg_salary']:,.0f} руб.")
    print(f" Максимальная зарплата: {stats['max_salary']:,.0f} руб.")
    print(f" Минимальная зарплата: {stats['min_salary']:,.0f} руб.")

    # Топ-3 вакансии по зарплате
    print("\n Топ-3 вакансии по зарплате:")
    top_vacancies = vacancy_manager.get_top_n_by_salary(3)
    for i, v in enumerate(top_vacancies, 1):
        print(f"{i}. {v.name} в {v.company} - {v.average_salary:,.0f} руб.")


def add_single_vacancy_manually():
    """Добавление одной вакансии вручную"""
    file_handler = DataFileHandler()

    print("\n" + "=" * 50)
    print("➕ ДОБАВЛЕНИЕ ВАКАНСИИ ВРУЧНУЮ")
    print("=" * 50)

    print("\nВведите данные вакансии:")

    try:
        # Собираем данные вакансии
        vacancy_data = {}

        vacancy_data["id"] = input("ID вакансии: ").strip()
        vacancy_data["name"] = input("Название вакансии: ").strip()
        vacancy_data["company"] = input("Название компании: ").strip()

        # Зарплата
        salary_from = input("Зарплата от (или Enter для пропуска): ").strip()
        if salary_from:
            vacancy_data["salary_from"] = int(salary_from)

        salary_to = input("Зарплата до (или Enter для пропуска): ").strip()
        if salary_to:
            vacancy_data["salary_to"] = int(salary_to)

        vacancy_data["salary_currency"] = (
            input("Валюта (RUB, USD, EUR): ").strip().upper() or "RUB"
        )
        vacancy_data["experience"] = input("Требуемый опыт: ").strip() or "Не указан"
        vacancy_data["area"] = input("Город: ").strip() or "Не указан"
        vacancy_data["description"] = (
            input("Описание вакансии: ").strip() or "Описание отсутствует"
        )
        vacancy_data["url"] = input("Ссылка на вакансию: ").strip() or None

        # Создаем объект вакансии
        vacancy = Vacancy(**vacancy_data)

        # Добавляем в файл
        success = file_handler.add_vacancy(vacancy.to_dict())

        if success:
            print(f"\n Вакансия '{vacancy.name}' успешно добавлена!")
            print(
                f" Средняя зарплата: {vacancy.average_salary:,.0f} {vacancy.salary_currency}"
            )
        else:
            print("\n Не удалось добавить вакансию (возможно, дубликат)")

    except ValueError as e:
        print(f"\n Ошибка валидации: {e}")
    except Exception as e:
        print(f"\n Произошла ошибка: {e}")


def filter_vacancies_by_salary():
    """Фильтрация вакансий по зарплате"""
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    print("\n" + "=" * 50)
    print(" ФИЛЬТРАЦИЯ ВАКАНСИЙ ПО ЗАРПЛАТЕ")
    print("=" * 50)

    # Загружаем вакансии
    vacancies_dicts = file_handler.get_vacancies()
    vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

    if len(vacancy_manager) == 0:
        print("База данных пуста.")
        return

    try:
        min_salary = int(input("Введите минимальную зарплату: ").strip())
        max_salary = int(
            input("Введите максимальную зарплату (или Enter для пропуска): ").strip()
            or "999999999"
        )

        filters = {"min_salary": min_salary, "max_salary": max_salary}
        filtered = vacancy_manager.get_vacancies(**filters)

        print(
            f"\n Найдено {len(filtered)} вакансий с зарплатой от {min_salary:,} до {max_salary:,} руб.:"
        )

        for i, v in enumerate(filtered[:10], 1):
            print(f"{i}. {v.name} в {v.company} - {v.average_salary:,.0f} руб.")

        if len(filtered) > 10:
            print(f"... и еще {len(filtered) - 10} вакансий")

    except ValueError:
        print(" Пожалуйста, введите числа для зарплаты.")


def delete_vacancy_manually():
    """Удаление вакансии вручную"""
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    print("\n" + "=" * 50)
    print(" УДАЛЕНИЕ ВАКАНСИИ ВРУЧНУЮ")
    print("=" * 50)

    # Загружаем вакансии из базы
    vacancies_dicts = file_handler.get_vacancies()
    vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

    if len(vacancy_manager) == 0:
        print("База данных пуста. Нечего удалять.")
        return

    # Показываем список вакансий
    print("\n Список вакансий в базе:")
    for i, vacancy in enumerate(vacancy_manager.vacancies, 1):
        salary_info = f" ({vacancy.salary_info})" if vacancy.has_salary() else ""
        print(f"{i}. [{vacancy.id}] {vacancy.name} в {vacancy.company}{salary_info}")

    # ПРОВЕРКА ВВОДА НОМЕРА ВАКАНСИИ
    index = None
    while True:
        try:
            user_input = input(
                f"\nВведите номер вакансии для удаления (1-{len(vacancy_manager)}) или 'q' для отмены: "
            ).strip()

            # Проверяем, не хочет ли пользователь выйти
            if user_input.lower() == "q":
                print("Отмена операции удаления.")
                return

            # Пробуем преобразовать в число
            index = int(user_input)

            # Проверяем диапазон
            if 1 <= index <= len(vacancy_manager):
                break
            else:
                print(
                    f"Ошибка: номер должен быть от 1 до {len(vacancy_manager)}. Попробуйте еще раз."
                )

        except ValueError:
            print("Ошибка: введите целое число или 'q' для отмены.")
        except KeyboardInterrupt:
            print("\n\nОперация прервана пользователем.")
            return

    # Получаем выбранную вакансию
    vacancy = vacancy_manager.vacancies[index - 1]
    vacancy_id = vacancy.id

    # ПРОВЕРКА ВВОДА ПОДТВЕРЖДЕНИЯ
    confirm = None
    while True:
        confirm_input = (
            input(
                f"\nВы уверены, что хотите удалить вакансию:\n"
                f"'{vacancy.name}' в {vacancy.company}?\n"
                f"(y/n): "
            )
            .strip()
            .lower()
        )

        if confirm_input in ("y", "n", "да", "нет"):
            # Преобразуем русские ответы в английские
            if confirm_input == "да":
                confirm_input = "y"
            elif confirm_input == "нет":
                confirm_input = "n"
            confirm = confirm_input
            break
        else:
            print("Ошибка: введите 'y' (да) или 'n' (нет).")

    if confirm == "y":
        if file_handler.remove_vacancy(vacancy_id):
            print(f"\n Вакансия '{vacancy.name}' успешно удалена!")
        else:
            print("\n Не удалось удалить вакансию.")
    else:
        print("\n Удаление отменено.")


def clear_database():
    """Очистка базы данных"""
    file_handler = DataFileHandler()

    print("\n" + "=" * 50)
    print("️ ОЧИСТКА БАЗЫ ДАННЫХ")
    print("=" * 50)

    stats = file_handler.get_stats()
    if stats["total"] == 0:
        print("База данных уже пуста.")
        return

    print(f"В базе данных находится {stats['total']} вакансий.")
    confirm = (
        input("Вы уверены, что хотите полностью очистить базу данных? (y/n): ")
        .strip()
        .lower()
    )

    if confirm == "y":
        file_handler.clear_all()
        print(" База данных очищена.")
    else:
        print(" Очистка отменена.")


def show_all_vacancies():
    """Показать все вакансии в базе"""
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    print("\n" + "=" * 50)
    print(" ВСЕ ВАКАНСИИ В БАЗЕ")
    print("=" * 50)

    # Загружаем вакансии из базы
    vacancies_dicts = file_handler.get_vacancies()
    vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

    if len(vacancy_manager) == 0:
        print("База данных пуста.")
        return

    # Сортируем по дате добавления (новые сначала)
    sorted_vacancies = sorted(
        vacancy_manager.vacancies, key=lambda v: v.published_at or "", reverse=True
    )

    print(f"Всего вакансий: {len(sorted_vacancies)}\n")

    for i, vacancy in enumerate(sorted_vacancies, 1):
        print(f"{i}. {vacancy.name}")
        print(f"    Компания: {vacancy.company}")
        print(f"    Зарплата: {vacancy.salary_info}")
        print(f"    Опыт: {vacancy.experience}")
        print(f"    Город: {vacancy.area}")

        if vacancy.url:
            print(f"    Ссылка: {vacancy.url}")

        if vacancy.published_at:
            print(f"    Опубликована: {vacancy.published_at}")

        print()

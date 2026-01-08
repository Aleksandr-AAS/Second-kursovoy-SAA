from storage_file.sf_work import DataFileHandler
from src.hh_api import HeadHunterAPI
from vacancy.vacancy_manager import VacancyManager
from vacancy.vacancy import Vacancy


def get_search_params():
    """
    Получение параметров поиска от пользователя

    Returns:
        tuple: (поисковый запрос, минимальная зарплата, количество вакансий)
    """
    print("\n" + "=" * 50)
    print("🔍 ПАРАМЕТРЫ ПОИСКА ВАКАНСИЙ")
    print("=" * 50)

    # Запрашиваем поисковый запрос
    while True:
        search_query = input("Введите ключевые слова для поиска: ").strip()
        if search_query:
            break
        print(" Поисковый запрос не может быть пустым. Попробуйте снова.")

    # Запрашиваем минимальную зарплату
    min_salary = None
    # while True:
    #     salary_input = input("Введите минимальную зарплату (или Enter для пропуска): ").strip()
    #
    #     if not salary_input:
    #         break
    #
    #     try:
    #         min_salary = int(salary_input)
    #         if min_salary < 0:
    #             print("❌ Зарплата не может быть отрицательной. Попробуйте снова.")
    #         else:
    #             break
    #     except ValueError:
    #         print("❌ Пожалуйста, введите число. Попробуйте снова.")

    # Запрашиваем количество вакансий
    per_page = 100
    # while True:
    #     per_page_input = input(f"Сколько вакансий загрузить (по умолчанию {per_page}): ").strip()
    #
    #     if not per_page_input:
    #         break
    #
    #     try:
    #         per_page = int(per_page_input)
    #         if per_page <= 0:
    #             print("❌ Количество должно быть положительным числом.")
    #         elif per_page > 100:
    #             print("⚠️  API hh.ru поддерживает максимум 100 вакансий на страницу.")
    #             per_page = 100
    #             break
    #         else:
    #             break
    #     except ValueError:
    #         print("❌ Пожалуйста, введите число.")

    return search_query, min_salary, per_page


def search_and_save_vacancies():
    """Функция поиска и сохранения вакансий"""
    # Получаем параметры поиска
    search_query, min_salary, per_page = get_search_params()

    print(f"\n⚙️  Параметры поиска:")
    print(f"   • Запрос: {search_query}")
    print(f"   • Минимальная зарплата: {min_salary or 'не указана'}")
    print(f"   • Количество вакансий: {per_page}")

    # Создаем экземпляры классов
    hh_api = HeadHunterAPI()
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    # Получаем вакансии
    print(f"\n🔍 Выполняю поиск...")

    # Формируем параметры запроса
    kwargs = {
        'area': 113,  # Россия
        'per_page': per_page,
        'only_with_salary': True if min_salary else False,
    }

    if min_salary:
        kwargs['salary'] = min_salary

    vacancies_dicts = hh_api.get_vacancies(search_query, **kwargs)

    if vacancies_dicts:
        # Добавляем вакансии в менеджер
        vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

        # Сохраняем вакансии в файлы
        print(f"\n💾 Сохраняю {len(vacancy_manager)} вакансий в базу...")
        file_handler.add_vacancies(vacancies_dicts)

        # Получаем статистику
        stats = vacancy_manager.get_statistics()
        print(f"\n📊 Статистика поиска:")
        print(f"   • Найдено вакансий: {stats['total']}")
        print(f"   • С указанием зарплаты: {stats['with_salary']}")
        print(f"   • Средняя зарплата: {stats['avg_salary']:,.0f} руб.")
        print(f"   • Максимальная зарплата: {stats['max_salary']:,.0f} руб.")
        print(f"   • Минимальная зарплата: {stats['min_salary']:,.0f} руб.")

        # Сортируем по зарплате и выводим топ-5
        print(f"\n🏆 Топ-5 вакансий по зарплате:")
        top_vacancies = vacancy_manager.get_top_n_by_salary(5)

        for i, vacancy in enumerate(top_vacancies, 1):
            salary_info = ""
            if vacancy.salary_from or vacancy.salary_to:
                salary_from = vacancy.salary_from
                salary_to = vacancy.salary_to
                currency = vacancy.salary_currency

                if salary_from and salary_to:
                    salary_info = f"💰 {salary_from:,} - {salary_to:,} {currency}"
                elif salary_from:
                    salary_info = f"💰 от {salary_from:,} {currency}"
                elif salary_to:
                    salary_info = f"💰 до {salary_to:,} {currency}"

            print(f"{i}. {vacancy.name}")
            print(f"   🏢 {vacancy.company} | 🎯 {vacancy.experience} | {salary_info}")

        print(f"\n✅ Поиск завершен! Данные сохранены в базу.")
        print(f"📁 Файлы обновлены:")
        print(f"   • {file_handler.filename}.json - обновлен")
        print(f"   • {file_handler.filename}.xlsx - обновлен автоматически")
    else:
        print(f"\n🤷 По запросу '{search_query}' вакансий не найдено.")


# def demonstrate_vacancy_comparison():
#     """Демонстрация сравнения вакансий"""
#     print("\n" + "=" * 50)
#     print("⚖️  ДЕМОНСТРАЦИЯ СРАВНЕНИЯ ВАКАНСИЙ")
#     print("=" * 50)
#
#     # Создаем тестовые вакансии
#     vacancy1 = Vacancy(
#         id="1",
#         name="Python Developer",
#         company="Yandex",
#         salary_from=150000,
#         salary_to=200000,
#         salary_currency="RUB",
#         experience="от 3 лет",
#         area="Москва"
#     )
#
#     vacancy2 = Vacancy(
#         id="2",
#         name="Senior Python Developer",
#         company="Google",
#         salary_from=250000,
#         salary_to=350000,
#         salary_currency="RUB",
#         experience="от 5 лет",
#         area="Москва"
#     )
#
#     vacancy3 = Vacancy(
#         id="3",
#         name="Junior Python Developer",
#         company="Startup",
#         salary_from=80000,
#         salary_to=120000,
#         salary_currency="RUB",
#         experience="без опыта",
#         area="Санкт-Петербург"
#     )
#
#     vacancy4 = Vacancy(
#         id="4",
#         name="Data Scientist",
#         company="Bank",
#         salary_to=180000,  # Только зарплата "до"
#         salary_currency="RUB",
#         experience="от 2 лет",
#         area="Москва"
#     )
#
#     vacancy5 = Vacancy(
#         id="5",
#         name="Backend Developer",
#         company="IT Company",
#         salary_from=120000,  # Только зарплата "от"
#         salary_currency="RUB",
#         experience="от 1 года",
#         area="Новосибирск"
#     )
#
#     # Создаем менеджер и добавляем вакансии
#     manager = VacancyManager()
#     manager.add_vacancy(vacancy1)
#     manager.add_vacancy(vacancy2)
#     manager.add_vacancy(vacancy3)
#     manager.add_vacancy(vacancy4)
#     manager.add_vacancy(vacancy5)
#
#     print("\n📋 Тестовые вакансии:")
#     for i, v in enumerate(manager.vacancies, 1):
#         print(f"{i}. {v.name} в {v.company} - Средняя зарплата: {v.average_salary:,.0f} руб.")
#
#     # Демонстрация сравнения
#     print("\n⚖️  Сравнение вакансий:")
#     print(
#         f"1. vacancy1 ({vacancy1.average_salary:,.0f}) > vacancy3 ({vacancy3.average_salary:,.0f}): {vacancy1 > vacancy3}")
#     print(
#         f"2. vacancy2 ({vacancy2.average_salary:,.0f}) < vacancy1 ({vacancy1.average_salary:,.0f}): {vacancy2 < vacancy1}")
#     print(
#         f"3. vacancy4 ({vacancy4.average_salary:,.0f}) == vacancy5 ({vacancy5.average_salary:,.0f}): {vacancy4 == vacancy5}")
#     print(
#         f"4. vacancy1 ({vacancy1.average_salary:,.0f}) != vacancy2 ({vacancy2.average_salary:,.0f}): {vacancy1 != vacancy2}")
#
#     # Сортировка по зарплате
#     print("\n📊 Сортировка по зарплате (по убыванию):")
#     manager.sort_by_salary(descending=True)
#     for i, v in enumerate(manager.vacancies, 1):
#         print(f"{i}. {v.name}: {v.average_salary:,.0f} руб.")
#
#     # Средние зарплаты
#     print("\n💰 Средние зарплаты:")
#     for v in manager.vacancies:
#         print(f"• {v.name}: {v.average_salary:,.0f} руб. ({v.salary_info})")


def show_vacancy_statistics():
    """Показать статистику по вакансиям в базе"""
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    print("\n" + "=" * 50)
    print("📊 СТАТИСТИКА ВАКАНСИЙ В БАЗЕ")
    print("=" * 50)

    # Загружаем вакансии из файла
    vacancies_dicts = file_handler.get_vacancies()
    vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

    if len(vacancy_manager) == 0:
        print("База данных пуста.")
        return

    stats = vacancy_manager.get_statistics()

    print(f"📁 Всего вакансий: {stats['total']}")
    print(f"💰 С указанием зарплаты: {stats['with_salary']}")
    print(f"🏢 Уникальных компаний: {stats['companies']}")
    print(f"📈 Средняя зарплата: {stats['avg_salary']:,.0f} руб.")
    print(f"⬆️  Максимальная зарплата: {stats['max_salary']:,.0f} руб.")
    print(f"⬇️  Минимальная зарплата: {stats['min_salary']:,.0f} руб.")

    # Топ-3 вакансии по зарплате
    print(f"\n🏆 Топ-3 вакансии по зарплате:")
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

        vacancy_data['id'] = input("ID вакансии: ").strip()
        vacancy_data['name'] = input("Название вакансии: ").strip()
        vacancy_data['company'] = input("Название компании: ").strip()

        # Зарплата
        salary_from = input("Зарплата от (или Enter для пропуска): ").strip()
        if salary_from:
            vacancy_data['salary_from'] = int(salary_from)

        salary_to = input("Зарплата до (или Enter для пропуска): ").strip()
        if salary_to:
            vacancy_data['salary_to'] = int(salary_to)

        vacancy_data['salary_currency'] = input("Валюта (RUB, USD, EUR): ").strip().upper() or "RUB"
        vacancy_data['experience'] = input("Требуемый опыт: ").strip() or "Не указан"
        vacancy_data['area'] = input("Город: ").strip() or "Не указан"
        vacancy_data['description'] = input("Описание вакансии: ").strip() or "Описание отсутствует"
        vacancy_data['url'] = input("Ссылка на вакансию: ").strip() or None

        # Создаем объект вакансии
        vacancy = Vacancy(**vacancy_data)

        # Добавляем в файл
        success = file_handler.add_vacancy(vacancy.to_dict())

        if success:
            print(f"\n✅ Вакансия '{vacancy.name}' успешно добавлена!")
            print(f"📊 Средняя зарплата: {vacancy.average_salary:,.0f} {vacancy.salary_currency}")
        else:
            print("\n❌ Не удалось добавить вакансию (возможно, дубликат)")

    except ValueError as e:
        print(f"\n❌ Ошибка валидации: {e}")
    except Exception as e:
        print(f"\n❌ Произошла ошибка: {e}")


def filter_vacancies_by_salary():
    """Фильтрация вакансий по зарплате"""
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    print("\n" + "=" * 50)
    print("💰 ФИЛЬТРАЦИЯ ВАКАНСИЙ ПО ЗАРПЛАТЕ")
    print("=" * 50)

    # Загружаем вакансии
    vacancies_dicts = file_handler.get_vacancies()
    vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

    if len(vacancy_manager) == 0:
        print("База данных пуста.")
        return

    try:
        min_salary = int(input("Введите минимальную зарплату: ").strip())
        max_salary = int(input("Введите максимальную зарплату (или Enter для пропуска): ").strip() or "999999999")

        filters = {'min_salary': min_salary, 'max_salary': max_salary}
        filtered = vacancy_manager.get_vacancies(**filters)

        print(f"\n🔍 Найдено {len(filtered)} вакансий с зарплатой от {min_salary:,} до {max_salary:,} руб.:")

        for i, v in enumerate(filtered[:10], 1):
            print(f"{i}. {v.name} в {v.company} - {v.average_salary:,.0f} руб.")

        if len(filtered) > 10:
            print(f"... и еще {len(filtered) - 10} вакансий")

    except ValueError:
        print("❌ Пожалуйста, введите числа для зарплаты.")


def delete_vacancy_manually():
    """Удаление вакансии вручную"""
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    print("\n" + "=" * 50)
    print("🗑️  УДАЛЕНИЕ ВАКАНСИИ ВРУЧНУЮ")
    print("=" * 50)

    # Загружаем вакансии из базы
    vacancies_dicts = file_handler.get_vacancies()
    vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

    if len(vacancy_manager) == 0:
        print("База данных пуста. Нечего удалять.")
        return

    # Показываем список вакансий
    print("\n📋 Список вакансий в базе:")
    for i, vacancy in enumerate(vacancy_manager.vacancies, 1):
        salary_info = f" ({vacancy.salary_info})" if vacancy.has_salary() else ""
        print(f"{i}. [{vacancy.id}] {vacancy.name} в {vacancy.company}{salary_info}")

    # Даем пользователю выбор
    print("\nВыберите способ удаления:")
    print("1. Удалить по номеру из списка")
    print("2. Удалить по ID вакансии")
    print("0. Отмена")

    choice = input("\nВаш выбор (0-2): ").strip()

    if choice == "1":
        # Удаление по номеру из списка
        try:
            index = int(input(f"Введите номер вакансии для удаления (1-{len(vacancy_manager)}): ").strip())
            if 1 <= index <= len(vacancy_manager):
                vacancy = vacancy_manager.vacancies[index - 1]
                vacancy_id = vacancy.id

                confirm = input(f"\nВы уверены, что хотите удалить вакансию:\n"
                                f"'{vacancy.name}' в {vacancy.company}?\n"
                                f"(y/n): ").strip().lower()

                if confirm == 'y':
                    if file_handler.remove_vacancy(vacancy_id):
                        print(f"\n✅ Вакансия '{vacancy.name}' успешно удалена!")
                    else:
                        print("\n❌ Не удалось удалить вакансию.")
                else:
                    print("\n❌ Удаление отменено.")
            else:
                print(f"❌ Неверный номер. Введите число от 1 до {len(vacancy_manager)}.")
        except ValueError:
            print("❌ Пожалуйста, введите число.")

    elif choice == "2":
        # Удаление по ID
        vacancy_id = input("Введите ID вакансии для удаления: ").strip()

        # Проверяем, существует ли такая вакансия
        vacancy = vacancy_manager.get_vacancy_by_id(vacancy_id)
        if vacancy:
            confirm = input(f"\nВы уверены, что хотите удалить вакансию:\n"
                            f"'{vacancy.name}' в {vacancy.company}?\n"
                            f"(y/n): ").strip().lower()

            if confirm == 'y':
                if file_handler.remove_vacancy(vacancy_id):
                    print(f"\n✅ Вакансия '{vacancy.name}' успешно удалена!")
                else:
                    print("\n❌ Не удалось удалить вакансию.")
            else:
                print("\n❌ Удаление отменено.")
        else:
            print(f"\n❌ Вакансия с ID '{vacancy_id}' не найдена.")

    elif choice == "0":
        print("❌ Удаление отменено.")
    else:
        print("❌ Неверный выбор.")


def clear_database():
    """Очистка базы данных"""
    file_handler = DataFileHandler()

    print("\n" + "=" * 50)
    print("⚠️  ОЧИСТКА БАЗЫ ДАННЫХ")
    print("=" * 50)

    stats = file_handler.get_stats()
    if stats['total'] == 0:
        print("База данных уже пуста.")
        return

    print(f"В базе данных находится {stats['total']} вакансий.")
    confirm = input("Вы уверены, что хотите полностью очистить базу данных? (y/n): ").strip().lower()

    if confirm == 'y':
        file_handler.clear_all()
        print("✅ База данных очищена.")
    else:
        print("❌ Очистка отменена.")


def show_all_vacancies():
    """Показать все вакансии в базе"""
    file_handler = DataFileHandler()
    vacancy_manager = VacancyManager()

    print("\n" + "=" * 50)
    print("📋 ВСЕ ВАКАНСИИ В БАЗЕ")
    print("=" * 50)

    # Загружаем вакансии из базы
    vacancies_dicts = file_handler.get_vacancies()
    vacancy_manager.add_vacancies_from_dicts(vacancies_dicts)

    if len(vacancy_manager) == 0:
        print("База данных пуста.")
        return

    # Сортируем по дате добавления (новые сначала)
    sorted_vacancies = sorted(vacancy_manager.vacancies,
                              key=lambda v: v.published_at or "",
                              reverse=True)

    print(f"Всего вакансий: {len(sorted_vacancies)}\n")

    for i, vacancy in enumerate(sorted_vacancies, 1):
        print(f"{i}. {vacancy.name}")
        print(f"   🏢 Компания: {vacancy.company}")
        print(f"   💰 Зарплата: {vacancy.salary_info}")
        print(f"   🎯 Опыт: {vacancy.experience}")
        print(f"   📍 Город: {vacancy.area}")

        if vacancy.url:
            print(f"   🔗 Ссылка: {vacancy.url}")

        if vacancy.published_at:
            print(f"   📅 Опубликована: {vacancy.published_at}")

        print()


def main():
    """Основная функция приложения с меню"""

    while True:
        print("\n" + "=" * 50)
        print("ГЛАВНОЕ МЕНЮ")
        print("=" * 50)
        print("1. 🔍 Поиск и сохранение вакансий")
        print("2. 📋 Показать все вакансии")
        print("3. 📊 Статистика вакансий")
        print("4. 💰 Фильтровать вакансии по зарплате")
        print("5. 🗑️  Удалить вакансию вручную")
        print("6. ➕ Добавить вакансию вручную")
        # print("7. ⚖️  Демонстрация сравнения вакансий")
        print("7. ⚠️  Очистить базу данных")
        print("0. 🚪 Выход")
        print("=" * 50)

        choice = input("\nВыберите действие (0-8): ").strip()

        if choice == "1":
            search_and_save_vacancies()

        elif choice == "6":
            add_single_vacancy_manually()

        elif choice == "2":
            show_all_vacancies()

        elif choice == "3":
            show_vacancy_statistics()

        elif choice == "4":
            filter_vacancies_by_salary()

        elif choice == "5":
            delete_vacancy_manually()

        # elif choice == "7":
        #     demonstrate_vacancy_comparison()

        elif choice == "7":
            clear_database()

        elif choice == "0":
            print("\n👋 До свидания!")
            break

        else:
            print("❌ Неверный выбор. Попробуйте снова.")

        # Пауза перед продолжением
        if choice != "0":
            input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"\n❌ Произошла ошибка: {e}")
        import traceback

        traceback.print_exc()
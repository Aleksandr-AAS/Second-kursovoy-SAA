import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "supp_func"))


from supp_func.support_func import (
    search_and_save_vacancies,
    clear_database,
    show_all_vacancies,
)
from supp_func.support_func import show_vacancy_statistics, delete_vacancy_manually
from supp_func.support_func import (
    add_single_vacancy_manually,
    filter_vacancies_by_salary,
)


def main():
    """Основная функция приложения с меню"""

    while True:
        print("\n" + "=" * 50)
        print("ГЛАВНОЕ МЕНЮ")
        print("=" * 50)
        print("1.  Поиск и сохранение вакансий")
        print("2.  Показать все вакансии")
        print("3.  Статистика вакансий")
        print("4.  Фильтровать вакансии по зарплате")
        print("5.  Удалить вакансию вручную")
        print("6.  Добавить вакансию вручную")
        print("7.  Очистить базу данных")
        print("0.  Выход")
        print("=" * 50)

        choice = input("\nВыберите действие (0-7): ").strip()

        if choice == "1":
            search_and_save_vacancies()

        elif choice == "2":
            show_all_vacancies()

        elif choice == "3":
            show_vacancy_statistics()

        elif choice == "4":
            filter_vacancies_by_salary()

        elif choice == "5":
            delete_vacancy_manually()

        elif choice == "6":
            add_single_vacancy_manually()

        elif choice == "7":
            clear_database()

        elif choice == "0":
            print("\n До свидания!")
            break

        else:
            print(" Неверный выбор. Попробуйте снова.")

        # Пауза перед продолжением
        if choice != "0":
            input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n Программа прервана пользователем")
    except Exception as e:
        print(f"\n Произошла ошибка: {e}")
        import traceback

        traceback.print_exc()

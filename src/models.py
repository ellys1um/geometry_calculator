"""
models.py — модели входных данных и результатов вычислений
программного модуля «Калькулятор геометрических фигур»
по спецификации ТЗ и разделу 1.2 отчёта (таблицы 1 и 2).
Разработчик: Иванов Даниил Евгеньевич (группа ИП1-31), 2026.
"""

from dataclasses import dataclass, field
from datetime import datetime

CATEGORY_PLANE = 1
CATEGORY_SOLID = 2
SEPARATOR_WIDTH = 42

PLANE_FIGURES = {
    1: ("Круг", ["Радиус (r), лин. ед."]),
    2: ("Квадрат", ["Сторона (a), лин. ед."]),
    3: ("Прямоугольник", ["Сторона a, лин. ед.", "Сторона b, лин. ед."]),
    4: (
        "Треугольник (по 3 сторонам)",
        ["Сторона a, лин. ед.", "Сторона b, лин. ед.", "Сторона c, лин. ед."],
    ),
    5: (
        "Трапеция (равнобедренная)",
        ["Основание a, лин. ед.", "Основание b, лин. ед.", "Высота (h), лин. ед."],
    ),
}

SOLID_FIGURES = {
    1: ("Шар", ["Радиус (r), лин. ед."]),
    2: ("Куб", ["Ребро (a), лин. ед."]),
    3: (
        "Прямоугольный параллелепипед",
        ["Длина (a), лин. ед.", "Ширина (b), лин. ед.", "Высота (c), лин. ед."],
    ),
    4: ("Цилиндр", ["Радиус основания (r), лин. ед.", "Высота (h), лин. ед."]),
    5: ("Конус", ["Радиус основания (r), лин. ед.", "Высота (h), лин. ед."]),
}


@dataclass
class FigureRequest:
    """Модель входного запроса пользователя (таблица 1 спецификации).

    Атрибуты:
        category: код категории (1 — плоская, 2 — объёмная);
        figure_type: код фигуры в рамках категории (1–5);
        raw_params: список строковых значений из полей ввода;
        valid_params: список проверенных вещественных параметров;
        repeat_choice: признак продолжения сеанса (1 — новый расчёт, 0 — выход).
    """

    category: int
    figure_type: int
    raw_params: list[str] = field(default_factory=list)
    valid_params: list[float] = field(default_factory=list)
    repeat_choice: int = 1

    def get_figure_name(self) -> str:
        """Возвращает наименование выбранной геометрической фигуры."""
        if self.category == CATEGORY_PLANE and self.figure_type in PLANE_FIGURES:
            return PLANE_FIGURES[self.figure_type][0]
        if self.category == CATEGORY_SOLID and self.figure_type in SOLID_FIGURES:
            return SOLID_FIGURES[self.figure_type][0]
        return "Неизвестная фигура"


@dataclass
class CalculationResult:
    """Модель результата вычислений или ошибки (таблица 2 спецификации).

    Атрибуты:
        status_code: код завершения (0 — успех; 1, 2, 3 — коды ошибок);
        area: площадь плоской фигуры (S);
        perimeter: периметр плоской фигуры (P) или длина окружности (C);
        volume: объём объёмной фигуры (V);
        surface_area: площадь полной поверхности объёмной фигуры (S_полн);
        error_message: диагностическое сообщение при status_code != 0.
    """

    status_code: int
    area: float | None = None
    perimeter: float | None = None
    volume: float | None = None
    surface_area: float | None = None
    error_message: str = ""

    def is_success(self) -> bool:
        """Возвращает True, если расчёт выполнен без ошибок."""
        return self.status_code == 0

    def format_report(self, figure_name: str, params: list[float]) -> str:
        """Формирует структурированный текстовый отчёт для вывода в окно."""
        if not self.is_success():
            return self.error_message

        date_str = datetime.now().strftime("%d.%m.%Y")
        params_str = ", ".join(f"{val:g}" for val in params)
        lines = [
            f"Дата расчёта: {date_str}",
            f"Фигура: {figure_name}",
            f"Исходные параметры: {params_str} лин. ед.",
            "-" * SEPARATOR_WIDTH,
        ]

        if self.area is not None and self.perimeter is not None:
            perim_label = "Длина окружности (C)" if figure_name == "Круг" else "Периметр (P)"
            lines.append(f"Площадь (S): {self.area:.4f} кв. ед.")
            lines.append(f"{perim_label}: {self.perimeter:.4f} лин. ед.")

        if self.volume is not None and self.surface_area is not None:
            lines.append(f"Объём (V): {self.volume:.4f} куб. ед.")
            lines.append(f"Площадь полной поверхности (S_полн): {self.surface_area:.4f} кв. ед.")

        return "\n".join(lines)

"""
calculator.py — реализация вычислительного ядра программного модуля
«Калькулятор геометрических фигур» (функции Ф2 и Ф3 спецификации).
Разработчик: Иванов Даниил Евгеньевич (группа ИП1-31), 2026.
"""

import math
from models import (
    CATEGORY_PLANE,
    CATEGORY_SOLID,
    PLANE_FIGURES,
    SOLID_FIGURES,
    CalculationResult,
    FigureRequest,
)

STATUS_OK = 0
ERR_INVALID_FIGURE = 1
ERR_INVALID_NUMBER = 2
ERR_GEOMETRY_CONDITION = 3

TRIANGLE_FIGURE_CODE = 4
MAX_PARAM_VALUE = 1_000_000.0
ROUND_PRECISION = 4


class GeometryCalculator:
    """Вычислительное ядро модуля расчёта геометрических фигур."""

    def __init__(self, precision: int = ROUND_PRECISION, max_value: float = MAX_PARAM_VALUE):
        """Инициализирует параметры точности и верхнюю границу диапазона."""
        self.precision = precision
        self.max_value = max_value

    def _parse_positive_float(self, raw_val: str, label: str) -> float:
        """Преобразует строку в положительное вещественное число из (0; max_value].

        Выбрасывает ValueError с диагностическим сообщением при нарушении формата
        или выходе за границы допустимого диапазона.
        """
        cleaned = (raw_val or "").strip().replace(",", ".")
        if not cleaned:
            raise ValueError(f"Ошибка: поле «{label}» не заполнено.")

        # Запрещаем символ '_' (стандартный float() в Python допускает запись вида '1_0')
        if "_" in cleaned:
            raise ValueError(f"Ошибка: параметр «{label}» содержит недопустимые символы.")

        try:
            num = float(cleaned)
        except ValueError as exc:
            raise ValueError(f"Ошибка: параметр «{label}» должен быть числом.") from exc

        if math.isnan(num) or math.isinf(num) or num <= 0.0 or num > self.max_value:
            raise ValueError(f"Ошибка: параметр «{label}» должен быть в диапазоне (0; 10^6].")

        return num

    @staticmethod
    def _is_valid_triangle(side_a: float, side_b: float, side_c: float) -> bool:
        """Проверяет выполнение неравенства треугольника для трёх сторон."""
        return (
            side_a + side_b > side_c
            and side_a + side_c > side_b
            and side_b + side_c > side_a
        )

    def validate_inputs(
        self,
        category: int,
        figure_type: int,
        raw_params: list[str],
    ) -> tuple[bool, list[float], int, str]:
        """Проверяет выбор фигуры и входные параметры (Ф2 спецификации).

        Параметры:
            category: код категории (1 или 2);
            figure_type: код фигуры (1–5);
            raw_params: список строковых значений параметров.
        Возвращает:
            кортеж (is_valid, valid_params, status_code, error_message).
        """
        if category == CATEGORY_PLANE:
            figures_map = PLANE_FIGURES
        elif category == CATEGORY_SOLID:
            figures_map = SOLID_FIGURES
        else:
            return False, [], ERR_INVALID_FIGURE, "Ошибка: выбрана несуществующая категория фигур."

        if figure_type not in figures_map:
            return False, [], ERR_INVALID_FIGURE, "Ошибка: выбран несуществующий вид фигуры."

        _, param_labels = figures_map[figure_type]
        if len(raw_params) != len(param_labels):
            return False, [], ERR_INVALID_NUMBER, "Ошибка: неполный набор исходных параметров."

        valid_params: list[float] = []
        for idx, raw_val in enumerate(raw_params):
            try:
                num = self._parse_positive_float(raw_val, param_labels[idx])
            except ValueError as err:
                return False, [], ERR_INVALID_NUMBER, str(err)
            valid_params.append(num)

        if category == CATEGORY_PLANE and figure_type == TRIANGLE_FIGURE_CODE:
            if not self._is_valid_triangle(*valid_params):
                return (
                    False,
                    [],
                    ERR_GEOMETRY_CONDITION,
                    "Ошибка: треугольник с заданными сторонами не существует.",
                )

        return True, valid_params, STATUS_OK, ""

    def calc_plane(self, figure_type: int, params: list[float]) -> dict[str, float]:
        """Вычисляет площадь и периметр (длину окружности) плоской фигуры (Ф3)."""
        if figure_type == 1:  # Круг
            radius = params[0]
            area = math.pi * (radius ** 2)
            perimeter = 2.0 * math.pi * radius
        elif figure_type == 2:  # Квадрат
            side_a = params[0]
            area = side_a ** 2
            perimeter = 4.0 * side_a
        elif figure_type == 3:  # Прямоугольник
            side_a, side_b = params
            area = side_a * side_b
            perimeter = 2.0 * (side_a + side_b)
        elif figure_type == 4:  # Треугольник по 3 сторонам (формула Герона)
            side_a, side_b, side_c = params
            perimeter = side_a + side_b + side_c
            semi_p = perimeter / 2.0
            area = math.sqrt(semi_p * (semi_p - side_a) * (semi_p - side_b) * (semi_p - side_c))
        elif figure_type == 5:  # Равнобедренная трапеция
            base_a, base_b, height = params
            area = ((base_a + base_b) / 2.0) * height
            leg = math.sqrt(height ** 2 + ((abs(base_a - base_b) / 2.0) ** 2))
            perimeter = base_a + base_b + 2.0 * leg
        else:
            raise ValueError("Неизвестный код плоской фигуры")

        return {
            "area": round(area, self.precision),
            "perimeter": round(perimeter, self.precision),
        }

    def calc_solid(self, figure_type: int, params: list[float]) -> dict[str, float]:
        """Вычисляет объём и площадь полной поверхности объёмной фигуры (Ф3)."""
        if figure_type == 1:  # Шар
            radius = params[0]
            volume = (4.0 / 3.0) * math.pi * (radius ** 3)
            surface_area = 4.0 * math.pi * (radius ** 2)
        elif figure_type == 2:  # Куб
            side_a = params[0]
            volume = side_a ** 3
            surface_area = 6.0 * (side_a ** 2)
        elif figure_type == 3:  # Прямоугольный параллелепипед
            side_a, side_b, side_c = params
            volume = side_a * side_b * side_c
            surface_area = 2.0 * (side_a * side_b + side_b * side_c + side_a * side_c)
        elif figure_type == 4:  # Цилиндр
            radius, height = params
            volume = math.pi * (radius ** 2) * height
            surface_area = 2.0 * math.pi * radius * (radius + height)
        elif figure_type == 5:  # Конус
            radius, height = params
            slant_height = math.sqrt(radius ** 2 + height ** 2)
            volume = (1.0 / 3.0) * math.pi * (radius ** 2) * height
            surface_area = math.pi * radius * (radius + slant_height)
        else:
            raise ValueError("Неизвестный код объёмной фигуры")

        return {
            "volume": round(volume, self.precision),
            "surface_area": round(surface_area, self.precision),
        }

    def process_calculation(self, request: FigureRequest) -> CalculationResult:
        """Выполняет полный цикл валидации и расчёта по запросу пользователя."""
        is_valid, valid_params, status_code, error_message = self.validate_inputs(
            request.category,
            request.figure_type,
            request.raw_params,
        )
        if not is_valid:
            return CalculationResult(status_code=status_code, error_message=error_message)

        request.valid_params = valid_params
        if request.category == CATEGORY_PLANE:
            metrics = self.calc_plane(request.figure_type, valid_params)
            return CalculationResult(
                status_code=STATUS_OK,
                area=metrics["area"],
                perimeter=metrics["perimeter"],
            )

        metrics = self.calc_solid(request.figure_type, valid_params)
        return CalculationResult(
            status_code=STATUS_OK,
            volume=metrics["volume"],
            surface_area=metrics["surface_area"],
        )

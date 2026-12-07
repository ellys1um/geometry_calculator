"""
test_calculator.py — модульные тесты для проверки функций Ф1–Ф4
программного модуля «Калькулятор геометрических фигур» (наборы Т1–Т24).
Разработчик: Иванов Даниил Евгеньевич (группа ИП1-31), 2026.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from calculator import (
    ERR_GEOMETRY_CONDITION,
    ERR_INVALID_FIGURE,
    ERR_INVALID_NUMBER,
    STATUS_OK,
    GeometryCalculator,
)
from models import CATEGORY_PLANE, CATEGORY_SOLID, CalculationResult, FigureRequest


class TestGeometryCalculator(unittest.TestCase):
    """Набор модульных тестов (корректные, граничные и некорректные данные)."""

    def setUp(self) -> None:
        """Создаёт новый экземпляр вычислительного ядра перед каждым тестом."""
        self.calc = GeometryCalculator()

    # --- Ф1: Выбор фигуры и формирование наименования ---
    def test_T01_F1_figure_name_plane(self) -> None:
        req = FigureRequest(CATEGORY_PLANE, 1, ["5"])
        self.assertEqual(req.get_figure_name(), "Круг")

    def test_T02_F1_figure_name_solid_boundary(self) -> None:
        req = FigureRequest(CATEGORY_SOLID, 5, ["3", "4"])
        self.assertEqual(req.get_figure_name(), "Конус")

    def test_T03_F1_unknown_figure_name(self) -> None:
        req = FigureRequest(9, 1, ["5"])
        self.assertEqual(req.get_figure_name(), "Неизвестная фигура")

    # --- Ф2: Валидация входных данных ---
    def test_T04_F2_valid_comma_and_spaces(self) -> None:
        is_valid, params, code, msg = self.calc.validate_inputs(CATEGORY_PLANE, 2, [" 2,5 "])
        self.assertTrue(is_valid)
        self.assertEqual(params, [2.5])
        self.assertEqual(code, STATUS_OK)
        self.assertEqual(msg, "")

    def test_T05_F2_boundary_min_positive(self) -> None:
        is_valid, params, code, _ = self.calc.validate_inputs(CATEGORY_PLANE, 1, ["0.0001"])
        self.assertTrue(is_valid)
        self.assertEqual(params, [0.0001])
        self.assertEqual(code, STATUS_OK)

    def test_T06_F2_boundary_max_value(self) -> None:
        is_valid, params, code, _ = self.calc.validate_inputs(CATEGORY_SOLID, 2, ["1000000"])
        self.assertTrue(is_valid)
        self.assertEqual(params, [1000000.0])
        self.assertEqual(code, STATUS_OK)

    def test_T07_F2_boundary_zero_and_above_max(self) -> None:
        for bad_val in ["0", "1000000.01"]:
            with self.subTest(bad_val=bad_val):
                is_valid, _, code, _ = self.calc.validate_inputs(CATEGORY_SOLID, 1, [bad_val])
                self.assertFalse(is_valid)
                self.assertEqual(code, ERR_INVALID_NUMBER)

    def test_T08_F2_boundary_triangle_inequality_limit(self) -> None:
        # Граничный случай a + b == c (3 + 4 == 7) -> треугольник вырожденный (ошибка 3)
        is_valid, _, code, _ = self.calc.validate_inputs(CATEGORY_PLANE, 4, ["3", "4", "7"])
        self.assertFalse(is_valid)
        self.assertEqual(code, ERR_GEOMETRY_CONDITION)

        # Соседняя допустимая точка a + b > c (3 + 4 > 6.9999) -> корректно (код 0)
        is_valid_ok, _, code_ok, _ = self.calc.validate_inputs(
            CATEGORY_PLANE, 4, ["3", "4", "6.9999"]
        )
        self.assertTrue(is_valid_ok)
        self.assertEqual(code_ok, STATUS_OK)

    def test_T09_F2_invalid_category_and_figure(self) -> None:
        for cat, fig in [(0, 1), (3, 1), (1, 0), (2, 6)]:
            with self.subTest(cat=cat, fig=fig):
                is_valid, _, code, _ = self.calc.validate_inputs(cat, fig, ["5"])
                self.assertFalse(is_valid)
                self.assertEqual(code, ERR_INVALID_FIGURE)

    def test_T10_F2_invalid_format_negative_empty_underscore(self) -> None:
        for bad_val in ["", "   ", "-5", "abc", "1_0"]:
            with self.subTest(bad_val=bad_val):
                is_valid, _, code, _ = self.calc.validate_inputs(CATEGORY_PLANE, 1, [bad_val])
                self.assertFalse(is_valid)
                self.assertEqual(code, ERR_INVALID_NUMBER)

    def test_T11_F2_invalid_triangle_inequality(self) -> None:
        is_valid, _, code, _ = self.calc.validate_inputs(CATEGORY_PLANE, 4, ["1", "2", "10"])
        self.assertFalse(is_valid)
        self.assertEqual(code, ERR_GEOMETRY_CONDITION)

    # --- Ф3: Вычисление геометрических характеристик ---
    def test_T12_F3_plane_circle(self) -> None:
        res = self.calc.calc_plane(1, [5.0])
        self.assertEqual(res, {"area": 78.5398, "perimeter": 31.4159})

    def test_T13_F3_plane_square(self) -> None:
        res = self.calc.calc_plane(2, [2.5])
        self.assertEqual(res, {"area": 6.25, "perimeter": 10.0})

    def test_T14_F3_plane_rectangle(self) -> None:
        res = self.calc.calc_plane(3, [4.0, 6.0])
        self.assertEqual(res, {"area": 24.0, "perimeter": 20.0})

    def test_T15_F3_plane_triangle(self) -> None:
        res = self.calc.calc_plane(4, [3.0, 4.0, 5.0])
        self.assertEqual(res, {"area": 6.0, "perimeter": 12.0})

    def test_T16_F3_plane_trapezoid(self) -> None:
        res = self.calc.calc_plane(5, [4.0, 10.0, 4.0])
        self.assertEqual(res, {"area": 28.0, "perimeter": 24.0})

    def test_T17_F3_solid_sphere(self) -> None:
        res = self.calc.calc_solid(1, [2.0])
        self.assertEqual(res, {"volume": 33.5103, "surface_area": 50.2655})

    def test_T18_F3_solid_cube_boundary(self) -> None:
        res = self.calc.calc_solid(2, [1000000.0])
        self.assertEqual(res, {"volume": 1e18, "surface_area": 6e12})

    def test_T19_F3_solid_parallelepiped(self) -> None:
        res = self.calc.calc_solid(3, [2.0, 3.0, 4.0])
        self.assertEqual(res, {"volume": 24.0, "surface_area": 52.0})

    def test_T20_F3_solid_cylinder_and_cone(self) -> None:
        cyl = self.calc.calc_solid(4, [3.0, 5.0])
        cone = self.calc.calc_solid(5, [3.0, 4.0])
        self.assertEqual(cyl, {"volume": 141.3717, "surface_area": 150.7964})
        self.assertEqual(cone, {"volume": 37.6991, "surface_area": 75.3982})

    def test_T21_F3_invalid_figure_code_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.calc.calc_plane(99, [5.0])
        with self.assertRaises(ValueError):
            self.calc.calc_solid(99, [5.0])

    # --- Ф4: Формирование отчёта ---
    def test_T22_F4_format_report_plane(self) -> None:
        res = CalculationResult(status_code=STATUS_OK, area=78.5398, perimeter=31.4159)
        report = res.format_report("Круг", [5.0])
        self.assertIn("Фигура: Круг", report)
        self.assertIn("Площадь (S): 78.5398 кв. ед.", report)
        self.assertIn("Длина окружности (C): 31.4159 лин. ед.", report)

    def test_T23_F4_format_report_solid(self) -> None:
        res = CalculationResult(status_code=STATUS_OK, volume=33.5103, surface_area=50.2655)
        report = res.format_report("Шар", [2.0])
        self.assertIn("Фигура: Шар", report)
        self.assertIn("Объём (V): 33.5103 куб. ед.", report)
        self.assertIn("Площадь полной поверхности (S_полн): 50.2655 кв. ед.", report)

    def test_T24_F4_format_report_error(self) -> None:
        res = CalculationResult(
            status_code=ERR_INVALID_NUMBER,
            error_message="Ошибка: поле «Радиус (r), лин. ед.» не заполнено.",
        )
        self.assertFalse(res.is_success())
        self.assertEqual(
            res.format_report("Круг", []),
            "Ошибка: поле «Радиус (r), лин. ед.» не заполнено.",
        )


if __name__ == "__main__":
    unittest.main()

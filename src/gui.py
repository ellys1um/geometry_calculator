"""
gui.py — графический пользовательский интерфейс программного модуля
«Калькулятор геометрических фигур» на базе стандартной библиотеки tkinter.
Разработчик: Иванов Даниил Евгеньевич (группа ИП1-31), 2026.
"""

import tkinter as tk
from tkinter import ttk
from calculator import GeometryCalculator
from models import (
    CATEGORY_PLANE,
    CATEGORY_SOLID,
    PLANE_FIGURES,
    SOLID_FIGURES,
    CalculationResult,
    FigureRequest,
)

WINDOW_WIDTH = 540
WINDOW_HEIGHT = 535
MAIN_PADDING = 16
BLOCK_PADDING = 10
OUTPUT_BOX_HEIGHT = 7

ERROR_TEXT_COLOR = "#B00020"
NORMAL_TEXT_COLOR = "#111111"
OUTPUT_BG_COLOR = "#F9F9F9"


class CalculatorGUI:
    """Контроллер графического окна приложения (раздел 1.2.5 спецификации)."""

    def __init__(self, root: tk.Tk):
        """Инициализирует главное окно, виджеты и вычислительное ядро."""
        self.root = root
        self.root.title("Калькулятор геометрических фигур")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.resizable(False, False)

        self.calculator = GeometryCalculator()
        self.selected_category: int = CATEGORY_PLANE
        self.selected_figure: int = 1
        self._last_request: FigureRequest | None = None

        self.category_var = tk.IntVar(value=CATEGORY_PLANE)
        self.figure_var = tk.StringVar()
        self.param_entries: list[ttk.Entry] = []

        self._build_layout()
        self.on_category_select(CATEGORY_PLANE)

    def _build_layout(self) -> None:
        """Формирует компоновку функциональных блоков окна."""
        style = ttk.Style()
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10))
        style.configure("TRadiobutton", font=("Segoe UI", 10))

        main_frame = ttk.Frame(self.root, padding=MAIN_PADDING)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_lbl = ttk.Label(
            main_frame,
            text="Калькулятор геометрических фигур",
            font=("Segoe UI", 13, "bold"),
        )
        title_lbl.pack(anchor=tk.W, pady=(0, 10))

        # Блок 1: Выбор категории
        cat_frame = ttk.LabelFrame(main_frame, text="1. Категория фигуры", padding=BLOCK_PADDING)
        cat_frame.pack(fill=tk.X, pady=(0, 8))

        ttk.Radiobutton(
            cat_frame,
            text="Плоские фигуры",
            variable=self.category_var,
            value=CATEGORY_PLANE,
            command=lambda: self.on_category_select(CATEGORY_PLANE),
        ).pack(side=tk.LEFT, padx=(0, 20))

        ttk.Radiobutton(
            cat_frame,
            text="Объёмные фигуры",
            variable=self.category_var,
            value=CATEGORY_SOLID,
            command=lambda: self.on_category_select(CATEGORY_SOLID),
        ).pack(side=tk.LEFT)

        # Блок 2: Выбор вида фигуры
        fig_frame = ttk.LabelFrame(main_frame, text="2. Вид фигуры", padding=BLOCK_PADDING)
        fig_frame.pack(fill=tk.X, pady=(0, 8))

        self.figure_combo = ttk.Combobox(
            fig_frame,
            textvariable=self.figure_var,
            state="readonly",
            font=("Segoe UI", 10),
        )
        self.figure_combo.pack(fill=tk.X)
        self.figure_combo.bind("<<ComboboxSelected>>", self._handle_combo_change)

        # Блок 3: Динамическая панель ввода параметров
        self.params_frame = ttk.LabelFrame(
            main_frame,
            text="3. Исходные параметры (в согласованных лин. ед., от 0 до 10^6)",
            padding=BLOCK_PADDING,
        )
        self.params_frame.pack(fill=tk.X, pady=(0, 8))

        # Блок 4: Панель кнопок управления
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(2, 10))

        ttk.Button(
            btn_frame,
            text="Рассчитать",
            command=self.on_calculate_click,
        ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))

        ttk.Button(
            btn_frame,
            text="Очистить / Новый расчёт",
            command=self.on_reset_click,
        ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))

        ttk.Button(
            btn_frame,
            text="Выход",
            command=self.root.destroy,
        ).pack(side=tk.LEFT, expand=True, fill=tk.X)

        # Блок 5: Область вывода результатов
        res_frame = ttk.LabelFrame(main_frame, text="4. Результат расчёта", padding=BLOCK_PADDING)
        res_frame.pack(fill=tk.BOTH, expand=True)

        self.result_text = tk.Text(
            res_frame,
            height=OUTPUT_BOX_HEIGHT,
            font=("Consolas", 10),
            state=tk.DISABLED,
            wrap=tk.WORD,
            bg=OUTPUT_BG_COLOR,
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

    def _get_figures_dict(self) -> dict[int, tuple[str, list[str]]]:
        """Возвращает словарь фигур для текущей выбранной категории."""
        return PLANE_FIGURES if self.selected_category == CATEGORY_PLANE else SOLID_FIGURES

    def _handle_combo_change(self, _event: tk.Event) -> None:
        """Обрабатывает выбор элемента в выпадающем списке фигур."""
        selected_name = self.figure_var.get()
        for code, (name, _) in self._get_figures_dict().items():
            if name == selected_name:
                self.on_figure_select(code)
                break

    def on_category_select(self, category: int) -> None:
        """Обновляет список доступных фигур при смене категории (Ф1)."""
        self.selected_category = category
        figures = self._get_figures_dict()
        names = [item[0] for item in figures.values()]
        self.figure_combo["values"] = names
        self.figure_combo.current(0)
        self.on_figure_select(1)

    def on_figure_select(self, figure_type: int) -> None:
        """Перестраивает поля ввода параметров под выбранную фигуру (Ф1)."""
        self.selected_figure = figure_type
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.param_entries.clear()

        _, labels = self._get_figures_dict()[figure_type]
        for row_idx, label_text in enumerate(labels):
            ttk.Label(self.params_frame, text=f"{label_text}:").grid(
                row=row_idx, column=0, sticky=tk.W, pady=3, padx=(0, 10)
            )
            entry = ttk.Entry(self.params_frame, font=("Segoe UI", 10))
            entry.grid(row=row_idx, column=1, sticky=tk.EW, pady=3)
            self.param_entries.append(entry)

        self.params_frame.columnconfigure(1, weight=1)
        if self.param_entries:
            self.param_entries[0].focus_set()
        self._set_output_text(
            "Введите значения в одинаковых линейных единицах (например, в см или м) "
            "и нажмите кнопку «Рассчитать».",
            is_error=False,
        )

    def on_calculate_click(self) -> None:
        """Считывает ввод, запускает расчёт и выводит результат (Ф1–Ф4)."""
        raw_params = [entry.get() for entry in self.param_entries]
        request = FigureRequest(
            category=self.selected_category,
            figure_type=self.selected_figure,
            raw_params=raw_params,
            repeat_choice=1,
        )
        result = self.calculator.process_calculation(request)
        self._last_request = request
        self.display_result(result)

    def on_reset_click(self) -> None:
        """Очищает поля ввода и возвращает форму к новому расчёту (Ф4)."""
        for entry in self.param_entries:
            entry.delete(0, tk.END)
        if self.param_entries:
            self.param_entries[0].focus_set()
        self._set_output_text("Поля очищены. Введите новые значения параметров.", is_error=False)

    def display_result(self, result: CalculationResult) -> None:
        """Отображает итоговый отчёт или сообщение об ошибке (Ф4)."""
        if result.is_success() and self._last_request is not None:
            figure_name = self._last_request.get_figure_name()
            report = result.format_report(figure_name, self._last_request.valid_params)
            self._set_output_text(report, is_error=False)
        else:
            self._set_output_text(result.error_message, is_error=True)

    def _set_output_text(self, text: str, is_error: bool) -> None:
        """Обновляет содержимое текстового поля вывода с цветовой индикацией."""
        self.result_text.configure(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, text)
        self.result_text.configure(
            fg=ERROR_TEXT_COLOR if is_error else NORMAL_TEXT_COLOR,
            state=tk.DISABLED,
        )

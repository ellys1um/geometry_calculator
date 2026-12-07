"""
main.py — точка входа программного модуля «Калькулятор геометрических фигур».
Инициализирует главное окно приложения и запускает цикл обработки событий.
Разработчик: студент (учебная практика), 2026.
"""

import tkinter as tk
from gui import CalculatorGUI


def main() -> None:
    """Создаёт корневое окно tkinter и запускает приложение."""
    root = tk.Tk()
    CalculatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

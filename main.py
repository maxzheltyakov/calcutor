from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from calculator_engine import CalculatorError, evaluate_expression, format_result


BG = "#20242c"
PANEL = "#2b303a"
DISPLAY = "#11151c"
TEXT = "#f4f7fb"
MUTED = "#aab3c2"
ACCENT = "#4cc9f0"
OPERATOR = "#394150"
DANGER = "#b0413e"
MEMORY = "#5c5470"


class CalculatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Калькулятор")
        self.geometry("420x620")
        self.minsize(360, 540)
        self.configure(bg=BG)

        self.expression = tk.StringVar()
        self.status = tk.StringVar(value="Память: 0")
        self.memory = 0.0

        self._configure_styles()
        self._build_ui()
        self._bind_keys()

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Root.TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("Display.TEntry", fieldbackground=DISPLAY, foreground=TEXT, insertcolor=TEXT, borderwidth=0)
        style.configure("Status.TLabel", background=PANEL, foreground=MUTED, font=("Arial", 10))
        style.configure("Calc.TButton", background="#343b48", foreground=TEXT, borderwidth=0, font=("Arial", 15, "bold"), padding=12)
        style.map("Calc.TButton", background=[("active", "#424b5a")])
        style.configure("Operator.TButton", background=OPERATOR, foreground=TEXT, borderwidth=0, font=("Arial", 15, "bold"), padding=12)
        style.map("Operator.TButton", background=[("active", "#4a5364")])
        style.configure("Accent.TButton", background=ACCENT, foreground="#08121a", borderwidth=0, font=("Arial", 15, "bold"), padding=12)
        style.map("Accent.TButton", background=[("active", "#72d8f6")])
        style.configure("Danger.TButton", background=DANGER, foreground=TEXT, borderwidth=0, font=("Arial", 15, "bold"), padding=12)
        style.map("Danger.TButton", background=[("active", "#c75552")])
        style.configure("Memory.TButton", background=MEMORY, foreground=TEXT, borderwidth=0, font=("Arial", 13, "bold"), padding=10)
        style.map("Memory.TButton", background=[("active", "#6d6386")])

    def _build_ui(self) -> None:
        root = ttk.Frame(self, style="Root.TFrame", padding=18)
        root.pack(fill=tk.BOTH, expand=True)
        root.columnconfigure(tuple(range(5)), weight=1, uniform="buttons")
        for row in range(7):
            root.rowconfigure(row, weight=1, uniform="rows")

        display_panel = ttk.Frame(root, style="Panel.TFrame", padding=12)
        display_panel.grid(row=0, column=0, columnspan=5, sticky="nsew", pady=(0, 12))
        display_panel.columnconfigure(0, weight=1)
        display_panel.rowconfigure(0, weight=1)

        entry = ttk.Entry(display_panel, textvariable=self.expression, justify="right", style="Display.TEntry", font=("Arial", 24, "bold"))
        entry.grid(row=0, column=0, sticky="nsew")
        entry.focus_set()

        status = ttk.Label(display_panel, textvariable=self.status, anchor="e", style="Status.TLabel")
        status.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        buttons = [
            [("MC", self.memory_clear, "Memory"), ("MR", self.memory_recall, "Memory"), ("M+", self.memory_add, "Memory"), ("M-", self.memory_subtract, "Memory"), ("C", self.clear, "Danger")],
            [("(", lambda: self.insert("("), "Operator"), (")", lambda: self.insert(")"), "Operator"), ("sqrt", lambda: self.insert("sqrt("), "Operator"), ("^", lambda: self.insert("^"), "Operator"), ("<-", self.backspace, "Operator")],
            [("7", lambda: self.insert("7"), "Calc"), ("8", lambda: self.insert("8"), "Calc"), ("9", lambda: self.insert("9"), "Calc"), ("/", lambda: self.insert("/"), "Operator"), ("%", lambda: self.insert("%"), "Operator")],
            [("4", lambda: self.insert("4"), "Calc"), ("5", lambda: self.insert("5"), "Calc"), ("6", lambda: self.insert("6"), "Calc"), ("*", lambda: self.insert("*"), "Operator"), ("x^2", lambda: self.insert("^2"), "Operator")],
            [("1", lambda: self.insert("1"), "Calc"), ("2", lambda: self.insert("2"), "Calc"), ("3", lambda: self.insert("3"), "Calc"), ("-", lambda: self.insert("-"), "Operator"), ("+/-", self.toggle_sign, "Operator")],
            [("0", lambda: self.insert("0"), "Calc"), (".", lambda: self.insert("."), "Calc"), (",", lambda: self.insert(","), "Calc"), ("+", lambda: self.insert("+"), "Operator"), ("=", self.calculate, "Accent")],
        ]

        for row_index, row in enumerate(buttons, start=1):
            for column_index, (label, command, style_name) in enumerate(row):
                button = ttk.Button(root, text=label, command=command, style=f"{style_name}.TButton")
                button.grid(row=row_index, column=column_index, sticky="nsew", padx=4, pady=4)

    def _bind_keys(self) -> None:
        self.bind("<Return>", lambda _event: self.calculate())
        self.bind("<KP_Enter>", lambda _event: self.calculate())
        self.bind("<Escape>", lambda _event: self.clear())

    def insert(self, value: str) -> None:
        self.expression.set(self.expression.get() + value)
        self.status.set(f"Память: {format_result(self.memory)}")

    def clear(self) -> None:
        self.expression.set("")
        self.status.set(f"Память: {format_result(self.memory)}")

    def backspace(self) -> None:
        self.expression.set(self.expression.get()[:-1])

    def calculate(self) -> None:
        try:
            result = evaluate_expression(self.expression.get())
        except CalculatorError as exc:
            self.status.set(str(exc))
            return
        self.expression.set(result)
        self.status.set(f"Память: {format_result(self.memory)}")

    def _current_value(self) -> float | None:
        try:
            return float(evaluate_expression(self.expression.get()).replace(",", "."))
        except CalculatorError as exc:
            self.status.set(str(exc))
            return None

    def memory_clear(self) -> None:
        self.memory = 0.0
        self.status.set("Память: 0")

    def memory_recall(self) -> None:
        self.insert(format_result(self.memory))

    def memory_add(self) -> None:
        value = self._current_value()
        if value is not None:
            self.memory += value
            self.status.set(f"Память: {format_result(self.memory)}")

    def memory_subtract(self) -> None:
        value = self._current_value()
        if value is not None:
            self.memory -= value
            self.status.set(f"Память: {format_result(self.memory)}")

    def toggle_sign(self) -> None:
        expression = self.expression.get().strip()
        if not expression:
            self.expression.set("-")
            return
        self.expression.set(f"-({expression})")


def main() -> None:
    app = CalculatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()

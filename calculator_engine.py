from __future__ import annotations

import ast
import math
import operator


class CalculatorError(ValueError):
    """Raised when a calculator expression cannot be evaluated safely."""


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}

_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_ALLOWED_FUNCTIONS = {
    "sqrt": math.sqrt,
}


class SafeCalculator(ast.NodeVisitor):
    def visit_Expression(self, node: ast.Expression) -> float:
        return self.visit(node.body)

    def visit_Constant(self, node: ast.Constant) -> float:
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise CalculatorError("Можно вводить только числа и операции.")
        return float(node.value)

    def visit_BinOp(self, node: ast.BinOp) -> float:
        operator_type = type(node.op)
        if operator_type not in _BINARY_OPERATORS:
            raise CalculatorError("Эта операция не поддерживается.")
        left = self.visit(node.left)
        right = self.visit(node.right)
        try:
            return float(_BINARY_OPERATORS[operator_type](left, right))
        except ZeroDivisionError as exc:
            raise CalculatorError("Деление на ноль невозможно.") from exc
        except OverflowError as exc:
            raise CalculatorError("Слишком большое число.") from exc

    def visit_UnaryOp(self, node: ast.UnaryOp) -> float:
        operator_type = type(node.op)
        if operator_type not in _UNARY_OPERATORS:
            raise CalculatorError("Эта операция не поддерживается.")
        return float(_UNARY_OPERATORS[operator_type](self.visit(node.operand)))

    def visit_Call(self, node: ast.Call) -> float:
        if not isinstance(node.func, ast.Name) or node.func.id not in _ALLOWED_FUNCTIONS:
            raise CalculatorError("Эта функция не поддерживается.")
        if node.keywords or len(node.args) != 1:
            raise CalculatorError("Функция принимает ровно один аргумент.")
        argument = self.visit(node.args[0])
        try:
            return float(_ALLOWED_FUNCTIONS[node.func.id](argument))
        except ValueError as exc:
            raise CalculatorError("Корень из отрицательного числа не поддерживается.") from exc

    def generic_visit(self, node: ast.AST) -> float:
        raise CalculatorError("В выражении есть недопустимые символы.")


def normalize_expression(expression: str) -> str:
    return (
        expression.strip()
        .replace(" ", "")
        .replace(",", ".")
        .replace("×", "*")
        .replace("÷", "/")
        .replace("^", "**")
        .replace("√", "sqrt")
    )


def format_result(value: float) -> str:
    if math.isinf(value) or math.isnan(value):
        raise CalculatorError("Результат не является конечным числом.")
    if value.is_integer():
        return str(int(value))
    return f"{value:.12g}"


def evaluate_expression(expression: str) -> str:
    normalized = normalize_expression(expression)
    if not normalized:
        raise CalculatorError("Введите выражение.")
    try:
        tree = ast.parse(normalized, mode="eval")
    except SyntaxError as exc:
        raise CalculatorError("Проверьте выражение: скобки, числа и операции.") from exc
    value = SafeCalculator().visit(tree)
    return format_result(value)

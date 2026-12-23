import ast
import math
import operator

# Allowed binary operators: a + b, a - b, etc.
BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

# Allowed unary operators: -a, +a
UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

# Allowed math functions
ALLOWED_FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "abs": abs,
    "round": round,
}

# Allowed constants
ALLOWED_CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}

MAX_EXPONENT = 100          # prevents huge numbers like 9**999999
MAX_EXPRESSION_LENGTH = 200


def _evaluate(node):
    """Recursively evaluate an AST node, allowing only safe operations."""
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)

    # Numbers
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise ValueError(f"Unsupported value: {node.value!r}")

    # Binary operations like 2 + 3
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in BINARY_OPERATORS:
            raise ValueError("Unsupported operator")
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if op_type is ast.Pow and abs(right) > MAX_EXPONENT:
            raise ValueError("Exponent too large")
        return BINARY_OPERATORS[op_type](left, right)

    # Unary operations like -5
    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in UNARY_OPERATORS:
            raise ValueError("Unsupported unary operator")
        return UNARY_OPERATORS[op_type](_evaluate(node.operand))

    # Constants like pi
    if isinstance(node, ast.Name):
        if node.id in ALLOWED_CONSTANTS:
            return ALLOWED_CONSTANTS[node.id]
        raise ValueError(f"Unknown name: {node.id}")

    # Function calls like sqrt(16)
    if isinstance(node, ast.Call):
        if (
            isinstance(node.func, ast.Name)
            and node.func.id in ALLOWED_FUNCTIONS
            and not node.keywords
        ):
            args = [_evaluate(arg) for arg in node.args]
            return ALLOWED_FUNCTIONS[node.func.id](*args)
        raise ValueError("Unsupported function")

    raise ValueError(f"Unsupported expression: {type(node).__name__}")


def calculator(expression):
    """Safely evaluate a math expression. Returns the result or an ERROR message."""
    if not isinstance(expression, str) or not expression.strip():
        return "ERROR: Empty expression"

    expression = expression.strip().replace("^", "**")

    if len(expression) > MAX_EXPRESSION_LENGTH:
        return "ERROR: Expression too long"

    try:
        tree = ast.parse(expression, mode="eval")
        result = _evaluate(tree)
    except ZeroDivisionError:
        return "ERROR: Division by zero"
    except SyntaxError:
        return "ERROR: Invalid math syntax"
    except (ValueError, TypeError, OverflowError) as e:
        return f"ERROR: {e}"

    # Clean up the result: 4.0 -> 4, 3.14159265 -> 3.141593
    if isinstance(result, float):
        result = round(result, 6)
        if result.is_integer():
            result = int(result)

    return str(result)


# For testing only
if __name__ == "__main__":
    tests = [
        "25*4",
        "(345*12)/7",
        "sqrt(144)",
        "2^10",
        "10/0",
        "sqrt(-1)",
        "import os",
        "__import__('os')",
        "abc",
        "",
    ]
    for test in tests:
        print(f"{test!r:22} -> {calculator(test)}")
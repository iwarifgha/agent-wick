
import operator


def calculate(
    operation: str,
    a: float,
    b: float
) -> float:
    """
    Perform basic mathematical operations.
    """

    operations = {
        "add": operator.add,
        "subtract": operator.sub,
        "multiply": operator.mul,
        "divide": operator.truediv,
    }

    if operation not in operations:
        raise ValueError(f"Unsupported operation: {operation}")

    if operation == "divide" and b == 0:
        raise ValueError("Cannot divide by zero")

    return operations[operation](a, b)

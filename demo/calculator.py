# calculator.py

def add_numbers(a: int, b: int) -> int:
    """Adds two integers together.

    Args:
        a (int): The first number.
        b (int): The second number.

    Returns:
        int: The sum of the two numbers.
    """
    return a + b

class MathOperations:
    def divide(self, numerator: float, denominator: float) -> float:
        if denominator == 0:
            raise ValueError("Cannot divide by zero")
        return numerator / denominator
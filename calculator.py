"""Calculator module implementing basic arithmetic operations."""
from typing import Union, Tuple
import sys
class Calculator:
    """A simple calculator class that performs basic arithmetic operations."""
    @staticmethod
    def add(a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
        """Add two numbers together.
        Args:
            a: First number to add
            b: Second number to add
        Returns:
            Sum of a and b
        Raises:
            TypeError: If either argument is not a number
        """
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Both arguments must be numbers")
        return a + b
    @staticmethod
    def subtract(a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
        """Subtract the second number from the first.
        Args:
            a: Number to subtract from
            b: Number to subtract
        Returns:
            Result of a minus b
        Raises:
            TypeError: If either argument is not a number
        """
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Both arguments must be numbers")
        return a - b
    @staticmethod
    def multiply(a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
        """Multiply two numbers together.
        Args:
            a: First number to multiply
            b: Second number to multiply
        Returns:
            Product of a and b
        Raises:
            TypeError: If either argument is not a number
        """
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Both arguments must be numbers")
        return a * b
    @staticmethod
    def divide(a: Union[int, float], b: Union[int, float]) -> float:
        """Divide the first number by the second.
        Args:
            a: Number to be divided
            b: Number to divide by
        Returns:
            Result of a divided by b
        Raises:
            TypeError: If either argument is not a number
            ZeroDivisionError: If b is zero
        """
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Both arguments must be numbers")
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return a / b
def main() -> None:
    """Main function to run calculator operations."""
    print("Simple Calculator")
    print("Available operations: add, subtract, multiply, divide")
    print("Usage: operation num1 num2")
    while True:
        try:
            user_input = input("\nEnter operation and numbers (or 'quit' to exit): ").strip()
            if user_input.lower() == 'quit':
                print("Exiting calculator...")
                break
            parts = user_input.split()
            if len(parts) != 3:
                print("Invalid input format. Please use: operation num1 num2")
                continue
            operation, num1_str, num2_str = parts
            num1 = float(num1_str) if '.' in num1_str else int(num1_str)
            num2 = float(num2_str) if '.' in num2_str else int(num2_str)
            if operation == 'add':
                print(f"Result: {Calculator.add(num1, num2)}")
            elif operation == 'subtract':
                print(f"Result: {Calculator.subtract(num1, num2)}")
            elif operation == 'multiply':
                print(f"Result: {Calculator.multiply(num1, num2)}")
            elif operation == 'divide':
                print(f"Result: {Calculator.divide(num1, num2)}")
            else:
                print("Invalid operation. Available operations: add, subtract, multiply, divide")
        except ValueError as e:
            print(f"Error: {str(e)}")
        except ZeroDivisionError as e:
            print(f"Error: {str(e)}")
        except KeyboardInterrupt:
            print("\nExiting calculator...")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {str(e)}")
if __name__ == "__main__":
    main()
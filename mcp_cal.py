from mcp.server.fastmcp import FastMCP
import math

mcp = FastMCP("Calculator")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide a by b. Raises an error if b is zero."""
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


@mcp.tool()
def modulus(a: int, b: int) -> int:
    """Return the remainder when a is divided by b."""
    if b == 0:
        raise ValueError("Cannot calculate modulus with zero.")
    return a % b


@mcp.tool()
def power(a: float, b: float) -> float:
    """Return a raised to the power b."""
    return a ** b


@mcp.tool()
def square_root(a: float) -> float:
    """Return the square root of a non-negative number."""
    if a < 0:
        raise ValueError("Cannot calculate the real square root of a negative number.")
    return math.sqrt(a)


@mcp.tool()
def percentage(value: float, percent: float) -> float:
    """Calculate percent percent of value. Example: value=200, percent=10 returns 20."""
    return value * percent / 100


if __name__ == "__main__":
    # Run as an MCP server over standard input/output (stdio).
    mcp.run(transport="stdio")


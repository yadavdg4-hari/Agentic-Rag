from datetime import datetime
import math

def calculate(expression: str) -> str:
    """
    Evaluates a mathematical expression safely.
    Capabilities: +, -, *, /, power (**), sqrt, sin, cos, tan.
    """
    allowed_names = {
        k: v for k, v in math.__dict__.items() if not k.startswith("__")
    }
    allowed_names.update({"abs": abs, "round": round})
    
    clean_expression = expression.replace("^", "**")
    
    try:
        # Evaluate using restricted globals (safe-ish eval for math)
        result = eval(clean_expression, {"__builtins__": {}}, allowed_names)
        return str(result)
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"

def get_current_time() -> str:
    """
    Returns the current server time formatted as a string.
    """
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")

def run_tool(tool_name: str, tool_input: str = "") -> str:
    """
    Dispatcher to run the appropriate tool.
    """
    if tool_name == "calculator":
        return calculate(tool_input)
    elif tool_name == "clock":
        return get_current_time()
    else:
        return "Unknown tool."

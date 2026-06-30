import inspect
from typing import get_type_hints, Union, Any

def lint_tool(func, providers=["openai-strict"]):
    warnings = []
    sig = inspect.signature(func)
    
    try:
        hints = get_type_hints(func)
    except Exception:
        hints = {}

    for param_name, param in sig.parameters.items():
        if param_name in ("return", "self", "cls"):
            continue

        has_default = param.default != inspect.Parameter.empty
        annotation = hints.get(param_name)

        if "openai-strict" in providers and has_default and param.default is not None:
            warnings.append({
                "provider": "openai-strict",
                "level": "ERROR",
                "param": param_name,
                "issue": f"Has default '{param.default}' — OpenAI strict will reject this.",
                "fix": "Remove the default value."
            })

        if param_name not in hints:
            warnings.append({
                "provider": "all",
                "level": "WARNING",
                "param": param_name,
                "issue": "No type annotation. Providers will reject this.",
                "fix": f"Add a type like: {param_name}: str"
            })

        if annotation is Any:
            warnings.append({
                "provider": "openai-strict",
                "level": "ERROR",
                "param": param_name,
                "issue": "'Any' type is rejected by OpenAI strict mode.",
                "fix": "Replace with a concrete type like str or dict."
            })

        if annotation and hasattr(annotation, "__origin__"):
            if annotation.__origin__ is Union:
                warnings.append({
                    "provider": "openai-strict",
                    "level": "ERROR",
                    "param": param_name,
                    "issue": "Union types fail in OpenAI strict mode.",
                    "fix": "Use a single concrete type."
                })

    if not func.__doc__:
        warnings.append({
            "provider": "all",
            "level": "WARNING",
            "param": "function",
            "issue": "No docstring. AI uses this as the tool description.",
            "fix": 'Add a docstring: """What this tool does."""'
        })

    return warnings 
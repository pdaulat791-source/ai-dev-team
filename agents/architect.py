import json
import re
from typing import Any, Dict


def _extract_text(response: Any) -> str:
    """अलग-अलग Gemini SDK वर्ज़न से सुरक्षित तरीके से टेक्स्ट निकालता है।"""
    if hasattr(response, "text") and response.text:
        return response.text
    try:
        return response.candidates[0].content.parts[0].text
    except Exception:
        return str(response)


def _safe_parse_json(raw: str) -> Dict[str, Any]:
    """Markdown या एक्स्ट्रा टेक्स्ट साफ़ करके सुरक्षित JSON पार्स करता है।"""
    text = raw.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if fence_match:
        text = fence_match.group(1).strip()

    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = text[start : end + 1]
        cleaned = re.sub(r",\s*([}\]])", r"\1", candidate)
        data = json.loads(cleaned)
        if isinstance(data, dict):
            return data

    raise ValueError("Architect response did not contain valid JSON.")


def create_plan(
    client: Any,
    task: str,
    model_name: str = "gemini-2.5-flash",
) -> str:
    """
    यूज़र के टास्क का पूरा सॉफ्टवेयर आर्किटेक्चर प्लान बनाता है
    और उसे साफ़, पठनीय टेक्स्ट ब्लूप्रिंट के रूप में लौटाता है।
    """
    prompt = f"""You are a Principal Software Architect.
Design a clean, minimal, modular Python architecture for the following task.

### USER TASK:
{task}

### RETURN ONLY VALID JSON (no markdown fences, no extra text):
{{
  "project_summary": "1-2 line summary of the solution",
  "files": [
    {{
      "path": "example.py",
      "purpose": "Main module logic",
      "key_components": ["func_a", "func_b"],
      "edge_cases": ["empty input", "invalid negative values"]
    }},
    {{
      "path": "test_example.py",
      "purpose": "Comprehensive pytest unit tests",
      "key_components": ["test_normal_cases", "test_edge_cases", "test_errors"],
      "edge_cases": ["ValueError checks", "boundary values"]
    }}
  ],
  "dependencies": ["pytest"]
}}

Rules:
- Keep the file structure simple, runnable, and directly testable with pytest.
- Always include at least one source module and one matching test file.
"""

    try:
        if hasattr(client, "models") and hasattr(client.models, "generate_content"):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
            except Exception:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
        else:
            response = client.generate_content(prompt)

        plan_data = _safe_parse_json(_extract_text(response))
        return json.dumps(plan_data, indent=2)

    except Exception:
        # फॉल-बैक प्लान ताकि पाइपलाइन कभी न रुके
        fallback = {
            "project_summary": task.strip(),
            "files": [
                {
                    "path": "main.py",
                    "purpose": "Clean modular implementation with type hints and error handling",
                    "key_components": ["Core requested functions/classes"],
                    "edge_cases": ["Invalid inputs", "Empty state"],
                },
                {
                    "path": "test_main.py",
                    "purpose": "Pytest unit tests covering normal, edge, and error cases",
                    "key_components": ["test_valid_cases", "test_edge_cases", "test_error_handling"],
                    "edge_cases": ["Exception handling"],
                },
            ],
            "dependencies": ["pytest"],
        }
        return json.dumps(fallback, indent=2)
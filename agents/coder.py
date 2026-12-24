import json
import re
from typing import Any, Dict, Optional


def parse_json_response(raw: str) -> Dict[str, Any]:
    if not raw or not raw.strip():
        raise ValueError("LLM से खाली जवाब मिला।")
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
        try:
            data = json.loads(candidate)
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            cleaned = re.sub(r",\s*([}\]])", r"\1", candidate)
            data = json.loads(cleaned)
            if isinstance(data, dict):
                return data
    raise json.JSONDecodeError("जवाब में वैध JSON नहीं मिला।", text, 0)


def _extract_response_text(response: Any) -> str:
    if hasattr(response, "text") and response.text:
        return response.text
    try:
        return response.candidates[0].content.parts[0].text
    except Exception:
        return str(response)


def build_coder_prompt(
    task: str,
    plan: Any,
    existing_files: Dict[str, str],
    error_log: str = "",
) -> str:
    files_context = (
        json.dumps(existing_files, indent=2, ensure_ascii=False)
        if existing_files
        else "None yet"
    )
    error_section = (
        f"\n### PREVIOUS TEST ERROR (FIX ALL OF THESE):\n{error_log}\n"
        if error_log
        else ""
    )

    return f"""You are a Multilingual Senior Principal Python Software Engineer.
CRITICAL RULES:
1. The user task may be in ANY language (Hindi, Hinglish, English, Japanese, etc.). Understand the exact intent accurately.
2. Write the "summary" field AND the "README.md" content in the EXACT SAME language the user used.
3. Write ALL Python filenames, variable/function/class names, and code in clean, standard English following PEP 8.
4. ALWAYS include a clean "README.md" file explaining what the project does, its files, and how to run `pytest -v`.
5. If EXISTING FILES are provided for a follow-up request or uploaded file fix, preserve working features and cleanly modify/extend them instead of throwing them away.
6. Write BEST-IN-CLASS, production-grade code with full type hints, docstrings, explicit error handling, and runnable pytest unit tests.

### USER TASK:
{task}

### ARCHITECTURE PLAN:
{plan}

### EXISTING FILES:
{files_context}
{error_section}
### STRICT OUTPUT FORMAT (CRITICAL):
Return ONLY a valid JSON object — NO markdown fences, NO commentary outside JSON.
Schema:
{{
  "files": {{
    "example.py": "full python code as string",
    "test_example.py": "full pytest-compatible test code as string",
    "README.md": "clean markdown documentation in the user's language"
  }},
  "summary": "Clear explanation/summary in the user's own language"
}}
"""


def write_or_fix_project(
    client: Any,
    task: str,
    plan: Any,
    files_dict: Dict[str, str],
    error_log: str = "",
    model_name: str = "gemini-2.5-flash",
    max_json_retries: int = 2,
) -> Dict[str, str]:
    prompt = build_coder_prompt(task, plan, files_dict, error_log)
    last_error: Optional[Exception] = None

    for attempt in range(max_json_retries + 1):
        try:
            if hasattr(client, "models") and hasattr(client.models, "generate_content"):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config={"response_mime_type": "application/json"},
                    )
                except Exception:
                    response = client.models.generate_content(model=model_name, contents=prompt)
            else:
                response = client.generate_content(prompt)

            raw_text = _extract_response_text(response)
            parsed = parse_json_response(raw_text)

            if "files" in parsed and isinstance(parsed["files"], dict):
                result_files = {str(k): str(v) for k, v in parsed["files"].items()}
            else:
                result_files = {
                    str(k): str(v)
                    for k, v in parsed.items()
                    if isinstance(v, str) and "." in str(k)
                }

            if not result_files:
                raise ValueError("JSON में कोई भी कोड फ़ाइल नहीं मिली।")
            return result_files
        except Exception as e:
            last_error = e
            if attempt < max_json_retries:
                prompt += (
                    f"\n\nIMPORTANT RETRY: Previous JSON failed ({e}). "
                    "Return STRICT valid JSON only with the 'files' key."
                )

    raise RuntimeError(f"Coder Agent failed after retries: {last_error}")

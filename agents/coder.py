import json
import re
from typing import Any, Dict, Optional


def _fallback_extract_files(raw: str) -> Dict[str, str]:
    """अगर LLM JSON के बजाय सीधे Markdown में कोड दे दे, तो उसे अपने आप फ़ाइलों में बदलता है।"""
    files: Dict[str, str] = {}
    # Match patterns like: **file.py**\n```python\n...\n``` or ### file.py\n```...\n```
    pattern = re.compile(
        r"(?:###+|\*\*|`|File:\s*)([a-zA-Z0-9_./-]+\.(?:py|md|txt))(?:\*\*|`|:)?\s*\n+```[a-zA-Z]*\n([\s\S]*?)```",
        re.IGNORECASE,
    )
    for match in pattern.finditer(raw):
        fname = match.group(1).strip().lstrip("./")
        content = match.group(2).strip()
        if fname and content:
            files[fname] = content

    if files:
        return files

    # Last resort: grab python code blocks
    py_blocks = re.findall(r"```python\s*\n([\s\S]*?)```", raw, re.IGNORECASE)
    if len(py_blocks) >= 2:
        files["main.py"] = py_blocks[0].strip()
        files["test_main.py"] = py_blocks[1].strip()
    elif len(py_blocks) == 1:
        files["main.py"] = py_blocks[0].strip()

    return files


def parse_json_response(raw: str) -> Dict[str, Any]:
    if not raw or not raw.strip():
        raise ValueError("LLM से खाली जवाब मिला।")

    text = raw.strip()

    # 1. Remove outer markdown code fences if present
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if fence_match:
        candidate_text = fence_match.group(1).strip()
    else:
        candidate_text = text

    # 2. Try JSON parsing
    candidates = [candidate_text]
    if "{" in text and "}" in text:
        candidates.append(text[text.find("{") : text.rfind("}") + 1])

    for candidate in candidates:
        if not candidate:
            continue
        try:
            data = json.loads(candidate, strict=False)
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            pass
        cleaned = re.sub(r",\s*([}\]])", r"\1", candidate)
        try:
            data = json.loads(cleaned, strict=False)
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            pass

    # 3. Fallback: Extract files directly from markdown blocks
    extracted = _fallback_extract_files(text)
    if extracted:
        return {"files": extracted, "summary": "Code extracted successfully."}

    # Debug preview so we know exactly what LLM sent
    preview = text[:200].replace("\n", " ")
    raise json.JSONDecodeError(f"जवाब में वैध JSON नहीं मिला। Raw preview: {preview}", text, 0)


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
1. The user task may be in ANY language (Hindi, Hinglish, English, Japanese, etc.).
2. Write "summary" and "README.md" in the EXACT SAME language the user used.
3. Write ALL Python filenames, variable/function/class names, and code in clean English following PEP 8.
4. ALWAYS include a clean "README.md" file explaining the project and how to run pytest -v.
5. If EXISTING FILES are provided, preserve working features and extend/fix them.
6. Return ONLY a single valid JSON object.

### USER TASK:
{task}

### ARCHITECTURE PLAN:
{plan}

### EXISTING FILES:
{files_context}
{error_section}
### OUTPUT FORMAT:
{{
  "files": {{
    "example.py": "full python code",
    "test_example.py": "full pytest test code",
    "README.md": "clean markdown documentation in user language"
  }},
  "summary": "Brief summary in user language"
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
                        config={
                            "response_mime_type": "application/json",
                            "temperature": 0.2,
                        },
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
                    f"\n\nRETRY: Previous output failed ({e}). "
                    "Return ONLY a single valid JSON object with the 'files' key."
                )

    raise RuntimeError(f"Coder Agent failed after retries: {last_error}")

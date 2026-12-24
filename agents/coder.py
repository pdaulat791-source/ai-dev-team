import json
import re
from typing import Dict, Any, Optional


def parse_json_response(raw: str) -> Dict[str, Any]:
    """
    मज़बूत JSON पार्सर:
    - Markdown code blocks (```json ... ```) को साफ़ करता है
    - बाहर लिखे एक्स्ट्रा टेक्स्ट को काटता है
    - अगर सीधा JSON न मिले, तो पहले '{' से आखिरी '}' तक निकालता है
    """
    if not raw or not raw.strip():
        raise ValueError("LLM से खाली जवाब (empty response) मिला।")

    text = raw.strip()

    # 1. Markdown fence से JSON निकालो
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if fence_match:
        text = fence_match.group(1).strip()

    # 2. पहली कोशिश: सीधा JSON लोड करो
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass

    # 3. दूसरी कोशिश: पहले '{' से आखिरी '}' तक का हिस्सा निकालो
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = text[start : end + 1]
        try:
            data = json.loads(candidate)
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            # 4. तीसरी कोशिश: trailing commas (जैसे `,}` या `,]`) हटाकर देखो
            cleaned = re.sub(r",\s*([}\]])", r"\1", candidate)
            data = json.loads(cleaned)
            if isinstance(data, dict):
                return data

    raise json.JSONDecodeError("जवाब में वैध JSON ऑब्जेक्ट नहीं मिला।", text, 0)


def _extract_response_text(response: Any) -> str:
    """अलग-अलग Gemini SDK वर्ज़न से सुरक्षित तरीके से टेक्स्ट निकालता है।"""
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
        json.dumps(existing_files, indent=2) if existing_files else "None yet"
    )
    error_section = (
        f"\n### PREVIOUS TEST ERROR (FIX ALL OF THESE):\n{error_log}\n"
        if error_log
        else ""
    )

    return f"""You are a Senior Principal Python Software Engineer.
Write clean, modular, type-hinted, well-documented, production-ready multi-file Python code.

### USER TASK:
{task}

### ARCHITECTURE PLAN:
{plan}

### EXISTING FILES:
{files_context}
{error_section}
### STRICT OUTPUT FORMAT (CRITICAL):
Return ONLY a valid JSON object — NO markdown fences, NO commentary outside JSON.
Every value must be properly JSON-escaped.
Schema:
{{
  "files": {{
    "relative/path/file1.py": "full python code as string",
    "relative/path/test_file1.py": "full pytest-compatible test code as string"
  }},
  "summary": "Brief 1-line summary of changes made"
}}

Rules:
1. Write complete, runnable code with NO placeholders or TODOs.
2. Include proper edge-case handling and ValueError/TypeError checks where appropriate.
3. Ensure tests cover normal cases, edge cases, and error cases.
4. Keep imports exact so `pytest` passes on the first run.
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
    """
    कोड जनरेट/फिक्स करता है और JSON टूटने पर खुद ऑटो-रीट्राई करता है।
    रिटर्न: {"filename.py": "code...", ...}
    """
    prompt = build_coder_prompt(task, plan, files_dict, error_log)
    last_error: Optional[Exception] = None

    for attempt in range(max_json_retries + 1):
        try:
            # अगर client नई google-genai SDK का है
            if hasattr(client, "models") and hasattr(client.models, "generate_content"):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config={"response_mime_type": "application/json"},
                    )
                except Exception:
                    # अगर SDK config सपोर्ट न करे तो सिंपल कॉल करो
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                    )
            else:
                # अगर पुरानी google-generativeai SDK का है
                response = client.generate_content(prompt)

            raw_text = _extract_response_text(response)
            parsed = parse_json_response(raw_text)

            # आउटपुट स्ट्रक्चर को नॉमर्लाइज़ करो
            if "files" in parsed and isinstance(parsed["files"], dict):
                result_files = {
                    str(k): str(v) for k, v in parsed["files"].items()
                }
            else:
                # अगर मॉडल ने सीधे {"file.py": "code"} रिटर्न कर दिया हो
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
                    "\n\nIMPORTANT RETRY: Your previous output failed JSON parsing "
                    f"({e}). Return STRICT valid JSON only with the 'files' key."
                )

    raise RuntimeError(
        f"Coder Agent {max_json_retries + 1} कोशिशों के बाद भी वैध JSON नहीं बना पाया। आखिरी एरर: {last_error}"
    )
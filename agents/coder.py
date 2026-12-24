import json
import re
from google import genai


def parse_json_response(text: str) -> dict:
  match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
  raw = match.group(1).strip() if match else text.strip()
  return json.loads(raw)


def write_or_fix_project(
    client: genai.Client,
    task: str,
    plan: str,
    previous_files: dict = None,
    error_log: str = None,
) -> dict:
  if error_log and previous_files:
    prompt = (
        "You are an expert Python Debugger working on a multi-file project.\n"
        "Fix the bug across the project files based on the error log.\n"
        "Return ONLY valid JSON with this exact structure (no extra text):\n"
        '{"files": {"filename.py": "full code here"}, "entry_file":'
        ' "main.py"}\n\n'
        f"Original Task: {task}\n"
        f"Previous Files:\n{json.dumps(previous_files, indent=2)}\n\n"
        f"Error Log:\n{error_log}\n"
    )
  else:
    prompt = (
        "You are a Senior Python Software Engineer.\n"
        "Build a clean, modular multi-file Python project based on the task"
        " and plan.\n"
        "Include a test/entry script that imports the modules and runs self"
        " tests / assertions.\n"
        "Return ONLY valid JSON with this exact structure (no extra text):\n"
        '{"files": {"module.py": "code...", "test_app.py": "code..."},'
        ' "entry_file": "test_app.py"}\n\n'
        f"Task: {task}\n"
        f"Architecture Plan:\n{plan}\n"
    )

  response = client.models.generate_content(
      model="gemini-2.5-flash",
      contents=prompt,
  )
  return parse_json_response(response.text)
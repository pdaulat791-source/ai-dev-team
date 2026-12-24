import os
import subprocess

WORKSPACE_DIR = os.path.abspath("workspace")
os.makedirs(WORKSPACE_DIR, exist_ok=True)


def write_file(filename: str, content: str) -> str:
  filepath = os.path.join(WORKSPACE_DIR, filename)
  os.makedirs(os.path.dirname(filepath), exist_ok=True)
  with open(filepath, "w", encoding="utf-8") as f:
    f.write(content)
  return f"Saved: {filename}"


def read_file(filename: str) -> str:
  filepath = os.path.join(WORKSPACE_DIR, filename)
  if not os.path.exists(filepath):
    return f"Error: {filename} not found."
  with open(filepath, "r", encoding="utf-8") as f:
    return f.read()


def run_python_script(filename: str) -> dict:
  filepath = os.path.join(WORKSPACE_DIR, filename)
  if not os.path.exists(filepath):
    return {"success": False, "output": f"Error: {filename} not found."}
  try:
    result = subprocess.run(
        ["python", filepath],
        capture_output=True,
        text=True,
        timeout=15,
        cwd=WORKSPACE_DIR,
    )
    if result.returncode == 0:
      return {"success": True, "output": result.stdout}
    else:
      return {"success": False, "output": result.stderr or result.stdout}
  except subprocess.TimeoutExpired:
    return {
        "success": False,
        "output": "Error: Timeout (15s limit exceeded).",
    }
  except Exception as e:
    return {"success": False, "output": str(e)}
from tools.file_tools import run_python_script


def test_code(filename: str) -> dict:
  print(f"\n[Tester Agent] Running {filename}...")
  result = run_python_script(filename)
  if result["success"]:
    print("[Tester Agent] SUCCESS! Code passed all tests.")
  else:
    print("[Tester Agent] FAILED! Error detected.")
  return result
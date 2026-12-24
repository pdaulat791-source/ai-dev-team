import os
from dotenv import load_dotenv
from google import genai
from agents.architect import create_plan
from agents.coder import write_or_fix_project
from agents.tester import test_code
from tools.file_tools import write_file
from tools.git_tools import auto_commit_workspace

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY .env file mein nahi mili!")

client = genai.Client(api_key=api_key)


def run_dev_team(task: str, max_retries: int = 4):
    print("=" * 55)
    print(f"TASK: {task}")
    print("=" * 55)

    print("\n[Architect Agent] Planning multi-file project...")
    plan = create_plan(client, task)
    print(plan[:500] + "...\n" if len(plan) > 500 else plan)

    files_dict = None
    error_log = None

    for attempt in range(1, max_retries + 1):
        print(f"\n--- Attempt {attempt}/{max_retries} ---")
        print("[Coder Agent] Generating/Fixing project files...")
        project_data = write_or_fix_project(client, task, plan, files_dict, error_log)

        files_dict = project_data.get("files", {})
        entry_file = project_data.get("entry_file", "main.py")

        for fname, content in files_dict.items():
            print(f"  -> Saved workspace/{fname}")
            write_file(fname, content)

        result = test_code(entry_file)

        if result["success"]:
            print("\n" + "=" * 55)
            print("FINAL OUTPUT:")
            print(result["output"])
            print(f"All files saved in: workspace/ (Entry: {entry_file})")
            commit_msg = f"feat: {task[:50]}"
            print(auto_commit_workspace(commit_msg))
            print("=" * 55)
            return
        else:
            error_log = result["output"]
            print(f"Error Details:\n{error_log}")

    print("\nMax retries reached. Could not fix automatically.")


if __name__ == "__main__":
    user_task = input("Apna multi-file coding task likho: ")
    run_dev_team(user_task)

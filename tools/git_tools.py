import os
import subprocess

WORKSPACE_DIR = os.path.abspath("workspace")


def _run_git(args: list, cwd: str = WORKSPACE_DIR) -> dict:
    try:
        result = subprocess.run(
            ["git"] + args,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=15,
        )
        return {
            "success": result.returncode == 0,
            "output": (result.stdout or result.stderr).strip(),
        }
    except FileNotFoundError:
        return {"success": False, "output": "Git installed nahi hai ya PATH mein nahi hai."}
    except Exception as e:
        return {"success": False, "output": str(e)}


def auto_commit_workspace(message: str) -> str:
    if not os.path.exists(os.path.join(WORKSPACE_DIR, ".git")):
        init_res = _run_git(["init"])
        if not init_res["success"]:
            return f"[Git] Init failed: {init_res['output']}"

    _run_git(["add", "."])
    commit_res = _run_git(["commit", "-m", message])

    if commit_res["success"]:
        return f"[Git] Auto-commit successful: '{message}'"
    if "nothing to commit" in commit_res["output"].lower():
        return "[Git] Nothing new to commit."
    return f"[Git] Note: {commit_res['output']}"

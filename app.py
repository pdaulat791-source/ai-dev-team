import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from agents.architect import create_plan
from agents.coder import write_or_fix_project
from agents.tester import test_code
from tools.file_tools import write_file
from tools.git_tools import auto_commit_workspace

load_dotenv()

st.set_page_config(page_title="AI Dev Team", page_icon="🤖", layout="wide")
st.title("🤖 Multi-Agent AI Software Engineer & Debugger")
st.caption("Architect -> Coder/Debugger -> Tester -> Git Auto-Commit")

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("GEMINI_API_KEY .env file mein nahi mili!")
    st.stop()

client = genai.Client(api_key=api_key)

task = st.text_area(
    "Apna multi-file coding task likho:",
    placeholder="Example: Create a multi-file todo app with todo.py and test_todo.py",
    height=100,
)
max_retries = st.slider("Max self-debug retries", 1, 5, 3)

if st.button("🚀 Build & Test Project", type="primary"):
    if not task.strip():
        st.warning("Pehle koi coding task likho!")
        st.stop()

    with st.status("AI Dev Team kaam kar rahi hai...", expanded=True) as status:
        st.write("🧠 **[Architect Agent]** Planning multi-file project...")
        plan = create_plan(client, task)
        with st.expander("Architecture Plan dekho"):
            st.markdown(plan)

        files_dict = None
        error_log = None
        success = False

        for attempt in range(1, max_retries + 1):
            st.write(f"⚙️ **Attempt {attempt}/{max_retries}** — **[Coder Agent]** Writing/Fixing code...")
            project_data = write_or_fix_project(client, task, plan, files_dict, error_log)

            files_dict = project_data.get("files", {})
            entry_file = project_data.get("entry_file", "main.py")

            for fname, content in files_dict.items():
                write_file(fname, content)
                st.write(f"  - Saved `workspace/{fname}`")

            st.write(f"🧪 **[Tester Agent]** Running `{entry_file}`...")
            result = test_code(entry_file)

            if result["success"]:
                st.success("All tests passed!")
                st.subheader("Final Output")
                st.code(result["output"])

                git_msg = auto_commit_workspace(f"feat: {task[:50]}")
                st.info(git_msg)

                st.subheader("Generated Files")
                for fname, content in files_dict.items():
                    with st.expander(f"workspace/{fname}"):
                        st.code(content, language="python")

                status.update(label="Project Complete!", state="complete")
                success = True
                break
            else:
                error_log = result["output"]
                st.warning(f"Attempt {attempt} failed — auto-fixing...")
                with st.expander(f"Error log (Attempt {attempt})"):
                    st.code(error_log)

        if not success:
            status.update(label="Max retries reached", state="error")
            st.error("Automatic fix max retries mein nahi ho paya.")

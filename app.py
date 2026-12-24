import io
import os
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from agents.coder import write_or_fix_project

try:
    from agents.architect import create_plan
except ImportError:
    create_plan = None

try:
    from agents.reviewer import review_code
except ImportError:
    review_code = None

load_dotenv()

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="Multi-Agent AI Software Engineer Pro",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==================== CUSTOM STYLING ====================
st.markdown(
    """
    <style>
        .main-title {
            font-size: 2.2rem;
            font-weight: 800;
            margin-bottom: 0.2rem;
        }
        .sub-title {
            color: #6b7280;
            font-size: 1rem;
            margin-bottom: 1.5rem;
        }
        .stButton>button {
            border-radius: 8px;
            font-weight: 600;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==================== HELPER FUNCTIONS ====================
def get_api_key() -> str:
    if "GEMINI_API_KEY" in st.secrets:
        return st.secrets["GEMINI_API_KEY"]
    return os.getenv("GEMINI_API_KEY", "")


def init_gemini_client(api_key: str):
    try:
        from google import genai
        return genai.Client(api_key=api_key)
    except ImportError:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        return genai.GenerativeModel("gemini-2.5-flash")


def create_zip_bytes(files_dict: dict) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, content in files_dict.items():
            zf.writestr(filename, content)
    buffer.seek(0)
    return buffer.getvalue()


def save_files_to_workspace(files_dict: dict, workspace_dir: Path):
    if workspace_dir.exists():
        shutil.rmtree(workspace_dir)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    for rel_path, content in files_dict.items():
        full_path = workspace_dir / rel_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding="utf-8")


def run_pytest(workspace_dir: Path):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(workspace_dir.resolve())
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-v"],
        cwd=str(workspace_dir.resolve()),
        capture_output=True,
        text=True,
        env=env,
    )
    return result.returncode == 0, result.stdout + "\n" + result.stderr


def run_pipeline(
    client,
    task_text: str,
    model_name: str,
    max_retries: int,
    auto_run_tests: bool,
    base_files: dict,
):
    """नए प्रोजेक्ट, फॉलो-अप एडिट और अपलोडेड फ़ाइल — तीनों के लिए साझा इंजन।"""
    workspace_dir = Path("workspace")
    st.session_state.logs = []
    progress = st.progress(0, text="AI Dev Team शुरू हो रही है...")
    status_box = st.status("⚙️ Multi-Agent Workflow चल रहा है...", expanded=True)

    with status_box:
        # Step 1: Architect
        st.write("🧠 **[Architect Agent]** Planning multi-file architecture...")
        if create_plan and not base_files:
            try:
                plan = create_plan(client, task_text, model_name=model_name)
            except Exception:
                plan = "Create clean modular source files, README.md, and pytest unit tests."
        else:
            plan = "Extend/fix existing files cleanly while keeping all working features, README.md, and pytest tests."
        st.session_state.logs.append(f"Architect Plan: {plan}")
        progress.progress(15, text="Architecture तैयार हो गया...")

        # Step 2: Coder + Tester Loop
        files_dict = dict(base_files)
        error_log = ""
        passed = False

        for attempt in range(1, max_retries + 1):
            st.write(f"💻 **Attempt {attempt}/{max_retries}** — **[Coder Agent]** Writing/Fixing code...")
            try:
                files_dict = write_or_fix_project(
                    client=client,
                    task=task_text,
                    plan=plan,
                    files_dict=files_dict,
                    error_log=error_log,
                    model_name=model_name,
                )
            except Exception as e:
                st.error(f"Coder Agent Error: {e}")
                st.session_state.logs.append(f"Attempt {attempt} Coder Error: {e}")
                break

            save_files_to_workspace(files_dict, workspace_dir)
            st.session_state.generated_files = files_dict
            st.session_state.logs.append(
                f"Attempt {attempt}: Files -> {list(files_dict.keys())}"
            )
            progress.progress(min(20 + attempt * int(55 / max_retries), 80), text=f"Attempt {attempt}: फ़ाइलें सेव...")

            if not auto_run_tests:
                passed = True
                st.session_state.last_test_output = "Auto-testing disabled by user."
                break

            st.write("🧪 **[Tester Agent]** Running automated pytest suite...")
            passed, test_output = run_pytest(workspace_dir)
            st.session_state.last_test_output = test_output

            if passed:
                st.success(f"✅ Attempt {attempt}/{max_retries}: All tests passed!")
                st.session_state.logs.append(f"Attempt {attempt}: All tests PASSED.")
                break
            else:
                st.warning(f"❌ Attempt {attempt}/{max_retries}: Tests failed. Auto-debugging...")
                st.session_state.logs.append(f"Attempt {attempt}: Tests FAILED. Retrying...")
                error_log = test_output

        # Step 3: Reviewer Agent (4th Agent)
        review_data = None
        if review_code and files_dict:
            st.write("🔒 **[Reviewer Agent]** Auditing code quality & security...")
            review_data = review_code(client, task_text, files_dict, model_name=model_name)
            st.session_state.review_data = review_data
            st.session_state.logs.append(
                f"Reviewer Score: {review_data.get('score', '—')}/100 ({review_data.get('grade', '—')})"
            )

        st.session_state.test_passed = passed

        # Step 4: Save to Project History
        if files_dict:
            st.session_state.project_history.insert(
                0,
                {
                    "title": task_text.strip().splitlines()[0][:50],
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "passed": passed,
                    "score": review_data.get("score", "—") if review_data else "—",
                    "files": dict(files_dict),
                },
            )
            st.session_state.project_history = st.session_state.project_history[:10]

        progress.progress(100, text="प्रक्रिया पूरी हुई!")
        status_box.update(
            label="✅ प्रोजेक्ट सफलतापूर्वक बन गया!" if passed else "⚠️ कुछ टेस्ट फेल हुए — लॉग देखें।",
            state="complete" if passed else "error",
            expanded=False,
        )


# ==================== SESSION STATE ====================
if "generated_files" not in st.session_state:
    st.session_state.generated_files = {}
if "logs" not in st.session_state:
    st.session_state.logs = []
if "test_passed" not in st.session_state:
    st.session_state.test_passed = None
if "last_test_output" not in st.session_state:
    st.session_state.last_test_output = ""
if "task_input" not in st.session_state:
    st.session_state.task_input = ""
if "review_data" not in st.session_state:
    st.session_state.review_data = None
if "project_history" not in st.session_state:
    st.session_state.project_history = []

# ==================== SIDEBAR ====================
with st.sidebar:
    st.header("⚙️ Control Panel")

    api_key = get_api_key()
    if api_key and api_key != "test":
        st.success("✅ GEMINI_API_KEY Connected")
    else:
        st.warning("⚠️ Valid API Key not found")
        api_key = st.text_input("Enter Gemini API Key", type="password")

    st.divider()
    model_name = st.selectbox("🧠 AI Model", ["gemini-2.5-flash", "gemini-2.5-pro"], index=0)
    max_retries = st.slider("🔁 Max Self-Debug Retries", 1, 5, 3)
    auto_run_tests = st.toggle("🧪 Auto-Run Pytest", value=True)

    # Feature 4: Upload Existing File
    st.divider()
    st.subheader("📂 Upload Existing File")
    uploaded_files = st.file_uploader(
        "अपनी पुरानी .py फ़ाइल अपलोड करके बग फिक्स/टेस्ट करवाओ:",
        type=["py", "txt", "md"],
        accept_multiple_files=True,
    )

    # Quick Templates
    st.divider()
    st.subheader("⚡ Quick Task Templates")
    templates = {
        "💰 Expense Tracker": (
            "Create a multi-file Python Expense Tracker module with tracker.py "
            "(add_expense, get_total, get_total_by_category, get_highest_expense) and test_tracker.py."
        ),
        "🔐 Password Generator": (
            "Create a Python password generator and strength checker in password_tool.py "
            "with pytest tests in test_password_tool.py."
        ),
        "🧮 Advanced Calculator": (
            "Create a modular calculator in calc.py with add, subtract, multiply, divide "
            "(raise ZeroDivisionError on divide by zero) and test_calc.py."
        ),
    }
    for label, prompt_text in templates.items():
        if st.button(label, use_container_width=True):
            st.session_state.task_input = prompt_text

    # Feature 5: Project History in Sidebar
    if st.session_state.project_history:
        st.divider()
        st.subheader("📜 Project History")
        for idx, item in enumerate(st.session_state.project_history):
            icon = "✅" if item["passed"] else "❌"
            with st.expander(f"{icon} {item['title']} ({item['time']})"):
                st.write(f"Quality Score: **{item['score']}/100**")
                st.download_button(
                    "📦 Download .ZIP",
                    data=create_zip_bytes(item["files"]),
                    file_name=f"project_{idx + 1}.zip",
                    mime="application/zip",
                    key=f"hist_dl_{idx}",
                    use_container_width=True,
                )

    st.divider()
    if st.button("🗑️ Clear Workspace & History", use_container_width=True):
        if Path("workspace").exists():
            shutil.rmtree(Path("workspace"))
        st.session_state.generated_files = {}
        st.session_state.logs = []
        st.session_state.test_passed = None
        st.session_state.last_test_output = ""
        st.session_state.review_data = None
        st.session_state.project_history = []
        st.rerun()

# ==================== MAIN HEADER ====================
st.markdown(
    '<div class="main-title">🤖 Multi-Agent AI Software Engineer & Debugger Pro</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-title">Architect → Coder → Tester → Security Reviewer • Multilingual • Follow-Up Editing</div>',
    unsafe_allow_html=True,
)

# ==================== INPUT SECTION ====================
task = st.text_area(
    "📝 Apna coding task likho (Hindi, Hinglish, English, Japanese आदि):",
    value=st.session_state.task_input,
    height=120,
    placeholder="Example: Create a student marks calculator with pytest tests...",
)

col_run, col_zip = st.columns([2, 1])
with col_run:
    run_clicked = st.button("🚀 Build & Test Project", type="primary", use_container_width=True)
with col_zip:
    if st.session_state.generated_files:
        st.download_button(
            label="📦 Download All (.ZIP)",
            data=create_zip_bytes(st.session_state.generated_files),
            file_name="ai_generated_project.zip",
            mime="application/zip",
            use_container_width=True,
        )

if run_clicked:
    if not task.strip():
        st.error("कृपया पहले कोई कोडिंग टास्क लिखें।")
    elif not api_key:
        st.error("GEMINI_API_KEY नहीं मिली।")
    else:
        base_files = {}
        if uploaded_files:
            for uf in uploaded_files:
                base_files[uf.name] = uf.read().decode("utf-8", errors="ignore")
        client = init_gemini_client(api_key)
        run_pipeline(client, task, model_name, max_retries, auto_run_tests, base_files)

# ==================== RESULTS DASHBOARD ====================
if st.session_state.generated_files or st.session_state.logs:
    st.divider()

    # Metrics Row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📄 Files Generated", len(st.session_state.generated_files))
    status_label = (
        "✅ Passed"
        if st.session_state.test_passed is True
        else ("❌ Failed" if st.session_state.test_passed is False else "—")
    )
    m2.metric("🧪 Test Status", status_label)
    score_val = (
        f"{st.session_state.review_data.get('score', '—')}/100 ({st.session_state.review_data.get('grade', '')})"
        if st.session_state.review_data
        else "—"
    )
    m3.metric("🔒 Quality Score", score_val)
    m4.metric("🧠 Active Model", model_name)

    # Feature 1: Interactive Follow-Up Editing Box
    st.markdown("#### 💬 Refine / Add Feature (मौजूदा कोड में नया बदलाव जोड़ें)")
    followup_col1, followup_col2 = st.columns([4, 1])
    with followup_col1:
        followup_text = st.text_input(
            "Follow-up instruction",
            placeholder="उदाहरण: इसमें ग्रेड (A, B, C) निकालने वाला फंक्शन भी जोड़ दो...",
            label_visibility="collapsed",
        )
    with followup_col2:
        followup_clicked = st.button("✨ Update Code", use_container_width=True)

    if followup_clicked:
        if not followup_text.strip():
            st.warning("कृपया कोई बदलाव लिखें।")
        elif not api_key:
            st.error("GEMINI_API_KEY नहीं मिली।")
        else:
            client = init_gemini_client(api_key)
            run_pipeline(
                client,
                followup_text,
                model_name,
                max_retries,
                auto_run_tests,
                st.session_state.generated_files,
            )

    # Tabs
    tab_code, tab_readme, tab_review, tab_tests, tab_logs = st.tabs(
        ["💻 Generated Code", "📝 README.md", "🔒 Quality Review", "🧪 Test Output", "📋 Agent Logs"]
    )

    with tab_code:
        for fname, code in st.session_state.generated_files.items():
            if fname.lower() == "readme.md":
                continue
            with st.expander(f"📄 workspace/{fname}", expanded=True):
                st.download_button(
                    label=f"⬇️ Download {fname}",
                    data=code,
                    file_name=fname.split("/")[-1],
                    mime="text/plain",
                    key=f"dl_{fname}",
                )
                st.code(code, language="python" if fname.endswith(".py") else "text")

    with tab_readme:
        readme_content = st.session_state.generated_files.get("README.md")
        if readme_content:
            st.markdown(readme_content)
        else:
            st.info("इस प्रोजेक्ट के लिए README.md अभी उपलब्ध नहीं है।")

    with tab_review:
        rd = st.session_state.review_data
        if rd:
            st.subheader(f"Score: {rd.get('score', '—')}/100  |  Grade: {rd.get('grade', '—')}")
            st.write(rd.get("summary", ""))
            col_s, col_i = st.columns(2)
            with col_s:
                st.markdown("**✅ Strengths**")
                for s in rd.get("strengths", []):
                    st.write(f"- {s}")
            with col_i:
                st.markdown("**💡 Suggested Improvements**")
                for imp in rd.get("improvements", []):
                    st.write(f"- {imp}")
        else:
            st.info("अभी तक कोई क्वालिटी रिव्यू उपलब्ध नहीं है।")

    with tab_tests:
        if st.session_state.last_test_output:
            st.code(st.session_state.last_test_output, language="bash")
        else:
            st.info("अभी तक कोई टेस्ट आउटपुट नहीं है।")

    with tab_logs:
        for line in st.session_state.logs:
            st.write(f"• {line}")

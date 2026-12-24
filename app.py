import io
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# अपने प्रोजेक्ट के एजेंट्स को इम्पोर्ट करो
from agents.coder import write_or_fix_project

try:
    from agents.architect import create_plan
except ImportError:
    create_plan = None

load_dotenv()

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="Multi-Agent AI Software Engineer",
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
    """Streamlit Secrets या .env से API Key सुरक्षित तरीके से लाता है।"""
    if "GEMINI_API_KEY" in st.secrets:
        return st.secrets["GEMINI_API_KEY"]
    return os.getenv("GEMINI_API_KEY", "")


def init_gemini_client(api_key: str):
    """नई (google-genai) या पुरानी (google-generativeai) SDK दोनों सपोर्ट करता है।"""
    try:
        from google import genai
        return genai.Client(api_key=api_key)
    except ImportError:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        return genai.GenerativeModel("gemini-2.5-flash")


def create_zip_bytes(files_dict: dict) -> bytes:
    """सभी जनरेट की गई फ़ाइलों को मेमोरी में ZIP बनाता है।"""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, content in files_dict.items():
            zf.writestr(filename, content)
    buffer.seek(0)
    return buffer.getvalue()


def save_files_to_workspace(files_dict: dict, workspace_dir: Path):
    """पुराने workspace को साफ़ करके सिर्फ़ नए प्रोजेक्ट की फ़ाइलें सेव करता है।"""
    if workspace_dir.exists():
        shutil.rmtree(workspace_dir)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    for rel_path, content in files_dict.items():
        full_path = workspace_dir / rel_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding="utf-8")


def run_pytest(workspace_dir: Path):
    """workspace/ के अंदर जाकर pytest चलाता है ताकि ImportError न आए।"""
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

# ==================== SIDEBAR (SETTINGS & TEMPLATES) ====================
with st.sidebar:
    st.header("⚙️ Control Panel")

    api_key = get_api_key()
    if api_key and api_key != "test":
        st.success("✅ GEMINI_API_KEY Connected")
    else:
        st.warning("⚠️ Valid API Key not found in Secrets/.env")
        api_key = st.text_input("Enter Gemini API Key (optional)", type="password")

    st.divider()

    model_name = st.selectbox(
        "🧠 AI Model",
        ["gemini-2.5-flash", "gemini-2.5-pro"],
        index=0,
        help="Flash तेज़ है, Pro जटिल कोडिंग के लिए बेहतर है।",
    )

    max_retries = st.slider(
        "🔁 Max Self-Debug Retries",
        min_value=1,
        max_value=5,
        value=3,
    )

    auto_run_tests = st.toggle("🧪 Auto-Run Pytest", value=True)

    st.divider()
    st.subheader("⚡ Quick Task Templates")

    templates = {
        "💰 Expense Tracker": (
            "Create a multi-file Python Expense Tracker module with:\n"
            "1. tracker.py: add_expense(title, amount, category), get_total(), "
            "get_total_by_category(category), and get_highest_expense(). Handle invalid amounts with ValueError.\n"
            "2. test_tracker.py: comprehensive pytest tests covering normal, empty state, and ValueError cases."
        ),
        "🔐 Password Generator": (
            "Create a Python password generator and strength checker:\n"
            "1. password_tool.py: generate_password(length, use_symbols) and check_strength(password).\n"
            "2. test_password_tool.py: pytest tests covering length, symbols, and strength ratings."
        ),
        "🧮 Advanced Calculator": (
            "Create a modular calculator in calc.py with add, subtract, multiply, divide "
            "(raise ZeroDivisionError on divide by zero) and complete unit tests in test_calc.py."
        ),
    }

    for label, prompt_text in templates.items():
        if st.button(label, use_container_width=True):
            st.session_state.task_input = prompt_text

    st.divider()
    if st.button("🗑️ Clear Workspace & History", use_container_width=True):
        workspace_dir = Path("workspace")
        if workspace_dir.exists():
            shutil.rmtree(workspace_dir)
        st.session_state.generated_files = {}
        st.session_state.logs = []
        st.session_state.test_passed = None
        st.session_state.last_test_output = ""
        st.rerun()

# ==================== MAIN HEADER ====================
st.markdown(
    '<div class="main-title">🤖 Multi-Agent AI Software Engineer & Debugger</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-title">Architect → Coder/Debugger → Tester • Multilingual & Self-Healing</div>',
    unsafe_allow_html=True,
)

# ==================== INPUT SECTION ====================
task = st.text_area(
    "📝 Apna multi-file coding task likho (Hindi, Hinglish, English, Japanese आदि):",
    value=st.session_state.task_input,
    height=130,
    placeholder="Example: Create a multi-file todo app with todo.py and test_todo.py...",
)

col_run, col_zip = st.columns([2, 1])
with col_run:
    run_clicked = st.button("🚀 Build & Test Project", type="primary", use_container_width=True)

with col_zip:
    if st.session_state.generated_files:
        zip_bytes = create_zip_bytes(st.session_state.generated_files)
        st.download_button(
            label="📦 Download All (.ZIP)",
            data=zip_bytes,
            file_name="ai_generated_project.zip",
            mime="application/zip",
            use_container_width=True,
        )

# ==================== EXECUTION ENGINE ====================
if run_clicked:
    if not task.strip():
        st.error("कृपया पहले कोई कोडिंग टास्क लिखें या साइडबार से टेम्पलेट चुनें।")
    elif not api_key:
        st.error("GEMINI_API_KEY नहीं मिली। कृपया Streamlit Secrets या साइडबार में API Key डालें।")
    else:
        st.session_state.logs = []
        st.session_state.generated_files = {}
        st.session_state.test_passed = None
        st.session_state.last_test_output = ""

        workspace_dir = Path("workspace")
        client = init_gemini_client(api_key)

        progress = st.progress(0, text="AI Dev Team शुरू हो रही है...")
        status_box = st.status("⚙️ Multi-Agent Workflow चल रहा है...", expanded=True)

        with status_box:
            # Step 1: Architect
            st.write("🧠 **[Architect Agent]** Planning multi-file architecture...")
            if create_plan:
                try:
                    plan = create_plan(client, task, model_name=model_name)
                except Exception:
                    plan = "Create clean modular source files and pytest unit tests."
            else:
                plan = "Create clean modular source files and pytest unit tests."
            st.session_state.logs.append(f"Architect Plan: {plan}")
            progress.progress(20, text="Architecture तैयार हो गया...")

            # Step 2: Coder + Tester Loop
            files_dict = {}
            error_log = ""
            passed = False

            for attempt in range(1, max_retries + 1):
                st.write(f"💻 **Attempt {attempt}/{max_retries}** — **[Coder Agent]** Writing/Fixing code...")
                try:
                    files_dict = write_or_fix_project(
                        client=client,
                        task=task,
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
                    f"Attempt {attempt}: Generated files {list(files_dict.keys())}"
                )
                progress.progress(
                    min(20 + attempt * int(60 / max_retries), 85),
                    text=f"Attempt {attempt}: फ़ाइलें सेव हो गईं...",
                )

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

            st.session_state.test_passed = passed
            progress.progress(100, text="प्रक्रिया पूरी हुई!")
            status_box.update(
                label="✅ प्रोजेक्ट सफलतापूर्वक बन गया!" if passed else "⚠️ कुछ टेस्ट फेल हुए — लॉग देखें।",
                state="complete" if passed else "error",
                expanded=False,
            )

# ==================== RESULTS DASHBOARD (TABS) ====================
if st.session_state.generated_files or st.session_state.logs:
    st.divider()

    m1, m2, m3 = st.columns(3)
    m1.metric("📄 Files Generated", len(st.session_state.generated_files))
    status_label = (
        "✅ Passed"
        if st.session_state.test_passed is True
        else ("❌ Failed" if st.session_state.test_passed is False else "—")
    )
    m2.metric("🧪 Test Status", status_label)
    m3.metric("🧠 Active Model", model_name)

    tab_code, tab_tests, tab_logs = st.tabs(
        ["💻 Generated Code", "🧪 Test Output", "📋 Agent Logs"]
    )

    with tab_code:
        for fname, code in st.session_state.generated_files.items():
            with st.expander(f"📄 workspace/{fname}", expanded=True):
                st.download_button(
                    label=f"⬇️ Download {fname}",
                    data=code,
                    file_name=fname.split("/")[-1],
                    mime="text/plain",
                    key=f"dl_{fname}",
                )
                st.code(code, language="python" if fname.endswith(".py") else "text")

    with tab_tests:
        if st.session_state.last_test_output:
            st.code(st.session_state.last_test_output, language="bash")
        else:
            st.info("अभी तक कोई टेस्ट आउटपुट नहीं है।")

    with tab_logs:
        for line in st.session_state.logs:
            st.write(f"• {line}")
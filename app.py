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

st.set_page_config(
    page_title="DK AI Studio - Autonomous Software Engineer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(
    """
    <style>
        .stApp { background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%); color: #0f172a; }
        section[data-testid="stSidebar"] { background: #f8fafc; border-right: 1px solid #e2e8f0; }
        section[data-testid="stSidebar"] * { color: #0f172a; }
        header[data-testid="stHeader"] { background: transparent; }
        .dk-brand { background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: #fff !important; padding: 16px 18px; border-radius: 14px; margin-bottom: 14px; box-shadow: 0 6px 18px rgba(15,23,42,0.12); }
        .dk-brand-title { font-size: 1.2rem; font-weight: 800; color: #fff !important; margin: 0; }
        .dk-brand-sub { font-size: 0.72rem; color: #cbd5e1 !important; letter-spacing: 0.08em; text-transform: uppercase; margin-top: 2px; }
        .hero-badge { display: inline-block; padding: 5px 14px; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: #0f172a; background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 999px; margin-bottom: 12px; }
        .main-title { font-size: 2.35rem; font-weight: 800; letter-spacing: -0.02em; color: #0f172a; margin-bottom: 0.35rem; line-height: 1.2; }
        .sub-title { color: #475569; font-size: 0.98rem; margin-bottom: 1.8rem; }
        div[data-testid="stMetric"] { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 16px 20px; box-shadow: 0 4px 16px rgba(15,23,42,0.05); }
        div[data-testid="stMetricLabel"] { color: #64748b !important; font-size: 0.8rem !important; text-transform: uppercase; }
        div[data-testid="stMetricValue"] { color: #0f172a !important; font-weight: 700 !important; }
        .stTextArea textarea, .stTextInput input { background-color: #fff !important; border: 1px solid #cbd5e1 !important; border-radius: 12px !important; color: #0f172a !important; }
        .stButton > button[kind="primary"] { background: linear-gradient(135deg, #0f172a 0%, #334155 100%) !important; color: #fff !important; border: none !important; border-radius: 10px !important; font-weight: 600 !important; padding: 0.65rem 1.2rem !important; }
        .stButton > button:not([kind="primary"]), .stDownloadButton > button { background: #fff !important; color: #0f172a !important; border: 1px solid #cbd5e1 !important; border-radius: 10px !important; font-weight: 500 !important; }
        .stTabs [data-baseweb="tab-list"] { gap: 8px; background: #f1f5f9; padding: 6px; border-radius: 12px; border: 1px solid #e2e8f0; }
        .stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 8px 16px; color: #475569; font-weight: 500; }
        .stTabs [aria-selected="true"] { background: #fff !important; color: #0f172a !important; box-shadow: 0 2px 6px rgba(15,23,42,0.06); }
        hr { border-color: #e2e8f0 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)
def get_api_key() -> str:
    if "GEMINI_API_KEY" in st.secrets:
        return st.secrets["GEMINI_API_KEY"]
    return os.getenv("GEMINI_API_KEY", "")

def init_ai_client(api_key: str):
    try:
        from google import genai
        return genai.Client(api_key=api_key)
    except ImportError:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        return genai.GenerativeModel("gemini-2.5-flash")

def create_zip_bytes(files_dict: dict) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn, ct in files_dict.items():
            zf.writestr(fn, ct)
    buf.seek(0)
    return buf.getvalue()

def save_files_to_workspace(files_dict: dict, workspace_dir: Path):
    if workspace_dir.exists():
        shutil.rmtree(workspace_dir)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    for rel, ct in files_dict.items():
        fp = workspace_dir / rel
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(ct, encoding="utf-8")

def run_pytest(workspace_dir: Path):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(workspace_dir.resolve())
    r = subprocess.run([sys.executable, "-m", "pytest", "-v"], cwd=str(workspace_dir.resolve()), capture_output=True, text=True, env=env)
    return r.returncode == 0, r.stdout + "\n" + r.stderr

def run_pipeline(client, task_text, model_name, max_retries, auto_run_tests, base_files):
    workspace_dir = Path("workspace")
    st.session_state.logs = []
    progress = st.progress(0, text="DK AI Dev Team शुरू हो रही है...")
    status_box = st.status("⚙️ Multi-Agent Workflow चल रहा है...", expanded=True)
    with status_box:
        st.write("🧠 **[Architect Agent]** Planning...")
        plan = create_plan(client, task_text, model_name=model_name) if (create_plan and not base_files) else "Extend/fix existing files cleanly with README.md and pytest tests."
        st.session_state.logs.append(f"Architect Plan: {plan}")
        progress.progress(15, text="Architecture तैयार...")
        files_dict, error_log, passed = dict(base_files), "", False
        for attempt in range(1, max_retries + 1):
            st.write(f"💻 **Attempt {attempt}/{max_retries}** — **[Coder Agent]** Working...")
            try:
                files_dict = write_or_fix_project(client=client, task=task_text, plan=plan, files_dict=files_dict, error_log=error_log, model_name=model_name)
            except Exception as e:
                st.error(f"Coder Error: {e}")
                break
            save_files_to_workspace(files_dict, workspace_dir)
            st.session_state.generated_files = files_dict
            st.session_state.logs.append(f"Attempt {attempt}: {list(files_dict.keys())}")
            progress.progress(min(20 + attempt * int(55 / max_retries), 80), text=f"Attempt {attempt} saved...")
            if not auto_run_tests:
                passed = True
                break
            st.write("🧪 **[Tester Agent]** Running pytest...")
            passed, test_output = run_pytest(workspace_dir)
            st.session_state.last_test_output = test_output
            if passed:
                st.success(f"✅ Attempt {attempt}: Passed!")
                break
            else:
                st.warning(f"❌ Attempt {attempt}: Failed, retrying...")
                error_log = test_output
        review_data = None
        if review_code and files_dict:
            st.write("🔒 **[Reviewer Agent]** Auditing...")
            review_data = review_code(client, task_text, files_dict, model_name=model_name)
            st.session_state.review_data = review_data
        st.session_state.test_passed = passed
        if files_dict:
            st.session_state.project_history.insert(0, {"title": task_text.strip().splitlines()[0][:50], "time": datetime.now().strftime("%H:%M:%S"), "passed": passed, "score": review_data.get("score", "—") if review_data else "—", "files": dict(files_dict)})
            st.session_state.project_history = st.session_state.project_history[:10]
        progress.progress(100, text="पूरी हुई!")
        status_box.update(label="✅ प्रोजेक्ट तैयार!" if passed else "⚠️ टेस्ट फेल हुए।", state="complete" if passed else "error", expanded=False)
for k, v in [("generated_files", {}), ("logs", []), ("test_passed", None), ("last_test_output", ""), ("task_input", ""), ("review_data", None), ("project_history", [])]:
    if k not in st.session_state:
        st.session_state[k] = v

with st.sidebar:
    st.markdown('<div class="dk-brand"><div class="dk-brand-title">⚡ DK AI Studio</div><div class="dk-brand-sub">Autonomous Engineering Suite</div></div>', unsafe_allow_html=True)
    api_key = get_api_key()
    if api_key and api_key != "test":
        st.success("● DK AI Engine Online")
    else:
        st.warning("DK AI Key Required")
        api_key = st.text_input("Enter DK AI Key", type="password")
    st.divider()
    model_map = {"DK AI Core (Fast)": "gemini-2.5-flash", "DK AI Pro (Deep Reasoning)": "gemini-2.5-pro"}
    selected_engine = st.selectbox("DK AI Engine", list(model_map.keys()), index=0)
    model_name = model_map[selected_engine]
    max_retries = st.slider("Auto-Debug Retries", 1, 5, 3)
    auto_run_tests = st.toggle("Auto-Run Pytest Suite", value=True)
    st.divider()
    uploaded_files = st.file_uploader("Upload .py / .txt / .md:", type=["py", "txt", "md"], accept_multiple_files=True)
    st.divider()
    for label, pt in {
        "💰 Expense Tracker": "Create a Python Expense Tracker with tracker.py and test_tracker.py.",
        "🔐 Password Generator": "Create a Python password generator in password_tool.py with pytest tests.",
        "🧮 Calculator": "Create a calculator in calc.py with pytest tests.",
    }.items():
        if st.button(label, use_container_width=True):
            st.session_state.task_input = pt
    if st.session_state.project_history:
        st.divider()
        for idx, item in enumerate(st.session_state.project_history):
            with st.expander(f"{'✅' if item['passed'] else '❌'} {item['title']} ({item['time']})"):
                st.write(f"Score: **{item['score']}/100**")
                st.download_button("📦 Download .ZIP", data=create_zip_bytes(item["files"]), file_name=f"project_{idx+1}.zip", mime="application/zip", key=f"hdl_{idx}", use_container_width=True)
    st.divider()
    if st.button("🗑️ Clear Workspace", use_container_width=True):
        if Path("workspace").exists():
            shutil.rmtree(Path("workspace"))
        for k in ["generated_files", "logs", "project_history"]:
            st.session_state[k] = {} if k == "generated_files" else []
        st.session_state.test_passed, st.session_state.last_test_output, st.session_state.review_data = None, "", None
        st.rerun()
st.markdown('<div class="hero-badge">DK AI Enterprise Suite • Pro</div>', unsafe_allow_html=True)
st.markdown('<div class="main-title">AI Software Engineer & Debugger</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Architect → Coder → Tester → Security Reviewer • Multilingual • Follow-Up Editing</div>', unsafe_allow_html=True)
task = st.text_area("Apna coding task likho (Hindi, Hinglish, English आदि):", value=st.session_state.task_input, height=120)
c1, c2 = st.columns([2.2, 1])
with c1:
    run_clicked = st.button("🚀 Build & Test Project", type="primary", use_container_width=True)
with c2:
    if st.session_state.generated_files:
        st.download_button("📦 Download (.ZIP)", data=create_zip_bytes(st.session_state.generated_files), file_name="dk_ai_project.zip", mime="application/zip", use_container_width=True)
if run_clicked and task.strip() and api_key:
    bf = {uf.name: uf.read().decode("utf-8", errors="ignore") for uf in uploaded_files} if uploaded_files else {}
    run_pipeline(init_ai_client(api_key), task, model_name, max_retries, auto_run_tests, bf)
if st.session_state.generated_files or st.session_state.logs:
    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    rd = st.session_state.review_data
    m1.metric("Files", len(st.session_state.generated_files))
    m2.metric("Tests", "✅ Passed" if st.session_state.test_passed is True else ("❌ Failed" if st.session_state.test_passed is False else "—"))
    m3.metric("Score", f"{rd.get('score', '—')}/100" if rd else "—")
    m4.metric("Active Engine", selected_engine)
    f1, f2 = st.columns([4, 1])
    with f1:
        ft = st.text_input("Refine", placeholder="मौजूदा कोड में नया बदलाव लिखें...", label_visibility="collapsed")
    with f2:
        if st.button("✨ Update", use_container_width=True) and ft.strip() and api_key:
            run_pipeline(init_ai_client(api_key), ft, model_name, max_retries, auto_run_tests, st.session_state.generated_files)
    t1, t2, t3, t4, t5 = st.tabs(["💻 Code", "📝 README", "🔒 Review", "🧪 Tests", "📋 Logs"])
    with t1:
        for fn, cd in st.session_state.generated_files.items():
            if fn.lower() != "readme.md":
                with st.expander(f"📄 workspace/{fn}", expanded=True):
                    st.download_button(f"⬇️ {fn}", data=cd, file_name=fn.split("/")[-1], key=f"dl_{fn}")
                    st.code(cd, language="python" if fn.endswith(".py") else "text")
    with t2:
        st.markdown(st.session_state.generated_files.get("README.md", "README.md उपलब्ध नहीं है।"))
    with t3:
        if rd:
            st.subheader(f"Score: {rd.get('score', '—')}/100 | Grade: {rd.get('grade', '—')}")
            st.write(rd.get("summary", ""))
            for s in rd.get("strengths", []):
                st.write(f"- {s}")
    with t4:
        st.code(st.session_state.last_test_output, language="bash") if st.session_state.last_test_output else st.info("कोई टेस्ट आउटपुट नहीं।")
    with t5:
        for line in st.session_state.logs:
            st.write(f"• {line}")

import io, zipfile
from pathlib import Path as _P
ws = _P("workspace")
if ws.exists() and any(ws.iterdir()):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in ws.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(ws))
    st.sidebar.download_button(
        label="📦 Download Project (ZIP)",
        data=buf.getvalue(),
        file_name="dk_ai_project.zip",
        mime="application/zip",
        use_container_width=True
    )

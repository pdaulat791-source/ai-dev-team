import streamlit as st
import requests

st.set_page_config(page_title="DK AI Studio", page_icon="DK", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }

  /* Exact ChatGPT Mobile AMOLED Black Theme */
  .stApp { background-color: #000000 !important; color: #f5f5f5 !important; }
  #MainMenu, footer { visibility: hidden; }
  header[data-testid="stHeader"] { background: transparent !important; }
  .block-container { padding-top: 1.5rem; max-width: 780px; }

  /* Sidebar: #171717 Charcoal */
  section[data-testid="stSidebar"] {
    background-color: #171717 !important;
    border-right: 1px solid #262626;
  }
  section[data-testid="stSidebar"] * { color: #ececec !important; }
  .cg-brand { font-size: 22px; font-weight: 700; color: #ffffff !important; padding: 6px 4px 16px 4px; }
  section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
  section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent !important; border: none !important; border-radius: 10px;
    padding: 10px 12px; font-size: 14.5px; font-weight: 500; width: 100%; transition: 0.15s;
  }
  section[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background-color: #212121 !important; }
  section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background-color: #2a2a2a !important; color: #ffffff !important; font-weight: 600;
  }

  /* Bottom Sidebar Chat Pill + DP Avatar */
  .cg-bottom-bar { display: flex; align-items: center; justify-content: space-between; margin-top: 24px; padding-top: 14px; border-top: 1px solid #262626; }
  .cg-dp {
    width: 36px; height: 36px; border-radius: 50%; background: #f59e0b; color: #000000 !important;
    font-weight: 700; font-size: 13px; display: flex; align-items: center; justify-content: center;
  }

  /* Pill Buttons */
  .stButton > button {
    background-color: #212121 !important; color: #ffffff !important;
    border: 1px solid #333333 !important; border-radius: 999px !important;
    font-weight: 500 !important; padding: 8px 18px !important;
  }
  .stButton > button:hover { background-color: #2f2f2f !important; border-color: #444 !important; }
  .stButton > button[kind="primary"] {
    background-color: #3b82f6 !important; color: #ffffff !important;
    border: none !important; border-radius: 999px !important; font-weight: 600 !important;
  }
  .stButton > button[kind="primary"]:hover { background-color: #2563eb !important; }

  /* Pill Input Box */
  .stApp label, .stApp label p, .stApp div[data-testid="stRadio"] label, .stApp div[data-testid="stRadio"] p, .stApp div[data-testid="stWidgetLabel"] p {
    color: #f5f5f5 !important; font-weight: 500 !important;
  }
  .stApp div[data-baseweb="input"], .stApp div[data-baseweb="base-input"] {
    background-color: #1f1f1f !important;
    border: 1px solid #333333 !important;
    border-radius: 999px !important;
    overflow: hidden !important;
  }
  .stApp input {
    background-color: #1f1f1f !important; color: #f5f5f5 !important;
    border: none !important; padding: 12px 18px !important;
  }
  .stApp textarea, .stApp div[data-baseweb="select"] > div {
    background-color: #1f1f1f !important; color: #f5f5f5 !important;
    border: 1px solid #333333 !important; border-radius: 18px !important; padding: 12px 16px !important;
  }
  /* Force sidebar toggle arrow visible & white */
  button[kind="header"], [data-testid="collapsedControl"] {
    color: #ffffff !important; background: #1f1f1f !important; border-radius: 50% !important;
  }
  .stApp textarea::placeholder { color: #8e8e8e !important; }

  /* Top Upgrade Pill Look */
  .cg-pill-top {
    display: inline-block; background: #1f2937; color: #93c5fd; border: 1px solid #374151;
    border-radius: 999px; padding: 6px 14px; font-size: 13px; font-weight: 600; margin-bottom: 18px;
  }
</style>
""", unsafe_allow_html=True)

PAGES = ["Overview", "Live AI Avatar (Anam)", "Live Testing", "AI Agents"]
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Overview"

with st.sidebar:
    st.markdown('<div class="cg-brand">DK AI Studio</div>', unsafe_allow_html=True)
    selected = st.radio(
        "Navigation",
        PAGES,
        index=PAGES.index(st.session_state.nav_page),
        label_visibility="collapsed"
    )
    if selected != st.session_state.nav_page:
        st.session_state.nav_page = selected
        st.rerun()

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns([2.2, 1])
    with c1:
        if st.button("✎  Chat", type="primary", use_container_width=True):
            st.session_state.nav_page = "AI Agents"
            st.rerun()
    with c2:
        st.markdown('<div class="cg-dp">DP</div>', unsafe_allow_html=True)

page = st.session_state.nav_page

if page == "Overview":
    st.markdown('<div class="cg-pill-top">✦ Gemini 2.5 Flash</div>', unsafe_allow_html=True)
    st.markdown("<div style='height:22vh;'></div>", unsafe_allow_html=True)
    ic1, ic2 = st.columns([5, 1.1])
    with ic1:
        quick_prompt = st.text_input("Ask DK AI", placeholder="+  Ask DK AI anything...", label_visibility="collapsed")
    with ic2:
        ask_clicked = st.button("↑", type="primary", use_container_width=True)
    if ask_clicked and quick_prompt.strip():
        st.session_state.prefill_task = quick_prompt
        st.session_state.nav_page = "AI Agents"
        st.rerun()

elif page == "AI Agents":
    st.markdown('<div class="cg-pill-top">✦ AI Agents • Gemini 2.5 Flash</div>', unsafe_allow_html=True)

    api_key = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
    if not api_key:
        st.error("⚠️ Streamlit Secrets mein GEMINI_API_KEY (ya GOOGLE_API_KEY) nahi mili!")
        st.stop()

    def call_gemini(system_role, user_prompt):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key.strip()}"
        payload = {"contents": [{"parts": [{"text": f"Role: {system_role}\n\nTask:\n{user_prompt}"}]}]}
        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]

    mode = st.radio("Mode", ["Full Team Pipeline (All 4 Agents)", "Single Agent Mode"], horizontal=True)
    if mode == "Single Agent Mode":
        selected_agent = st.selectbox("Choose Agent", ["Architect Agent", "Coder Agent", "Reviewer Agent", "Tester Agent"])

    default_text = st.session_state.pop("prefill_task", "")
    task_input = st.text_area("Message", value=default_text, height=110, placeholder="+ Ask DK AI...", label_visibility="collapsed")

    if st.button("Send ↑", type="primary"):
        if not task_input.strip():
            st.warning("Pehle koi task ya code likhein!")
        else:
            roles = {
                "Architect Agent": "You are a Senior Software Architect. Design a clean system architecture, folder structure, tech stack, and step-by-step plan.",
                "Coder Agent": "You are a Principal Software Engineer. Write clean, production-ready, well-commented code.",
                "Reviewer Agent": "You are a Security & Code Reviewer. Identify bugs, edge cases, security risks, and exact fixes.",
                "Tester Agent": "You are a QA Automation Engineer. Write comprehensive unit tests (pytest) and edge-case scenarios."
            }
            results = {}
            prog = st.progress(0)
            status = st.empty()
            try:
                if mode == "Full Team Pipeline (All 4 Agents)":
                    status.info("Architect Agent...")
                    results["Architect"] = call_gemini(roles["Architect Agent"], task_input)
                    prog.progress(25)

                    status.info("Coder Agent...")
                    results["Coder"] = call_gemini(roles["Coder Agent"], f"User Task:\n{task_input}\n\nArchitecture:\n{results['Architect']}")
                    prog.progress(50)

                    status.info("Reviewer Agent...")
                    results["Reviewer"] = call_gemini(roles["Reviewer Agent"], f"User Task:\n{task_input}\n\nCode:\n{results['Coder']}")
                    prog.progress(75)

                    status.info("Tester Agent...")
                    results["Tester"] = call_gemini(roles["Tester Agent"], f"User Task:\n{task_input}\n\nCode:\n{results['Coder']}")
                    prog.progress(100)
                    status.success("Done!")

                    t1, t2, t3, t4 = st.tabs(["Architect", "Coder", "Reviewer", "Tester"])
                    with t1: st.markdown(results["Architect"])
                    with t2: st.markdown(results["Coder"])
                    with t3: st.markdown(results["Reviewer"])
                    with t4: st.markdown(results["Tester"])

                    full_md = "\n\n---\n\n".join([f"# {k} Agent\n\n{v}" for k, v in results.items()])
                    st.download_button("Download Report (.md)", full_md, file_name="dk_ai_agents_report.md", mime="text/markdown")
                else:
                    status.info(f"{selected_agent}...")
                    out = call_gemini(roles[selected_agent], task_input)
                    prog.progress(100)
                    status.success("Done!")
                    st.markdown(out)
                    st.download_button("Download Output (.md)", out, file_name="agent_output.md", mime="text/markdown")
            except Exception as e:
                st.error(f"Gemini API Error: {e}")

elif page == "Live AI Avatar (Anam)":
    st.markdown('<div class="cg-pill-top">✦ Live AI Avatar (Anam.ai)</div>', unsafe_allow_html=True)
    if st.button("Start Live Interview", type="primary"):
        if "ANAM_API_KEY" not in st.secrets:
            st.error("ANAM_API_KEY Streamlit Secrets mein nahi mili!")
        else:
            try:
                resp = requests.post(
                    "https://api.anam.ai/v1/auth/session-token",
                    headers={"Authorization": f"Bearer {st.secrets['ANAM_API_KEY'].strip()}", "Content-Type": "application/json"},
                    json={"personaConfig": {
                        "name": "HackerRank AI Interviewer",
                        "avatarId": "071b0286-4cce-4808-bee2-e642f1062de3",
                        "voiceId": "de23e340-1416-4dd8-977d-065a7ca11697",
                        "llmId": "a7cf662c-2ace-4de1-a21e-ef0fbf144bb7",
                        "systemPrompt": "You are a strict yet helpful technical interviewer like HackerRank."
                    }},
                    timeout=15
                )
                resp.raise_for_status()
                token = resp.json().get("sessionToken", "")
                st.success("✅ Anam AI Interviewer Connected!")
                st.code(f"Session Token Active: {token[:24]}...", language="text")
            except Exception as e:
                st.error(f"Anam connect error: {e}")

elif page == "Live Testing":
    st.markdown('<div class="cg-pill-top">✦ Live Coding Test</div>', unsafe_allow_html=True)
    st.info("Yahan aapka HackerRank-style workspace ready hai.")


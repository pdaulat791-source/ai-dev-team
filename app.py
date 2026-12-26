import streamlit as st
import requests

st.set_page_config(page_title="DK AI Studio", page_icon="DK", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }
  .stApp { background-color: #212121; color: #ececec; }
  #MainMenu, footer { visibility: hidden; }
  header[data-testid="stHeader"] { background: transparent !important; }
  .block-container { padding-top: 2rem; max-width: 820px; }

  /* ChatGPT Exact Matte Dark Sidebar */
  section[data-testid="stSidebar"] {
    background-color: #171717 !important;
    border-right: 1px solid #2f2f2f;
  }
  section[data-testid="stSidebar"] * { color: #ececec !important; }
  .gpt-brand { font-size: 16px; font-weight: 700; color: #ffffff !important; padding: 6px 4px 14px 4px; letter-spacing: -0.2px; }
  section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
  section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent; border: none; border-radius: 8px;
    padding: 9px 12px; font-size: 13.5px; font-weight: 500; width: 100%; transition: 0.15s;
  }
  section[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background-color: #212121; }
  section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background-color: #2f2f2f !important; color: #ffffff !important; font-weight: 600;
  }

  /* ChatGPT Clean Cards & Pills */
  .gpt-center-title { font-size: 28px; font-weight: 600; text-align: center; color: #ececec; margin: 28px 0 8px 0; }
  .gpt-center-sub { font-size: 14px; text-align: center; color: #9b9b9b; margin-bottom: 28px; }
  .gpt-box {
    background: #2f2f2f; border: 1px solid #3f3f3f; border-radius: 14px;
    padding: 16px 18px; margin-bottom: 12px;
  }
  .gpt-box-title { font-size: 14px; font-weight: 600; color: #ffffff; margin-bottom: 4px; }
  .gpt-box-desc { font-size: 12.5px; color: #b4b4b4; }

  /* Inputs & Buttons */
  .stApp label, .stApp label p, .stApp div[data-testid="stRadio"] label, .stApp div[data-testid="stRadio"] p, .stApp div[data-testid="stWidgetLabel"] p {
    color: #ececec !important; font-weight: 500 !important;
  }
  .stApp textarea, .stApp input, .stApp div[data-baseweb="select"] > div {
    background-color: #2f2f2f !important; color: #ececec !important;
    border: 1px solid #424242 !important; border-radius: 14px !important;
  }
  .stApp textarea::placeholder { color: #9b9b9b !important; }
  .stButton > button {
    background: #2f2f2f !important; color: #ececec !important; border: 1px solid #424242 !important;
    border-radius: 10px !important; font-weight: 500 !important; padding: 8px 16px !important;
  }
  .stButton > button:hover { background: #3f3f3f !important; border-color: #555 !important; }
  .stButton > button[kind="primary"] {
    background: #ffffff !important; color: #000000 !important; border: none !important; font-weight: 600 !important;
  }
  .stButton > button[kind="primary"]:hover { background: #e5e5e5 !important; }
</style>
""", unsafe_allow_html=True)

PAGES = ["Overview", "Live AI Avatar (Anam)", "Live Testing", "AI Agents"]
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Overview"

with st.sidebar:
    st.markdown('<div class="gpt-brand">✦ DK AI Studio</div>', unsafe_allow_html=True)
    if st.button("＋  New Agent Task", use_container_width=True):
        st.session_state.nav_page = "AI Agents"
        st.rerun()
    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    selected = st.radio(
        "Navigation",
        PAGES,
        index=PAGES.index(st.session_state.nav_page),
        label_visibility="collapsed"
    )
    if selected != st.session_state.nav_page:
        st.session_state.nav_page = selected
        st.rerun()
    st.markdown("---")
    st.caption("Powered by Gemini 2.5 Flash")

page = st.session_state.nav_page

if page == "Overview":
    st.markdown('<div class="gpt-center-title">What can I help with?</div>', unsafe_allow_html=True)
    st.markdown('<div class="gpt-center-sub">DK AI Studio • Clean ChatGPT-style workspace powered by Gemini API</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="gpt-box"><div class="gpt-box-title">🤖 AI Agents</div><div class="gpt-box-desc">Architect → Coder → Reviewer → Tester pipeline with Gemini 2.5 Flash</div></div>', unsafe_allow_html=True)
        if st.button("Open AI Agents", use_container_width=True, type="primary"):
            st.session_state.nav_page = "AI Agents"
            st.rerun()
    with c2:
        st.markdown('<div class="gpt-box"><div class="gpt-box-title">🎥 Live AI Avatar (Anam)</div><div class="gpt-box-desc">Real-time video & voice AI technical interviewer</div></div>', unsafe_allow_html=True)
        if st.button("Open Live Avatar", use_container_width=True):
            st.session_state.nav_page = "Live AI Avatar (Anam)"
            st.rerun()

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    st.markdown('<div class="gpt-box"><div class="gpt-box-title">💻 Live Testing Workspace</div><div class="gpt-box-desc">HackerRank-style proctored coding environment</div></div>', unsafe_allow_html=True)
    if st.button("Start Live Test", use_container_width=True):
        st.session_state.nav_page = "Live Testing"
        st.rerun()

elif page == "Live AI Avatar (Anam)":
    st.markdown("## 🎥 Live AI Interviewer (Anam.ai)")
    st.caption("Real-time video aur aawaz ke saath AI mock interview.")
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

elif page == "AI Agents":
    st.markdown("## 🤖 AI Agents")
    st.caption("Powered by Gemini 2.5 Flash • Full Team Pipeline or Single Agent Mode")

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

    mode = st.radio("Mode", ["🚀 Full Team Pipeline (All 4 Agents)", "🎯 Single Agent Mode"], horizontal=True)
    if mode == "🎯 Single Agent Mode":
        selected_agent = st.selectbox("Choose Agent", ["Architect Agent", "Coder Agent", "Reviewer Agent", "Tester Agent"])

    task_input = st.text_area(
        "Message AI Agents...",
        height=120,
        placeholder="Apna project idea, coding task, ya code yahan likhein..."
    )

    if st.button("Send ↑", type="primary"):
        if not task_input.strip():
            st.warning("Kripya pehle koi task ya code likhein!")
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
                if mode == "🚀 Full Team Pipeline (All 4 Agents)":
                    status.info("🏗️ Architect Agent kaam kar raha hai...")
                    results["Architect"] = call_gemini(roles["Architect Agent"], task_input)
                    prog.progress(25)

                    status.info("💻 Coder Agent code likh raha hai...")
                    results["Coder"] = call_gemini(roles["Coder Agent"], f"User Task:\n{task_input}\n\nArchitecture:\n{results['Architect']}")
                    prog.progress(50)

                    status.info("🔍 Reviewer Agent bugs aur security check kar raha hai...")
                    results["Reviewer"] = call_gemini(roles["Reviewer Agent"], f"User Task:\n{task_input}\n\nCode:\n{results['Coder']}")
                    prog.progress(75)

                    status.info("🧪 Tester Agent test cases bana raha hai...")
                    results["Tester"] = call_gemini(roles["Tester Agent"], f"User Task:\n{task_input}\n\nCode:\n{results['Coder']}")
                    prog.progress(100)
                    status.success("✅ Chaaron Agents ne kaam poora kar diya!")

                    t1, t2, t3, t4 = st.tabs(["🏗️ Architect", "💻 Coder", "🔍 Reviewer", "🧪 Tester"])
                    with t1: st.markdown(results["Architect"])
                    with t2: st.markdown(results["Coder"])
                    with t3: st.markdown(results["Reviewer"])
                    with t4: st.markdown(results["Tester"])

                    full_md = "\n\n---\n\n".join([f"# {k} Agent\n\n{v}" for k, v in results.items()])
                    st.download_button("📥 Download Full Report (.md)", full_md, file_name="dk_ai_agents_report.md", mime="text/markdown")
                else:
                    status.info(f"⚡ {selected_agent} kaam kar raha hai...")
                    out = call_gemini(roles[selected_agent], task_input)
                    prog.progress(100)
                    status.success(f"✅ {selected_agent} Done!")
                    st.markdown(out)
                    st.download_button("📥 Download Output (.md)", out, file_name="agent_output.md", mime="text/markdown")
            except Exception as e:
                st.error(f"Gemini API Error: {e}")

elif page == "Live Testing":
    st.markdown("## 💻 Live Coding Test")
    st.caption("HackerRank-style proctored workspace.")
    st.info("Yahan aapka HackerRank-style workspace ready hai.")

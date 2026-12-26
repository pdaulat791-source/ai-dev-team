import streamlit as st
import requests

st.set_page_config(page_title="DK AI Studio", page_icon="DK", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }

  #MainMenu, footer, header[data-testid="stHeader"], section[data-testid="stSidebar"], [data-testid="collapsedControl"] {
    display: none !important;
  }

  .stApp { background-color: #0b0b0f !important; color: #f5f5f5 !important; }
  .block-container { padding: 0.75rem 1.2rem 1.5rem 1rem !important; max-width: 100% !important; }

  /* Sidebar styling ONLY on top-level first column */
  .nx-sidebar-box {
    background-color: #141418;
    border: 1px solid #26262e;
    border-radius: 16px;
    padding: 16px 14px;
    min-height: 88vh;
  }
  .nx-brand { font-size: 20px; font-weight: 700; color: #ffffff; letter-spacing: 0.5px; margin-bottom: 14px; }
  .nx-sec { font-size: 11px; color: #71717a; text-transform: uppercase; letter-spacing: 0.8px; margin: 16px 4px 8px 4px; font-weight: 600; }
  .nx-divider { height: 1px; background: #26262e; margin: 14px 0; }
  .nx-dp {
    width: 36px; height: 36px; border-radius: 50%; background: #4c1d95; color: #ffffff;
    font-weight: 700; font-size: 13px; display: inline-flex; align-items: center; justify-content: center; margin-right: 10px;
  }

  /* Buttons */
  .stButton > button {
    background-color: transparent !important;
    color: #e4e4e7 !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 8px 12px !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    text-align: left !important;
    justify-content: flex-start !important;
  }
  .stButton > button:hover {
    background-color: #27272a !important;
    color: #ffffff !important;
  }
  .stButton > button[kind="primary"] {
    background-color: #27272a !important;
    color: #ffffff !important;
    border: 1px solid #3f3f46 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    justify-content: center !important;
  }

  /* Inputs */
  .stApp div[data-baseweb="input"], .stApp div[data-baseweb="base-input"] {
    background-color: #18181b !important;
    border: 1px solid #2e2e36 !important;
    border-radius: 16px !important;
    overflow: hidden !important;
  }
  .stApp input {
    background-color: #18181b !important; color: #f5f5f5 !important;
    border: none !important; padding: 14px 16px !important; font-size: 15px !important;
  }
  .stApp textarea, .stApp div[data-baseweb="select"] > div {
    background-color: #18181b !important; color: #f5f5f5 !important;
    border: 1px solid #2e2e36 !important; border-radius: 16px !important; padding: 12px 16px !important;
  }
  .stApp input::placeholder, .stApp textarea::placeholder { color: #71717a !important; }
  .stApp label, .stApp label p, .stApp div[data-testid="stRadio"] label, .stApp div[data-testid="stRadio"] p, .stApp div[data-testid="stWidgetLabel"] p {
    color: #f4f4f5 !important; font-weight: 500 !important;
  }
</style>
""", unsafe_allow_html=True)

if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Overview"
if "sidebar_open" not in st.session_state:
    st.session_state.sidebar_open = True

def render_main():
    # Top Bar with 3-line toggle button
    top1, top2, top3 = st.columns([0.6, 5, 0.8])
    with top1:
        if st.button("☰", key="toggle_sidebar"):
            st.session_state.sidebar_open = not st.session_state.sidebar_open
            st.rerun()
    with top2:
        st.markdown(f"<div style='padding-top:8px;color:#a1a1aa;font-size:13px;'>✦ {st.session_state.nav_page} • Gemini 2.5 Flash</div>", unsafe_allow_html=True)
    with top3:
        st.markdown("<div style='text-align:right;padding-top:8px;color:#a1a1aa;'>•••</div>", unsafe_allow_html=True)

    page = st.session_state.nav_page

    if page == "Overview":
        st.markdown("<div style='height:28vh;'></div>", unsafe_allow_html=True)
        st.markdown("<div style='font-size:38px;font-weight:700;color:#ffffff;margin-bottom:6px;'>Hello!</div>", unsafe_allow_html=True)
        st.markdown("<div style='font-size:16px;color:#a1a1aa;margin-bottom:22px;'>How can I help you today?</div>", unsafe_allow_html=True)

        ic1, ic2 = st.columns([6.2, 0.9])
        with ic1:
            quick_prompt = st.text_input("Ask anything", placeholder="Ask anything...", label_visibility="collapsed")
        with ic2:
            if st.button("↑", type="primary", use_container_width=True, key="overview_send"):
                if quick_prompt.strip():
                    st.session_state.prefill_task = quick_prompt
                    st.session_state.nav_page = "AI Agents"
                    st.rerun()

    elif page == "AI Agents":
        st.markdown("### 🤖 AI Agents")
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
        task_input = st.text_area("Message", value=default_text, height=130, placeholder="Ask DK AI Agents...", label_visibility="collapsed")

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
        st.markdown("### 🎥 Live AI Avatar (Anam.ai)")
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
        st.markdown("### 💻 Live Testing Workspace")
        st.info("Yahan aapka HackerRank-style workspace ready hai.")

if st.session_state.sidebar_open:
    col_sb, col_main = st.columns([1.15, 3.2], gap="large")
    with col_sb:
        st.markdown('<div class="nx-brand">✦ DK AI</div>', unsafe_allow_html=True)
        if st.button("✎  New Chat", type="primary", use_container_width=True, key="btn_new_chat"):
            st.session_state.nav_page = "Overview"
            st.rerun()

        st.markdown('<div class="nx-sec">Workspace</div>', unsafe_allow_html=True)
        for label, p_name in [
            ("💬  Overview", "Overview"),
            ("🎥  Live AI Avatar (Anam)", "Live AI Avatar (Anam)"),
            ("💻  Live Testing", "Live Testing"),
            ("🤖  AI Agents", "AI Agents"),
        ]:
            if st.button(label, key=f"nav_{p_name}", use_container_width=True):
                st.session_state.nav_page = p_name
                st.rerun()

        st.markdown('<div class="nx-divider"></div>', unsafe_allow_html=True)
        st.markdown('<div style="display:flex;align-items:center;margin-top:20px;"><span class="nx-dp">DP</span><div><div style="font-size:13.5px;font-weight:600;color:#ffffff;">My Account</div><div style="font-size:11.5px;color:#71717a;">Settings</div></div></div>', unsafe_allow_html=True)
    with col_main:
        render_main()
else:
    render_main()
